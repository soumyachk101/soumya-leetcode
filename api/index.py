"""
[INPUT]: WSGI parameters, GitHub's reported total and daily records, LeetCode metrics and official badge artwork.
[OUTPUT]: Exports app and handler for classic cards and the fixed-account /portfolio/ routes.
[POS]: Vercel routes reach this entry point. It combines live data with the portfolio package and controls caching.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from html import escape
from urllib.parse import parse_qs

import requests
from bs4 import BeautifulSoup

from portfolio import (
    make_hero,
    make_languages_card,
    render_heatmap_svg,
    render_leetcode_badges_svg,
    render_leetcode_svg,
    render_streak_cards,
)
from portfolio_sources import fetch_languages
from profile_activity import (
    render_github_heatmap_svg,
    render_github_streak_svg,
    render_streak_svg,
)
from profile_badge_icons import collect_badge_icons
from profile_leetcode import render_badges_art, render_card_svg
from profile_panels import render_highlights_svg, render_info_card_svg
from profile_theme import SANS, P, close_svg, open_svg, render_visitor_svg

LEETCODE_GRAPHQL = "https://leetcode.com/graphql"
CORE_QUERY = """
query ($user: String!) {
  allQuestionsCount { difficulty count }
  matchedUser(username: $user) {
    username
    profile { ranking }
    submitStatsGlobal { acSubmissionNum { difficulty count } }
    badges { name displayName icon creationDate }
    submissionCalendar
  }
  userContestRanking(username: $user) {
    badge { name }
  }
}
"""
CALENDAR_QUERY = """
query ($user: String!) {
  matchedUser(username: $user) {
    userCalendar { streak totalActiveDays activeYears }
  }
}
"""
FALLBACK_LEETCODE_JSON_URL = (
    "https://raw.githubusercontent.com/soumyachk101/soumyachk101/main/data/leetcode.json"
)

DATA_CACHE = {}  # username -> (timestamp, data)
CACHE_TTL = 60
STALE_TTL = 15 * 60
PROFILE_GITHUB = "soumyachk101"
PROFILE_LEETCODE = "soumya-chk101"


def count(value: object) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("Expected a nonnegative LeetCode count")
    return value


def difficulty_counts(rows: list) -> dict:
    levels = ("Easy", "Medium", "Hard")
    counts = {}
    for row in rows:
        level = row["difficulty"]
        if level in levels:
            if level in counts:
                raise ValueError(f"Duplicate {level} count")
            counts[level] = count(row["count"])
    if counts.keys() != set(levels):
        raise ValueError("Incomplete LeetCode difficulty counts")
    return {"All": sum(counts.values()), **counts}


def parse_submission_calendar(raw_calendar) -> dict:
    records = json.loads(raw_calendar) if isinstance(raw_calendar, str) else raw_calendar
    if not isinstance(records, dict):
        raise ValueError("LeetCode submission calendar unavailable")
    active = set()
    for timestamp, submissions in records.items():
        if not isinstance(timestamp, str) or not timestamp.isascii() or not timestamp.isdecimal():
            raise ValueError("Invalid LeetCode calendar timestamp")
        day = datetime.fromtimestamp(int(timestamp), tz=timezone.utc).date()
        if count(submissions) > 0:
            active.add(day)
    previous = None
    longest = run = 0
    for day in sorted(active):
        run = run + 1 if previous and (day - previous).days == 1 else 1
        longest = max(run, longest)
        previous = day
    return {
        "max_streak": longest,
        "active_days": len(active),
        "active_years": sorted({day.year for day in active}),
    }


def user_calendar(payload: dict | None) -> dict | None:
    if not payload or payload.get("errors"):
        return None
    try:
        record = payload["data"]["matchedUser"]["userCalendar"]
        streak = count(record["streak"])
        days = count(record["totalActiveDays"])
        years = record["activeYears"]
        if streak > days or not isinstance(years, list):
            return None
        return {"max_streak": streak, "active_days": days,
                "active_years": sorted({count(year) for year in years})}
    except (KeyError, TypeError, ValueError):
        return None


def leetcode_snapshot(username: str, payload: dict, calendar_payload: dict | None, fetched: str) -> dict:
    calendar = user_calendar(calendar_payload)
    errors = payload.get("errors") or []
    if errors and (calendar is None or any(
        error.get("path") != ["matchedUser", "submissionCalendar"] for error in errors
    )):
        raise ValueError("Incomplete LeetCode GraphQL response")
    data = payload["data"]
    matched = data["matchedUser"]
    if not matched or matched["username"].casefold() != username.casefold():
        raise ValueError(f"LeetCode account {username} unavailable")
    if calendar is None:
        calendar = parse_submission_calendar(matched.get("submissionCalendar"))
    badges = matched["badges"]
    if not isinstance(badges, list) or any(
        not isinstance(badge, dict) or not (badge.get("displayName") or badge.get("name"))
        for badge in badges
    ):
        raise ValueError("Incomplete LeetCode badges")
    return {
        "username": matched["username"],
        "fetched": fetched,
        "ranking": count(matched["profile"]["ranking"]),
        "solved": difficulty_counts(matched["submitStatsGlobal"]["acSubmissionNum"]),
        "totals": difficulty_counts(data["allQuestionsCount"]),
        "contest": {"badge": ((data["userContestRanking"] or {}).get("badge") or {}).get("name", "")},
        "badges": badges,
        "calendar": calendar,
    }


def committed_leetcode_snapshot(username: str) -> dict:
    response = requests.get(FALLBACK_LEETCODE_JSON_URL, timeout=5)
    response.raise_for_status()
    snapshot = response.json()
    if snapshot["username"].casefold() != username.casefold():
        raise ValueError("LeetCode snapshot account mismatch")
    # Older snapshots did not record a fetch time. Keep their date unknown on fallback.
    if "fetched" in snapshot:
        datetime.fromisoformat(snapshot["fetched"])
    count(snapshot["ranking"])
    for key in ("solved", "totals"):
        values = snapshot[key]
        if sum(count(values[level]) for level in ("Easy", "Medium", "Hard")) != count(values["All"]):
            raise ValueError("Inconsistent LeetCode snapshot totals")
    calendar = snapshot["calendar"]
    if count(calendar["max_streak"]) > count(calendar["active_days"]):
        raise ValueError("Inconsistent LeetCode snapshot calendar")
    if not isinstance(snapshot["badges"], list) or any(
        not isinstance(badge, dict) or not (badge.get("displayName") or badge.get("name"))
        for badge in snapshot["badges"]
    ):
        raise ValueError("Incomplete LeetCode snapshot badges")
    return snapshot


def fetch_leetcode(username: str = "soumya-chk101") -> dict:
    now = time.time()
    cached = DATA_CACHE.get(username)
    if cached and now - cached[0] < CACHE_TTL:
        return cached[1]

    def query(document: str, timeout: int) -> dict:
        response = requests.post(
            LEETCODE_GRAPHQL,
            json={"query": document, "variables": {"user": username}},
            headers={"Referer": "https://leetcode.com", "User-Agent": "soumya-leetcode-api/1.0"},
            timeout=timeout,
        )
        response.raise_for_status()
        return response.json()

    try:
        core = query(CORE_QUERY, 15)
        try:
            calendar = query(CALENDAR_QUERY, 10)
        except (requests.RequestException, ValueError):
            calendar = None
        snapshot = leetcode_snapshot(username, core, calendar, datetime.now(timezone.utc).isoformat())
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError, OverflowError, OSError):
        if cached and now - cached[0] < STALE_TTL:
            return cached[1]
        if username.casefold() != "soumya-chk101":
            raise
        snapshot = committed_leetcode_snapshot(username)

    DATA_CACHE[username] = (now, snapshot)
    return snapshot


def render_badges_svg(d: dict, static: bool = False) -> str:
    return render_badges_art(d, static, collect_badge_icons(d.get("badges") or []))


GH_DATA_CACHE = {}  # username -> (timestamp, data)


def parse_gh_count(text: str) -> int:
    m = re.match(r"(\d+(?:,\d{3})*|No)\s+contributions?\b", text.strip())
    if not m:
        raise ValueError("GitHub calendar text has no contribution count")
    return 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))


def github_snapshot(username: str, records: list[dict], *, total: int | None = None) -> dict:
    """The reported total can cover dates outside the visible grid. Only legacy snapshots lack it."""
    if not records:
        raise ValueError("GitHub calendar has no dated contribution records")
    if total is not None and (type(total) is not int or total < 0):
        raise ValueError("GitHub calendar has an invalid contribution total")
    days = sorted(records, key=lambda d: d["date"])
    longest = run = current = 0
    prev = None
    for d in days:
        day = date.fromisoformat(d["date"])
        if prev is not None and day - prev != timedelta(days=1):
            raise ValueError("GitHub calendar has missing or duplicate dates")
        if type(d["count"]) is not int or d["count"] < 0:
            raise ValueError("GitHub calendar has an invalid contribution count")
        if type(d["level"]) is not int or not 0 <= d["level"] <= 4:
            raise ValueError("GitHub calendar has an invalid contribution level")
        # The last calendar day can still receive its first contribution.
        current = run + 1 if d["count"] else run
        run = current if d["count"] else 0
        longest = max(longest, run)
        prev = day
    return {
        "username": username,
        "fetched": days[-1]["date"],
        "total": total if total is not None else sum(d["count"] for d in days),
        "best_day": max(days, key=lambda d: d["count"]),
        "longest_streak": longest,
        "current_streak": current,
        "days": days,
    }


def fetch_github_contributions_graphql(username: str, token: str) -> dict | None:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    try:
        resp = requests.post(
            "https://api.github.com/graphql",
            json={"query": query, "variables": {"login": username}},
            headers={
                "Authorization": f"bearer {token}",
                "User-Agent": "soumya-leetcode-app",
            },
            timeout=10,
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        if data.get("errors"):
            return None
        cal = (
            data.get("data", {})
            .get("user", {})
            .get("contributionsCollection", {})
            .get("contributionCalendar")
        )
        if not cal or cal.get("totalContributions") is None:
            return None

        level_map = {
            "NONE": 0,
            "FIRST_QUARTILE": 1,
            "SECOND_QUARTILE": 2,
            "THIRD_QUARTILE": 3,
            "FOURTH_QUARTILE": 4,
        }
        days = [
            {
                "date": d["date"],
                "level": level_map[d["contributionLevel"]],
                "count": d["contributionCount"],
            }
            for w in cal["weeks"]
            for d in w["contributionDays"]
        ]
        return github_snapshot(username, days, total=cal["totalContributions"])
    except Exception:
        return None


def fetch_github_contributions(username: str = "soumyachk101") -> dict:
    now = time.time()
    if username in GH_DATA_CACHE:
        ts, cached = GH_DATA_CACHE[username]
        if now - ts < CACHE_TTL:
            return cached

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        gql_data = fetch_github_contributions_graphql(username, token)
        if gql_data:
            GH_DATA_CACHE[username] = (now, gql_data)
            return gql_data

    url = f"https://github.com/users/{username}/contributions"
    try:
        resp = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml",
                "Cache-Control": "no-cache",
            },
            timeout=15,
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        heading = soup.select_one("#js-contribution-activity-description")
        if heading is None:
            raise ValueError("GitHub calendar has no contribution headline")
        total = parse_gh_count(heading.get_text(" ", strip=True))
        tips = {t["for"]: t.get_text(" ", strip=True) for t in soup.select("tool-tip[for]")}
        days = [
            {
                "date": td["data-date"],
                "level": int(td["data-level"]),
                "count": parse_gh_count(tips[td["id"]]),
            }
            for td in soup.select("td.ContributionCalendar-day[data-date]")
        ]
        data = github_snapshot(username, days, total=total)
    except (requests.RequestException, ValueError, TypeError, KeyError):
        if username in GH_DATA_CACHE and now - GH_DATA_CACHE[username][0] < STALE_TTL:
            return GH_DATA_CACHE[username][1]
        if username.lower() != "soumyachk101":
            raise
        resp = requests.get(
            "https://raw.githubusercontent.com/soumyachk101/soumyachk101/main/data/contributions.json",
            timeout=5,
            headers={"User-Agent": "soumya-leetcode-api/1.0"},
        )
        resp.raise_for_status()
        saved = resp.json()
        if saved["username"].lower() != username.lower():
            raise ValueError("GitHub snapshot belongs to another profile")
        data = github_snapshot(username, saved["days"], total=saved.get("total"))
        date.fromisoformat(saved["fetched"])
        data["fetched"] = saved["fetched"]
    GH_DATA_CACHE[username] = (now, data)
    return data


def fetch_profile_views(username: str = "soumyachk101") -> str:
    safe_user = username.lower()
    if not re.fullmatch(r"[a-z0-9_-]+", safe_user):
        raise ValueError("Invalid visitor counter account")
    response = requests.get(
        f"https://abacus.jasoncameron.dev/hit/{safe_user}-github/profile-views",
        timeout=5,
        headers={"User-Agent": "soumya-leetcode-api/1.0"},
    )
    response.raise_for_status()
    value = response.json()["value"]
    if isinstance(value, str) and value.isascii() and value.isdecimal():
        value = int(value)
    if type(value) is not int or value < 0:
        raise ValueError("Visitor counter unavailable")
    return f"{value:,}"


def landing_page(host: str, username: str) -> str:
    proto = "https"
    base = f"{proto}://{host}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Soumya Chakraborty · Live SVG Telemetry API</title>
<style>
  body {{
    background: #0c0e12;
    color: #f3f4f6;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace;
    max-width: 900px;
    margin: 40px auto;
    padding: 0 20px;
  }}
  h1 {{ color: #e0cfb4; font-family: ui-monospace, monospace; font-size: 22px; }}
  h3 {{ color: #a1a9b8; font-family: ui-monospace, monospace; font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase; margin-top: 28px; }}
  p {{ color: #a1a9b8; line-height: 1.6; }}
  .card-wrap {{ margin: 14px 0 26px; }}
  img {{ max-width: 100%; height: auto; border-radius: 6px; }}
  pre {{
    background: #151820;
    border: 1px solid #242936;
    padding: 10px 14px;
    border-radius: 5px;
    overflow-x: auto;
    color: #efe3cf;
    font-size: 12.5px;
  }}
  .tag {{
    display: inline-block;
    border: 1px solid #2c4e3f;
    background: #121d18;
    color: #80bd9c;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 600;
  }}
</style>
</head>
<body>
  <h1>Soumya Chakraborty Telemetry API <span class="tag">LIVE</span></h1>
  <p>The profile cards refresh on request with a 60-second cache.</p>

  <h3>Portfolio cards</h3>
  <div class="card-wrap"><img src="/portfolio/hero-sc.svg" alt="Portfolio studio and current activity" /></div>
  <div class="card-wrap"><img src="/portfolio/languages-card.svg" alt="Language shares" /></div>
  <h3>Classic engineering dossier</h3>
  <pre>&lt;img src="{base}/info-card.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/info-card.svg?gh_user=soumyachk101" /></div>

  <h3>LeetCode Telemetry</h3>
  <pre>&lt;img src="{base}/card.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/card.svg?user={username}" /></div>

  <h3>LeetCode Medals &amp; Milestones</h3>
  <pre>&lt;img src="{base}/badges.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/badges.svg?user={username}" /></div>

  <h3>LeetCode Cadence</h3>
  <pre>&lt;img src="{base}/streak.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/streak.svg?user={username}" /></div>

  <h3>GitHub Contribution Matrix</h3>
  <pre>&lt;img src="{base}/github-heatmap.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/github-heatmap.svg?user=soumyachk101" /></div>

  <h3>GitHub Shipping Velocity</h3>
  <pre>&lt;img src="{base}/github-streak.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/github-streak.svg?user=soumyachk101" /></div>

  <h3>Engineering Highlights</h3>
  <pre>&lt;img src="{base}/highlights.svg" width="860" /&gt;</pre>
  <div class="card-wrap"><img src="/highlights.svg" /></div>

  <h3>Profile Visitor Counter</h3>
  <pre>&lt;img src="{base}/visitor.svg?gh_user=soumyachk101" /&gt;</pre>
  <div class="card-wrap"><img src="/visitor.svg?gh_user=soumyachk101" /></div>
</body>
</html>"""


def portfolio_svg(card: str, static: bool) -> str:
    """Render fixed-account portfolio cards in memory. Each source owns its fallback."""
    if card == "hero-sc.svg":
        with ThreadPoolExecutor(max_workers=2) as pool:
            github = pool.submit(fetch_github_contributions, PROFILE_GITHUB)
            leetcode = pool.submit(fetch_leetcode, PROFILE_LEETCODE)
            return make_hero.build_svg(github.result(), leetcode.result(), static=static)

    if card in ("languages-card.svg", "languages-mobile.svg"):
        return make_languages_card.build_svg(fetch_languages(), static=static, mobile=card == "languages-mobile.svg")
    if card == "streak-card.svg":
        return render_streak_cards.build_github_svg(fetch_github_contributions(PROFILE_GITHUB), static=static)
    if card == "contrib-heatmap.svg":
        return render_heatmap_svg.build_svg(fetch_github_contributions(PROFILE_GITHUB), static=static)
    if card == "leetcode-streak.svg":
        return render_streak_cards.build_leetcode_svg(fetch_leetcode(PROFILE_LEETCODE), static=static)
    if card == "leetcode-card.svg":
        return render_leetcode_svg.build_svg(fetch_leetcode(PROFILE_LEETCODE), static=static)
    if card == "leetcode-badges.svg":
        data = fetch_leetcode(PROFILE_LEETCODE)
        badges = data["badges"]
        # The offline renderer can fetch uncached icons. Only allow verified cached images here.
        icons = {key: "data:image/png;base64," + value for key, value in collect_badge_icons(badges).items()}
        safe = [badge if badge.get("icon") in icons else {**badge, "icon": ""} for badge in badges]
        return render_leetcode_badges_svg.build_svg({**data, "badges": safe}, icons, static=static)
    raise KeyError(card)


# WSGI application callable for Vercel
def app(environ, start_response):
    path = environ.get("PATH_INFO", "")
    query_str = environ.get("QUERY_STRING", "")
    qs = parse_qs(query_str)

    user = qs.get("user", qs.get("username", ["soumya-chk101"]))[0]
    gh_user = qs.get("gh_user", qs.get("github_user", qs.get("user", ["soumyachk101"])))[0]
    if gh_user == "soumya-chk101":
        gh_user = "soumyachk101"
    static = qs.get("static", ["0"])[0] == "1"
    endpoint = qs.get("endpoint", [""])[0]

    if path.startswith("/portfolio/") or "portfolio" in qs:
        card = path.removeprefix("/portfolio/") if path.startswith("/portfolio/") else qs["portfolio"][0]
        try:
            svg = portfolio_svg(card, static)
        except (requests.RequestException, ValueError, KeyError, TypeError, OSError, OverflowError):
            return send_error("Portfolio data temporarily unavailable", start_response)
        return send_svg(svg, start_response)

    # Check GitHub & Highlights endpoints first to avoid 'streak' matching 'github-streak'
    if "github-heatmap" in path or endpoint == "github-heatmap":
        try:
            data = fetch_github_contributions(gh_user)
            svg = render_github_heatmap_svg(data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    elif "github-streak" in path or endpoint == "github-streak":
        try:
            data = fetch_github_contributions(gh_user)
            svg = render_github_streak_svg(data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    elif "highlight" in path or endpoint == "highlights":
        try:
            gh_data = fetch_github_contributions(gh_user)
            lc_data = fetch_leetcode(user)
            svg = render_highlights_svg(gh_data, lc_data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    elif "info-card" in path or endpoint == "info-card":
        try:
            gh_data = fetch_github_contributions(gh_user)
            svg = render_info_card_svg(gh_data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    elif "visitor" in path or endpoint == "visitor":
        try:
            count_str = fetch_profile_views(gh_user)
        except (requests.RequestException, ValueError, KeyError, TypeError):
            count_str = "—"
        return send_svg(render_visitor_svg(count_str, static=static), start_response, no_cache=True)

    elif "card" in path or endpoint == "card":
        try:
            data = fetch_leetcode(user)
            svg = render_card_svg(data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    elif "badge" in path or endpoint == "badges":
        try:
            data = fetch_leetcode(user)
            svg = render_badges_svg(data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    elif "streak" in path or endpoint == "streak":
        try:
            data = fetch_leetcode(user)
            svg = render_streak_svg(data, static=static)
            return send_svg(svg, start_response)
        except Exception as e:
            return send_error(str(e), start_response)

    else:
        host = environ.get("HTTP_HOST", "soumya-leetcode.vercel.app")
        html = landing_page(host, user).encode("utf-8")
        status = "200 OK"
        headers = [
            ("Content-Type", "text/html; charset=utf-8"),
            ("Content-Length", str(len(html))),
            ("Cache-Control", "public, max-age=300"),
        ]
        start_response(status, headers)
        return [html]


def send_svg(svg_str: str, start_response, no_cache: bool = False):
    body = svg_str.encode("utf-8")
    status = "200 OK"
    cache_hdr = (
        "no-cache, no-store, must-revalidate, max-age=0"
        if no_cache
        else "public, max-age=60, s-maxage=60"
    )
    headers = [
        ("Content-Type", "image/svg+xml; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Access-Control-Allow-Origin", "*"),
        ("Cache-Control", cache_hdr),
    ]
    if no_cache:
        headers.extend([("Pragma", "no-cache"), ("Expires", "0")])
    start_response(status, headers)
    return [body]


def send_error(msg: str, start_response):
    detail = msg if len(msg) <= 58 else msg[:57] + "…"
    svg = (
        open_svg(500, 100, "Profile data unavailable")
        + f'<desc>{escape(msg)}</desc>'
        + f'<rect x=".5" y=".5" width="499" height="99" rx="6" fill="{P("chassis")}" stroke="{P("rule_hi")}"/>'
        + f'<g font-family="{SANS}"><text x="22" y="39" font-size="19" font-weight="600" '
          f'fill="{P("ink")}">Profile data unavailable</text>'
        + f'<text x="22" y="68" font-size="12" fill="{P("muted")}">{escape(detail)}</text></g>'
        + close_svg()
    )
    body = svg.encode("utf-8")
    # Image proxies need a successful image response to display the unavailable panel.
    status = "200 OK"
    headers = [
        ("Content-Type", "image/svg+xml; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
    ]
    start_response(status, headers)
    return [body]


# Also export handler for environments looking for handler
handler = app


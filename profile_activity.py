"""Render LeetCode cadence, GitHub streaks and the contribution matrix.

[INPUT]: api/index.py supplies LeetCode calendar counts and dated GitHub contributions.
[OUTPUT]: render_streak_svg, render_github_streak_svg and render_github_heatmap_svg return SVG text.
[POS]: Activity artwork for the live image routes. profile_theme supplies the SVG frame and palette.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import datetime as dt
from html import escape
from statistics import median

from profile_theme import MONO, P, close_svg, open_svg


def _metric(metric: tuple, x: int, centered: bool) -> str:
    value, label, note = metric
    anchor = ' text-anchor="middle"' if centered else ""
    note_width = 242 if centered else 198
    note_size = min(12, note_width / max(1, len(str(note)) * 0.62))
    return f"""<g{anchor}>
  <text x="{x}" y="81" class="label">{escape(str(label).upper())}</text>
  <text x="{x if centered else x - 2}" y="127" fill="#f3f4f6" font-size="40" font-weight="600" letter-spacing="-2">{escape(str(value))}</text>
  <text x="{x}" y="{152 if centered else 153}" class="note" style="font-size:{note_size:.1f}px">{escape(str(note))}</text>
</g>"""


def _streak_graph(current, longest, accent: str, accent_hi: str) -> str:
    try:
        current, longest = int(current), int(longest)
    except (ValueError, TypeError):
        return ""
    if longest <= 0:
        return ""

    # The fork is the track. Its colored extent measures current / longest streak.
    progress = min(1, max(0, current / longest))
    end = 240 + 117 * progress
    fork = "M240 95H264Q271 95 277 102L292 119Q297 125 306 125"
    parts = [
        f'<g><title>Current streak: {current} of {longest} days</title>',
        f'<path d="M222 125H360{fork}" fill="none" stroke="#373f52" stroke-width="2.5" stroke-linecap="round"/>',
        '<circle cx="222" cy="125" r="4" fill="#080a0d" stroke="#7d8799" stroke-width="2"/>',
    ]
    if progress > 0:
        parts.extend([
            f'<clipPath id="streak-progress"><rect x="233" y="86" width="{end - 233 + (7 if progress == 1 else 0):.2f}" height="48"/></clipPath>',
            '<g clip-path="url(#streak-progress)">',
            f'<path class="route" d="{fork}H357" fill="none" stroke="{accent_hi}" stroke-width="2.5" stroke-linecap="round"/>',
            f'<g fill="#080a0d" stroke="{accent}" stroke-width="2"><circle cx="240" cy="95" r="4"/><circle cx="307" cy="125" r="4"/></g>',
            f'<circle cx="357" cy="125" r="6" fill="#080a0d" stroke="{accent_hi}" stroke-width="2"/><circle cx="357" cy="125" r="2" fill="{accent_hi}"/>',
            '</g>',
        ])
    parts.append("</g>")
    return "\n".join(parts)


def _streak_card(
    calendar: bool,
    hdr_left: str,
    hdr_right: str,
    left: tuple,
    center: tuple,
    right: tuple,
    accent: str,
    accent_hi: str,
    static: bool,
) -> str:
    title = f"{hdr_left}: {center[0]} {center[1]}"
    value, label, note = center
    value = escape(str(value))
    label = escape(str(label).upper())
    note = escape(str(note))
    accent, accent_hi = escape(accent), escape(accent_hi)
    defs = '<linearGradient id="plate" x2="0" y2="1"><stop stop-color="#151820"/><stop offset="1" stop-color="#0c0e12"/></linearGradient>'
    if calendar:
        defs += '<linearGradient id="leaf" x2="0" y2="1"><stop stop-color="#25221e"/><stop offset="1" stop-color="#191612"/></linearGradient>'

    css = f"""
    text {{ font-family: {MONO}; }}
    .label {{ fill: #a1a9b8; font-size: 11px; font-weight: 600; letter-spacing: .65px; }}
    .note {{ fill: #a1a9b8; font-size: 12px; }}"""
    if not static:
        selector, length = (".page-rule", 140) if calendar else (".route", 160)
        css += f"""
    {selector} {{ stroke-dasharray: {length}; }}
    @media (prefers-reduced-motion: no-preference) {{ {selector} {{ animation: trace .9s .1s both; }} }}
    @keyframes trace {{ from {{ stroke-dashoffset: {length}; }} to {{ stroke-dashoffset: 0; }} }}"""

    parts = [
        open_svg(860, 188, title, extra_css=css, extra_defs=defs),
        '<rect x=".5" y=".5" width="859" height="187" rx="6" fill="url(#plate)" stroke="#373f52"/>',
        '<path d="M1 38.5H859" stroke="#242936"/>',
    ]
    if calendar:
        parts.append(f"""<g fill="none" stroke="{accent}" stroke-linecap="round" stroke-width="1.5">
  <rect x="20.5" y="14.5" width="14" height="12" rx="2"/><path d="M24 12v5m7-5v5m-10 2h13"/>
</g>""")
    else:
        parts.append(f"""<g fill="none" stroke="{accent_hi}" stroke-width="1.5">
  <path d="M23 13v14m0-6c0-4 8-1 8-7"/>
  <circle cx="23" cy="13" r="2" fill="#151820"/><circle cx="31" cy="13" r="2" fill="#151820"/><circle cx="23" cy="27" r="2" fill="#151820"/>
</g>""")

    parts.extend([
        f'<text x="44" y="24" class="label" style="fill:#f3f4f6">{escape(hdr_left)}</text>',
        f'<text x="836" y="24" class="note" text-anchor="end">{escape(hdr_right)}</text>',
    ])
    if calendar:
        parts.extend([
            _metric(left, 141, centered=True),
            f"""<path d="M277.5 61V162m305-101v101" stroke="#242936"/>
<g stroke-linejoin="round">
  <path d="M340 63H520V153Q520 163 508 167L364 165Q352 165 344 159Z" fill="#151820" stroke="#373f52"/>
  <path d="M345 61H515V147Q515 154 506 159L361 157Q349 157 349 150Z" fill="#25221e" stroke="#595043"/>
  <path d="M351 58H509V136L494 151H351Z" fill="url(#leaf)" stroke="#93836b"/>
  <path d="M494 151V136H509" fill="#595043" stroke="#93836b"/>
  <path d="M362 77H498" stroke="#595043"/>
  <path class="page-rule" d="M362 77H498" stroke="{accent}" stroke-width="2"/>
  <path d="M377 53v11m106-11v11" stroke="#0c0e12" stroke-width="7" stroke-linecap="round"/>
  <path d="M377 53v11m106-11v11" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
</g>
<g text-anchor="middle">
  <text x="430" y="119" fill="{accent_hi}" font-size="44" font-weight="700" letter-spacing="-3">{value}</text>
  <text x="430" y="143" class="label" style="fill:{accent}">{label}</text>
  <text x="430" y="180" class="note">{note}</text>
</g>""",
            _metric(right, 714, centered=True),
        ])
    else:
        parts.extend([
            f"""<path d="M19 56H369L385 72V168H19Z" fill="#080a0d" stroke="#373f52"/>
<text x="37" y="80" class="label" style="fill:{accent_hi}">{label}</text>
<text x="33" y="133" fill="#f3f4f6" font-size="58" font-weight="700" letter-spacing="-3">{value}</text>
<text x="37" y="155" class="note">{note}</text>""",
            _streak_graph(center[0], right[0], accent, accent_hi),
            '<path d="M616.5 68V155" stroke="#242936"/>',
            _metric(left, 411, centered=False),
            _metric(right, 641, centered=False),
        ])
    parts.append(close_svg())
    return "\n".join(parts)


def _count(data: dict, key: str, *, grouped: bool = False) -> str:
    value = data.get(key)
    if value is None:
        return "—"
    return f"{value:,}" if grouped else str(value)


def render_github_streak_svg(gh: dict, static: bool = False) -> str:
    best_count = _count(gh.get("best_day") or {}, "count", grouped=True)
    return _streak_card(
        False, "GITHUB SHIPPING VELOCITY", f"@{gh.get('username', 'soumyachk101')}",
        (_count(gh, "total", grouped=True), "total contributions", "last 12 months"),
        (_count(gh, "current_streak"), "day current streak", "daily active shipping"),
        (_count(gh, "longest_streak"), "day longest streak", f"best day {best_count} contributions"),
        P("sage"), P("sage_hi"), static,
    )


def render_streak_svg(d: dict, static: bool = False) -> str:
    calendar = d.get("calendar") or {}
    solved = d.get("solved") or {}
    return _streak_card(
        True, "LEETCODE CADENCE", f"leetcode.com/u/{d.get('username', 'soumya-chk101')}",
        (_count(calendar, "active_days"), "total active days", "on leetcode"),
        (_count(calendar, "max_streak"), "day max streak", "consistent problem solving"),
        (_count(solved, "All"), "problems solved", f"{_count(solved, 'Hard')} hard · {_count(solved, 'Medium')} med"),
        P("champagne"), P("champ_hi"), static,
    )


LEVEL_COLORS = (
    "#151821",  # tier 0: 0 contributions
    "#1d332a",  # tier 1: quiet active day
    "#2b5040",  # tier 2: steady daily shipping
    "#3e765c",  # tier 3: high-output sprint
    "#64a382",  # tier 4: peak burst (muted nordic pine, non-neon)
)
MONTH_NAMES = (
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)


def percentile_tiers(days: list[dict]) -> list[int]:
    """Map daily contribution counts to 0..4 visual tiers without losing baseline nuance."""
    nz = sorted(int(d.get("count", 0)) for d in days if int(d.get("count", 0)) > 0)
    if len(nz) < 12:
        return [
            max(0, min(4, int(d.get("level", int(d.get("count", 0)) > 0))))
            for d in days
        ]
    t2 = nz[int(len(nz) * 0.30)]
    t3 = nz[int(len(nz) * 0.65)]
    t4 = nz[int(len(nz) * 0.90)]
    tiers: list[int] = []
    for d in days:
        c = int(d.get("count", 0))
        if c <= 0:
            tiers.append(0)
        elif c <= t2:
            tiers.append(1)
        elif c <= t3:
            tiers.append(2)
        elif c <= t4:
            tiers.append(3)
        else:
            tiers.append(4)
    return tiers


def render_github_heatmap_svg(data: dict, static: bool = False) -> str:
    w, h = 860, 358
    days = sorted(data.get("days") or [], key=lambda d: d["date"])
    total = data.get("total")
    if total is None and days:
        total = sum(int(d.get("count", 0)) for d in days)
    total_label = f"{total:,}" if total is not None else "—"
    best = data.get("best_day") or max(days, key=lambda d: int(d.get("count", 0)), default={})
    best_count = int(best.get("count", 0))
    best_date = str(best.get("date") or "") if best_count else ""
    best_label = _count(best, "count", grouped=True)
    cur_streak = _count(data, "current_streak")
    fetched = str(data.get("fetched") or "—")
    active_days = sum(1 for d in days if int(d.get("count", 0)) > 0)
    mean_day = f"{total / len(days):.1f}" if days else "—"

    cols = 0
    if days:
        first_dt = dt.date.fromisoformat(days[0]["date"])
        last_dt = dt.date.fromisoformat(days[-1]["date"])
        grid_start = first_dt - dt.timedelta(days=(first_dt.weekday() + 1) % 7)
        cols = (last_dt - grid_start).days // 7 + 1

    day_tiers = percentile_tiers(days)
    weekly_totals = [0] * cols
    week_month_label: dict[int, str] = {}
    cells: list[tuple[int, int, int, str]] = []

    for d, tier in zip(days, day_tiers):
        cur = dt.date.fromisoformat(d["date"])
        col = (cur - grid_start).days // 7
        row = (cur.weekday() + 1) % 7
        weekly_totals[col] += int(d.get("count", 0))
        cells.append((col, row, tier, d["date"]))

    prev_month = None
    for col in range(cols):
        week_date = max(first_dt, grid_start + dt.timedelta(weeks=col))
        if col == 0 or week_date.month != prev_month:
            week_month_label[col] = MONTH_NAMES[week_date.month - 1]
        prev_month = week_date.month

    max_week_val = max(weekly_totals, default=0)
    week_summary = (
        f"MEDIAN {median(weekly_totals):,g}/WK · PEAK {max_week_val:,}"
        if weekly_totals else "No weekly data"
    )
    vel_def = (
        '  <linearGradient id="velFill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop stop-color="{P("sage_hi")}" stop-opacity=".38"/>'
        f'<stop offset="1" stop-color="{P("sage")}" stop-opacity=".04"/>'
        "</linearGradient>\n"
    )
    parts = [
        open_svg(w, h, title=f"GitHub Contribution Matrix: {total_label} contributions", extra_defs=vel_def),
        f'<rect x=".5" y=".5" width="859" height="357" rx="6" fill="{P("chassis")}" stroke="{P("rule_hi")}"/>',
        f'<path d="M1 6a5 5 0 0 1 5-5h848a5 5 0 0 1 5 5v92H1Z" fill="{P("surface")}"/>',
        f"""<g font-family="'SF Mono', Menlo, Consolas, monospace" fill="{P("muted")}">
  <g fill="{P("sage_hi")}" transform="translate(23 15)">
    <rect width="4" height="4" x="0" y="8"/><rect width="4" height="8" x="6" y="4"/><rect width="4" height="12" x="12"/>
  </g>
  <text x="49" y="26" font-size="13" fill="{P("ink")}" font-weight="600">GitHub contribution matrix</text>
  <text x="838" y="25" text-anchor="end" font-size="10" letter-spacing=".7">{cols} WEEKS</text>
  <text x="22" y="47" font-size="9.5" letter-spacing=".8">ANNUAL CONTRIBUTIONS</text>
  <text x="20" y="83" font-size="36" letter-spacing="-2" font-weight="700" fill="{P("ink")}">{total_label}</text>
  <text x="269" y="81" text-anchor="end" font-size="10">{len(days)}d window</text>
  <path d="M287 45v40m191-40v40m183-40v40" fill="none" stroke="{P("rule_hi")}"/>
  <text x="305" y="52" font-size="9.5" letter-spacing=".8">BEST DAY CONTRIBUTIONS</text>
  <text x="304" y="76" font-size="22" fill="{P("sage_hi")}">{best_label}</text>
  <text x="305" y="91" font-size="10">{escape(best_date)}</text>
  <text x="497" y="52" font-size="9.5" letter-spacing=".8">CURRENT STREAK</text>
  <text x="496" y="76" font-size="22" fill="{P("ink")}">{"—" if cur_streak == "—" else cur_streak + "d"}</text>
  <text x="497" y="91" font-size="9">continuous daily</text>
  <text x="680" y="52" font-size="9.5" letter-spacing=".8">DAILY MEAN</text>
  <text x="679" y="76" font-size="22" fill="{P("ink")}">{mean_day}</text>
  <text x="680" y="91" font-size="9.5">{active_days} active days</text>
  <path d="M1 98.5h858" stroke="{P("rule_hi")}"/>
  <text x="22" y="120" font-size="10" letter-spacing=".7" fill="{P("ink")}">WEEKLY VELOCITY</text>
  <text x="140" y="120" font-size="9.5">SQRT SCALE</text>
  <text x="838" y="120" font-size="10" text-anchor="end">{week_summary}</text>
</g>""",
    ]

    gx = 48.0
    gw = w - 22 - gx
    step = gw / max(1, cols)
    sq = min(11.6, step * 0.8)
    grid_y = 204.0
    row_step = 15.2

    vel_top = 136.0
    vel_bot = 178.0
    vel_h = vel_bot - vel_top

    parts.append(
        f'<line x1="{gx:.1f}" y1="{vel_top:.1f}" x2="{gx + gw:.1f}" y2="{vel_top:.1f}" '
        f'stroke="{P("rule")}" stroke-opacity="0.55" stroke-dasharray="2 4" stroke-width="0.8"/>'
        f'<line x1="{gx:.1f}" y1="{vel_top + vel_h * 0.5:.1f}" x2="{gx + gw:.1f}" '
        f'y2="{vel_top + vel_h * 0.5:.1f}" stroke="{P("rule")}" stroke-dasharray="2 3" stroke-width="0.8"/>'
        f'<line x1="{gx:.1f}" y1="{vel_bot:.1f}" x2="{gx + gw:.1f}" y2="{vel_bot:.1f}" '
        f'stroke="{P("rule")}" stroke-width="1"/>'
    )

    pts: list[tuple[float, float]] = []
    for c in range(cols):
        px = gx + c * step + sq / 2
        lin_ratio = weekly_totals[c] / max(1, max_week_val)
        ratio = lin_ratio ** 0.52 if lin_ratio > 0 else 0.0
        py = vel_bot - ratio * (vel_h - 3)
        pts.append((px, py))

    if len(pts) >= 2:
        line_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        area_d = (
            f"M {pts[0][0]:.1f},{vel_bot:.1f} "
            + " ".join(f"L {x:.1f},{y:.1f}" for x, y in pts)
            + f" L {pts[-1][0]:.1f},{vel_bot:.1f} Z"
        )
        parts.append(f'<path d="{area_d}" fill="url(#velFill)"/>')
        parts.append(
            f'<path d="{line_d}" fill="none" stroke="{P("sage_hi")}" stroke-width="2" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
        )
    if max_week_val:
        pk_x, pk_y = pts[weekly_totals.index(max_week_val)]
        parts.append(
            f'<path d="M{pk_x:.1f} {pk_y + 5:g}V{vel_bot:g}" fill="none" '
            f'stroke="{P("sage_hi")}" stroke-opacity=".55" stroke-dasharray="2 3"/>'
            f'<path d="m{pk_x:.1f} {pk_y - 5:g} 5 5-5 5-5-5Z" fill="#b6ddc9" '
            f'stroke="{P("chassis")}" stroke-width="1.4"/>'
        )
    elif not days:
        parts.append(
            f'<text x="443" y="254" text-anchor="middle" font-family="{MONO}" '
            f'font-size="12" fill="{P("muted")}">No contribution data</text>'
        )

    last_label_x = gx - 24
    for c, mlabel in week_month_label.items():
        mx = min(gx + c * step, w - 40)
        if mx - last_label_x < 24:
            continue
        last_label_x = mx
        parts.append(
            f'<text x="{mx:.1f}" y="{grid_y - 7:.1f}" font-family="{MONO}" '
            f'font-size="9.5" fill="{P("muted")}">{mlabel}</text>'
        )

    for row_idx, dlabel in ((1, "M"), (3, "W"), (5, "F")):
        dy = grid_y + row_idx * row_step + sq * 0.78
        parts.append(
            f'<text x="22" y="{dy:.1f}" font-family="{MONO}" font-size="9.5" '
            f'fill="{P("muted")}">{dlabel}</text>'
        )

    for col, row, lvl, dstr in cells:
        cx = gx + col * step
        cy = grid_y + row * row_step
        fill = LEVEL_COLORS[lvl]
        is_best = dstr == best_date and best_date != ""
        if is_best:
            stroke = "#b6ddc9"
            sw = "1.3"
        elif lvl == 0:
            stroke = P("rule")
            sw = "0.7"
        else:
            stroke = "none"
            sw = "0"
        stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
        parts.append(
            f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{sq:.1f}" height="{sq:.1f}" '
            f'rx="1.4" fill="{fill}"{stroke_attr}/>'
        )

    foot_y = h - 18
    parts.append(f'<line x1="22" y1="{h - 37}" x2="{w - 22}" y2="{h - 37}" stroke="{P("rule")}" stroke-width="1"/>')
    parts.append(
        f'<text x="22" y="{foot_y}" font-family="{MONO}" font-size="9" '
        f'fill="{P("muted")}">SYNCED {escape(fetched)}  //  {active_days}/{len(days)} DAYS ACTIVE  //  PERCENTILE SCALE</text>'
    )

    sw_size = 10
    sw_gap = 4
    rx_end = w - 22
    parts.append(
        f'<text x="{rx_end}" y="{foot_y}" text-anchor="end" font-family="{MONO}" '
        f'font-size="9.5" fill="{P("muted")}">MORE</text>'
    )
    sw_start = rx_end - 36 - len(LEVEL_COLORS) * (sw_size + sw_gap)
    parts.append(
        f'<text x="{sw_start - 8}" y="{foot_y}" text-anchor="end" font-family="{MONO}" '
        f'font-size="9.5" fill="{P("muted")}">LESS</text>'
    )
    for i, hex_c in enumerate(LEVEL_COLORS):
        sx = sw_start + i * (sw_size + sw_gap)
        border = f' stroke="{P("rule")}" stroke-width="0.7"' if i == 0 else ""
        parts.append(
            f'<rect x="{sx:.1f}" y="{foot_y - 8.5:.1f}" width="{sw_size}" height="{sw_size}" '
            f'rx="2" fill="{hex_c}"{border}/>'
        )

    parts.append(close_svg())
    return "\n".join(parts)

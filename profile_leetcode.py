"""LeetCode's live profile instruments.

[INPUT]: Normalized public counts, calendar records, earned badges and cached PNG icon data.
[OUTPUT]: Render the solve dial and honors archive as accessible, standalone SVG images.
[POS]: api.index selects the data; all visual geometry is computed from that snapshot.
[PROTOCOL]: Update this header on change, then check AGENTS.md.
"""

from html import escape
from math import cos, pi, sin
import re
import textwrap

from profile_theme import MONO, SANS, close_svg, open_svg


W = 860
PAPER, INK, MUTED = "#101713", "#f0f3e9", "#a3b5a8"
PINE, AMBER, CLAY = "#9cf2ad", "#f0cd83", "#ed987f"
EDGE, TRACK = "#35493b", "#2a382e"
LC = {"Easy": PINE, "Medium": AMBER, "Hard": CLAY}
BASE_DEFS = """
 <linearGradient id="shell" x1="0%" y1="0%" x2="100%" y2="100%">
   <stop stop-color="#23342b"/><stop offset=".45" stop-color="#141c17"/><stop offset="1" stop-color="#101512"/>
 </linearGradient>
 <pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse">
   <path d="M16 0H0V16" fill="none" stroke="#b5d5bd" stroke-opacity=".055"/>
 </pattern>
"""
ARCHIVE_DEFS = """
 <linearGradient id="foil" x1="0%" y1="15%" x2="98%" y2="78%">
   <stop stop-color="#655333"/><stop offset=".24" stop-color="#fbe3a9"/>
   <stop offset=".38" stop-color="#806f48"/><stop offset=".61" stop-color="#ebc781"/>
   <stop offset=".80" stop-color="#716043"/><stop offset="1" stop-color="#c5a673"/>
 </linearGradient>
 <radialGradient id="medalFace" cx="38%" cy="30%" r="78%">
   <stop stop-color="#62583e"/><stop offset=".72" stop-color="#383326"/><stop offset="1" stop-color="#21251e"/>
 </radialGradient>
"""
MOTION = """
 @media (prefers-reduced-motion:no-preference) {
   .arc-enter { animation: wind 1.3s cubic-bezier(.16,.72,.23,1) both; }
   .foil-enter { animation: seal 1.35s cubic-bezier(.16,.72,.23,1) both; transform-box:fill-box;transform-origin:center; }
   .entry { animation: enter .65s cubic-bezier(.16,.72,.23,1) backwards; }
   @keyframes wind { from {stroke-dasharray:0 1000;} }
   @keyframes seal { from {transform:rotate(-16deg) scale(.91);} to {transform:rotate(0) scale(1);} }
   @keyframes enter { from {opacity:.45;transform:translateY(5px);} to {opacity:1;transform:translateY(0);} }
 }
"""

def _ellipsize(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[:limit - 1] + "…"


def pick_badge_label(d: dict) -> str:
    badges = d.get("badges") or []
    names = [badge_name(b) for b in badges]
    best_days = 0
    for name in names:
        match = re.search(r"\b(\d+)\s+Days?\s+Badge\b", name, re.I)
        if match:
            best_days = max(best_days, int(match.group(1)))
    if best_days:
        return f"{best_days} {'Day' if best_days == 1 else 'Days'} Badge"
    if names or (d.get("contest") or {}).get("badge"):
        return (d.get("contest") or {}).get("badge") or names[0]
    return "No badges earned" if d.get("badges") == [] else "Badges unavailable"


def metric(value: int | None) -> str:
    return str(value) if type(value) is int and value >= 0 else "—"


def badge_name(badge: dict) -> str:
    return str(badge.get("displayName") or badge.get("name") or "Badge").strip()


def short_title(badge: dict) -> str:
    title = re.sub(r"\s+Badge(?=\s+\d{4}$|$)", "", badge_name(badge))
    return title.replace(" LeetCoding Challenge", " Challenge")


def category(badge: dict) -> str:
    name = str(badge.get("name") or "").lower()
    if "annual" in name:
        return "ANNUAL"
    if "quest" in name:
        return "QUEST"
    if "challenge" in name or "daily" in name:
        return "DAILY"
    return "BADGE"


def date_earned(badge: dict) -> str:
    return str(badge.get("creationDate") or "")


def sort_badges(badges: list[dict]) -> list[dict]:
    by_date = sorted(badges, key=date_earned, reverse=True)
    priority = {"ANNUAL": 0, "QUEST": 1, "DAILY": 2, "BADGE": 3}
    return sorted(by_date, key=lambda badge: priority[category(badge)])


def milestone_days(badge: dict) -> int:
    match = re.search(r"\b(\d+)[\s-]+days?\b", badge_name(badge), re.IGNORECASE)
    return int(match.group(1)) if match else 0



def _label(x, y, value, size=13, color=MUTED, *, anchor="start", weight=500,
           family=MONO, tracking=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" '
            f'font-size="{size}" font-weight="{weight}" letter-spacing="{tracking}" '
            f'fill="{color}">{escape(str(value))}</text>')


def _frame(height, tag, username):
    return "".join((
        f'<rect x="1" y="1" width="{W-2}" height="{height-2}" rx="18" fill="url(#shell)" stroke="{EDGE}"/>',
        f'<rect x="3" y="3" width="{W-6}" height="{height-6}" rx="16" fill="url(#grid)"/>',
        '<path d="M29 23h9v3h-9zm0 5h5v3h-5zm0 5h9v3h-9z" fill="#9cf2ad"/>',
        _label(49, 33, tag, 13, INK, weight=650, tracking=1.1),
        _label(830, 33, "@"+_ellipsize(str(username), 31), 13, MUTED, anchor="end"),
        f'<path d="M28 47.5H832" stroke="{EDGE}"/>',
    ))


def _polar(cx, cy, r, degrees):
    theta = degrees * pi / 180
    return cx + r * cos(theta), cy + r * sin(theta)


def _ticks(cx, cy, r, steps, color):
    d = []
    for i in range(steps):
        a = 360*i/steps - 90
        x, y = _polar(cx, cy, r, a)
        x2, y2 = _polar(cx, cy, r + (6 if i % 5 == 0 else 3), a)
        d.append(f'M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}')
    return f'<path d="{"".join(d)}" fill="none" stroke="{color}" stroke-width="1.45"/>'


def _ratio(solved, total):
    if type(solved) is not int or solved < 0 or type(total) is not int or total <= 0:
        return None
    return min(1, solved / total)


def _ring(cx, cy, radius, color, share, delay):
    # The dash is always the true share; animation simply winds from zero to it once.
    circle = f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke-width="5.5"'
    track = circle + f' stroke="{TRACK}"/>'
    if not share:
        return track
    length = 2 * pi * radius
    amount = length * share
    return track + (circle + f' stroke="{color}" class="arc-enter" '
                     f'style="animation-delay:{delay}s" stroke-dasharray="{amount:.4f} {length-amount:.4f}" '
                     f'transform="rotate(-90 {cx} {cy})"/>')


def render_card_svg(d: dict, static: bool = False) -> str:
    solved, totals = d.get("solved") or {}, d.get("totals") or {}
    n = solved.get("All")
    if n is None and all(type(solved.get(k)) is int and solved[k] >= 0 for k in LC):
        n = sum(solved[k] for k in LC)
    cal = d.get("calendar") or {}
    rank = d.get("ranking")
    rank_label = f"#{rank:,}" if type(rank) is int and rank >= 0 else "—"
    badge = pick_badge_label(d)
    title = f"LeetCode Stats: {metric(n)} solved ({metric(solved.get('Hard'))} Hard)"
    parts = [
        open_svg(W, 310, title, extra_defs=BASE_DEFS, extra_css="" if static else MOTION),
        _frame(310, "LEETCODE  /  PROGRESS", d.get("username") or "soumya-chk101"),
        '<desc>The three rings show the percentage solved within each difficulty. Exact counts are listed beside them.</desc>',
        _ticks(137, 174, 95, 60, "#526757"),
        '<circle cx="137" cy="174" r="63" fill="#14231a" stroke="#384d3b"/>',
        _label(137, 185, metric(n), 51 if len(metric(n)) < 4 else 39, INK, anchor="middle", family=SANS, weight=700, tracking=-2),
        _label(137, 207, "SOLVED", 12, PINE, anchor="middle", weight=650, tracking=1.4),
        _label(273, 92, "Problem breakdown", 29, INK, family=SANS, weight=650, tracking=-1),
        _label(827, 92, "SOLVED / TOTAL", 12, MUTED, anchor="end", tracking=1),
    ]
    for i, (name, color) in enumerate(LC.items()):
        value, total = solved.get(name), totals.get(name)
        share = _ratio(value, total)
        parts.append(_ring(137, 174, (86,77,68)[i], color, share, i * .10))
        y = 124 + i*39
        parts.extend((
            f'<circle cx="278" cy="{y-5}" r="4" fill="{color}"/>',
            _label(292, y, name, 17, INK, weight=620, family=SANS),
            f'<path d="M391 {y-5}H655" stroke="{TRACK}" stroke-width="5.5" stroke-linecap="round"/>',
            _label(828, y, f"{metric(value)} / {metric(total)}", 17, color, anchor="end", weight=600),
        ))
        if share:
            parts.append(f'<path d="M391 {y-5}H655" fill="none" class="arc-enter" '
                         f'style="animation-delay:{i*.10}s" stroke="{color}" stroke-width="5.5" '
                         f'stroke-dasharray="{264*share:.4f} {264*(1-share):.4f}"/>')
    parts.append(f'<path d="M271 221H828" stroke="{EDGE}"/>')
    for x, heading, value in ((273, "GLOBAL RANK", rank_label),
                               (487, "LONGEST STREAK", metric(cal.get("max_streak"))),
                               (687, "ACTIVE DAYS", metric(cal.get("active_days")))):
        parts.extend((_label(x, 243, heading, 11, MUTED, tracking=.95),
                      _label(x, 272, value, 26, INK, family=SANS, weight=620)))
    parts.extend((_label(137, 290, _ellipsize(badge, 25), 12, AMBER, anchor="middle"), close_svg()))
    return "".join(parts)


def _medallion_badge(badge, cx, cy, size, icons):
    name = short_title(badge)
    png = icons.get(str(badge.get("icon") or ""))
    if png and isinstance(png, str) and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", png):
        return (f'<image data-date="{escape(date_earned(badge))}" x="{cx-size/2:g}" y="{cy-size/2:g}" width="{size}" height="{size}" '
                f'preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{png}"/>')
    days = milestone_days(badge)
    mark = str(days) if days else "".join(w[0] for w in name.split()[:2]).upper() or "LC"
    return _label(cx, cy+size*.12, mark, int(size*.34), AMBER, anchor="middle", family=SANS, weight=700)


def _seal(cx, cy):
    # Faceted die-cut edges, kept separate from the badge so its original mark stays upright.
    pts=[]
    for i in range(96):
        radius = 73 if i%4 in (0,3) else 76
        x,y=_polar(cx,cy,radius,360*i/96)
        pts.append(f'{x:.2f},{y:.2f}')
    return (f'<g class="foil-enter"><polygon points="{" ".join(pts)}" fill="url(#foil)" stroke="#e4cd94"/>'
            f'<circle cx="{cx}" cy="{cy}" r="67" fill="#28271e" stroke="#e4cd94"/>'
            + _ticks(cx,cy,60,60,"#ab9662") +
            f'<circle cx="{cx}" cy="{cy}" r="55" fill="url(#medalFace)" stroke="#b79b66"/></g>')


def _wrapped_title(text, x, y, chars, size, *, anchor="start"):
    lines = textwrap.wrap(text, width=chars, max_lines=2, placeholder="…") or ["Badge"]
    return "".join(_label(x,y+i*(size+3),line,size,INK,anchor=anchor,weight=620,family=SANS)
                   for i,line in enumerate(lines))


def render_badges_art(d: dict, static: bool, icons: dict[str, str]) -> str:
    username = str(d.get("username") or "soumya-chk101")
    records = d.get("badges")
    badges = sort_badges(records or [])
    count = len(badges)
    earned = str(count) if records is not None else "—"
    rows = (max(0,count-1)+1)//2
    height = max(368, 107+rows*77) if count else 172
    parts = [open_svg(W, height, f"LeetCode Medals and Milestones: @{username}",
                      extra_defs=BASE_DEFS+ARCHIVE_DEFS, extra_css="" if static else MOTION),
             _frame(height,"LEETCODE  /  HONORS",username),
             _label(28,88,"The medal cabinet",30,INK,family=SANS,weight=650,tracking=-1),
             _label(830,86,f"{earned} EARNED",15,AMBER,anchor="end",weight=650,tracking=1)]
    if not count:
        parts.extend((_label(29,135,"No badges earned yet." if records is not None else "Badge data unavailable.",18),
                      close_svg()))
        return "".join(parts)
    featured=max(badges,key=milestone_days)
    badges.remove(featured)
    parts.append("<desc>"+escape("; ".join(f"{badge_name(b)} ({date_earned(b) or 'date unavailable'})"
                                         for b in [featured,*badges]))+"</desc>")
    center = 140 if badges else W/2
    parts.extend((f'<rect x="{center-111:g}" y="108" width="222" height="241" rx="12" fill="#20271f" stroke="#6e6549"/>',
                  _seal(center,207), _medallion_badge(featured,center,207,86,icons),
                  _wrapped_title(short_title(featured),center,304,21,17,anchor="middle"),
                  _label(center,340,date_earned(featured) or "—",12,AMBER,anchor="middle")))
    for i,b in enumerate(badges):
        row,col=divmod(i,2)
        x,y=274+col*286,110+row*77
        delay=min(i*.055,.45)
        parts.extend((f'<g class="entry" style="animation-delay:{delay:.2f}s"><title>{escape(badge_name(b))}</title>',
                      f'<path d="M{x} {y+65}.5h266" stroke="{EDGE}"/>',
                      f'<path d="M{x+1} {y+16}l19-11 19 11v22l-19 11-19-11Z" fill="#25382b" stroke="#566f52"/>',
                      _medallion_badge(b,x+20,y+27,31,icons),
                      _label(x+50,y+10,category(b),10,AMBER,tracking=1),
                      _wrapped_title(short_title(b),x+50,y+30,23,16),
                      _label(x+50,y+61,date_earned(b) or "—",12,MUTED),'</g>'))
    parts.append(close_svg())
    return "".join(parts)

"""Render the engineering dossier and selected-builds index.

[INPUT]: Public GitHub activity and LeetCode statistics from api/index.py.
[OUTPUT]: Two accessible, standalone SVG panels with optional one-shot motion.
[POS]: Combines profile roles and project details with live figures without changing upstream data or caching.
[PROTOCOL]: Update this header on change, then check AGENTS.md.
"""

from html import escape

from profile_theme import MONO, SANS, close_svg, open_svg


PINE, AMBER, INK, MUTED, RULE = "#9cf2ad", "#f0cd83", "#f0f5e9", "#a8baac", "#3b5042"
DEFS = """
<linearGradient id="paper" x1="0%" y1="0%" x2="100%" y2="93%">
  <stop stop-color="#24362a"/><stop offset=".48" stop-color="#151f19"/><stop offset="1" stop-color="#101713"/>
</linearGradient>
<linearGradient id="foil" x1="0%" y1="28%" x2="100%" y2="77%">
  <stop stop-color="#9e7a49"/><stop offset=".32" stop-color="#f5d89a"/><stop offset=".51" stop-color="#ba9256"/><stop offset=".78" stop-color="#efcc87"/><stop offset="1" stop-color="#9e7a49"/>
</linearGradient>
<linearGradient id="well" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop stop-color="#192a20"/><stop offset="1" stop-color="#101914"/>
</linearGradient>
<pattern id="graph" width="22" height="22" patternUnits="userSpaceOnUse">
  <path d="M22 .5H.5V22" fill="none" stroke="#b5d5bd" stroke-opacity=".07"/>
</pattern>
"""
COLLECTION_MOTION = """
@media (prefers-reduced-motion:no-preference) {
  .index-line { animation:trace-index .95s cubic-bezier(.18,.7,.24,1) both; }
  .build-row { animation:row-register .6s cubic-bezier(.16,.72,.23,1) backwards; }
  .build-2 { animation-delay:.075s; }.build-3 { animation-delay:.15s; }.build-4 { animation-delay:.225s; }
  .bench-light { animation:light-bench 1.3s ease-out both; }
  @keyframes trace-index { from {stroke-dashoffset:100;} to {stroke-dashoffset:0;} }
  @keyframes row-register { from {transform:translateX(-5px);opacity:.55;} to {transform:none;opacity:1;} }
  @keyframes light-bench { 0% {opacity:.2;} 48% {opacity:.7;} 100% {opacity:.38;} }
}
"""
DOSSIER_MOTION = """
@media (prefers-reduced-motion:no-preference) {
  .seal-foil { animation:set-seal .9s cubic-bezier(.21,.8,.22,1) both; transform-box:fill-box;transform-origin:center; }
  .manifest-strip { animation:draw-strip .9s cubic-bezier(.13,.73,.22,1) both; }
  @keyframes set-seal { from {transform:rotate(-12deg) scale(.88);opacity:.48;} to {transform:none;opacity:1;} }
  @keyframes draw-strip { from {stroke-dashoffset:100;} to {stroke-dashoffset:0;} }
}
"""


def _label(x, y, value, size=11, color=MUTED, *, weight=500, anchor="start", tracking=0, face=MONO):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{face}" '
            f'font-size="{size:g}" font-weight="{weight}" letter-spacing="{tracking:g}" '
            f'fill="{color}">{escape(str(value))}</text>')


def _count(value: object) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return None


def _metric(value: int | None, suffix: str = "") -> str:
    return f"{value:,}{suffix}" if value is not None else "—"


def _github_streak(data: dict) -> tuple[int | None, str]:
    current = _count(data.get("current_streak"))
    if current is not None:
        return current, "Current streak"
    return _count(data.get("longest_streak")), "Longest streak"


def _header(height, title, left_tag, right_tag, css):
    return [
        open_svg(860, height, title, extra_css=css, extra_defs=DEFS),
        f'<rect x=".5" y=".5" width="859" height="{height - 1}" rx="17" fill="url(#paper)" stroke="{RULE}"/>',
        f'<rect x="2" y="2" width="856" height="{height - 4}" rx="16" fill="url(#graph)"/>',
        f'<path d="M24 23h13l5 5-5 5H24m8-12v14" fill="none" stroke="{PINE}" stroke-width="1.5"/>',
        _label(55, 32, left_tag, 13, INK, weight=650, tracking=1.1),
        _label(834, 32, right_tag, 11, MUTED, anchor="end", tracking=.6),
        f'<path d="M24 47.5h812" stroke="{RULE}"/>',
    ]


def _stat(x, y, room, label, value, accent=INK, size=27):
    # Fit the numeric values including grouped totals without shrinking the label.
    adjusted = min(size, room / max(1, len(value) * .63))
    return (_label(x, y, value, adjusted, accent, weight=650, tracking=-.55)
            + _label(x + 1, y + 18, label, 11, MUTED, face=SANS))


def _chip(x, y, label, color, *, featured=False):
    width = 18 + len(label) * 6.4
    return (f'<rect x="{x}" y="{y}" width="{width:g}" height="22" rx="4" '
            f'fill="{("#263e2d" if featured else "#18261e")}" stroke="{("#496c51" if featured else RULE)}"/>'
            + _label(x + 9, y + 15, label, 10, color, tracking=.35))


BUILDS = (
    ("Ensembyte", "MULTI-AGENT CLIENT", "Swift & Rust desktop clients", PINE,
     "M-8 0h16M-8 0c5 0 4-8 9-8h7M-8 0c5 0 4 8 9 8h7"),
    ("Orbit", "DEVICE ENGINE", "Local orchestration runtime", MUTED,
     "M-9 0a9 6 0 1 0 18 0 9 6 0 1 0-18 0ZM0-9a5 9 0 1 0 0 18 5 9 0 1 0 0-18Z"),
    ("SwarmAI", "WORKTREE MEMORY", "Shared recall across worktrees", MUTED,
     "M0-8 9-3 0 2-9-3Z M-9 1 0 6 9 1 M-9 5 0 10 9 5"),
    ("VERCODE", "AI PR REVIEW", "Static analysis and LLM review", MUTED,
     "M-7-8v16m14-16v4c0 5-6 6-14 6m-3-9h6m-6 14h6m8-15h6"),
)


def render_highlights_svg(gh: dict, lc: dict, static: bool = False) -> str:
    gh, lc = gh or {}, lc or {}
    solved = lc.get("solved") or {}
    all_solved = _count(solved.get("All"))
    if all_solved is None:
        levels = [_count(solved.get(level)) for level in ("Easy", "Medium", "Hard")]
        if all(value is not None for value in levels):
            all_solved = sum(levels)
    streak, label = _github_streak(gh)
    parts = _header(363, "Engineering highlights: selected builds, DrishtiNet recognition and live statistics",
                    "ENGINEERING  /  HIGHLIGHTS", "PROJECT INDEX + TELEMETRY", "" if static else COLLECTION_MOTION)
    parts.extend([
        _label(27, 83, "Selected builds", 25, INK, weight=650, face=SANS, tracking=-.4),
        _label(484, 82, "04 ENTRIES", 10, MUTED, anchor="end", tracking=.7),
        f'<path d="M504.5 66v272M26 97.5H486" stroke="{RULE}"/>',
        f'<path class="index-line" d="M27 97.5H171" pathLength="100" stroke-dasharray="100 100" stroke="{PINE}" stroke-opacity=".72"/>',
    ])
    for idx, (name, tag, detail, accent, mark) in enumerate(BUILDS, 1):
        top = 104 + (idx - 1) * 58
        if idx == 1:
            parts.append(f'<rect x="26.5" y="{top+.5}" width="460" height="55" rx="7" fill="#1e3427" stroke="#42634a"/>')
        else:
            parts.append(f'<path d="M26 {top+55}.5H486" stroke="{RULE}"/>')
        parts.extend([
            f'<g class="build-row build-{idx}">',
            f'<rect x="37.5" y="{top+12}.5" width="32" height="32" rx="7" fill="#132218" stroke="{RULE}"/>',
            f'<path d="{mark}" transform="translate(54 {top+28})" fill="none" stroke="{accent}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>',
            _label(83, top+34, name, 19, INK, weight=650, face=SANS),
            _label(237, top+22, tag, 10, accent, weight=630, tracking=.65),
            _label(237, top+39, detail, 13, INK, face=SANS),
            _label(473, top+33, f"0{idx}", 10, MUTED, anchor="end"),
            "</g>",
        ])
    parts.extend([
        '<path d="M526.5 67.5H816l16 16v85H526.5Z" fill="#2a281c" stroke="#665638"/>',
        '<path d="M536.5 84v68m284-70-11-11" fill="none" stroke="#a7844d" stroke-opacity=".8"/>',
        _label(550, 88, "BUILDATHON  /  RECOGNITION", 10, AMBER, weight=650, tracking=.8),
        _label(549, 120, "DrishtiNet", 24, INK, weight=660, face=SANS, tracking=-.3),
        _label(550, 144, "Google Startup Buildathon · Regional Finalist", 13, AMBER, face=SANS),
        _label(528, 200, "ACTIVITY BENCH", 11, INK, weight=620, tracking=.95),
        f'<circle class="bench-light" cx="828" cy="195" r="7" fill="{PINE}" opacity=".38"/>',
        f'<circle cx="828" cy="195" r="3" fill="{PINE}"/>',
        f'<path d="M527 209.5H833m-306 65h306M679.5 217v47m-53 18v46m104-46v46" stroke="{RULE}"/>',
        _stat(528, 242, 142, "GitHub contributions", _metric(_count(gh.get("total"))), PINE),
        _stat(697, 242, 127, label if streak is not None else "GitHub streak", _metric(streak, "d")),
        _stat(528, 308, 90, "LC solved", _metric(all_solved)),
        _stat(643, 308, 78, "LC hard", _metric(_count(solved.get("Hard"))), AMBER),
        _stat(747, 308, 77, "Max LC streak", _metric(_count((lc.get("calendar") or {}).get("max_streak")), "d")),
        close_svg(),
    ])
    return "\n".join(parts)


def render_info_card_svg(gh_data: dict, static: bool = False) -> str:
    gh_data = gh_data or {}
    total = _count(gh_data.get("total"))
    streak, label = _github_streak(gh_data)
    parts = _header(324, "Soumya Chakraborty: Open-source Contributor and engineering dossier",
                    "ENGINEERING  /  DOSSIER", "SOUMYACHAKRABORTY.DEV", "" if static else DOSSIER_MOTION)
    parts.extend([
        _label(30, 77, "LOCAL-FIRST SOFTWARE · Open-source Contributor", 11, PINE, weight=650, tracking=1.5),
        _label(27, 128, "Soumya Chakraborty", 42, INK, weight=660, face=SANS, tracking=-1.25),
        _label(30, 153, "Desktop apps, developer tools and multi-agent workflows", 15, MUTED, face=SANS),
        f'<path d="M30 172.5h487m-487 47h802" stroke="{RULE}"/>',
        _chip(30, 184, "RUST", PINE, featured=True), _chip(82, 184, "TYPESCRIPT", PINE, featured=True),
        _chip(171, 184, "SWIFT", PINE, featured=True), _chip(228, 184, "PYTHON", MUTED),
        _chip(292, 184, "GO", MUTED), _chip(330, 184, "C++", MUTED), _chip(374, 184, "SQL", MUTED),
        '<path d="M535.5 65.5h281l15 15v125h-296Z" fill="#26251b" stroke="#65573c"/>',
        '<path d="M547 77h118m145 1h9v10m0 98v8h-9M547 194h103" fill="none" stroke="#9a814f"/>',
        '<g class="seal-foil" aria-hidden="true">',
        '<path d="M572 151l-11 43 10-6 6 5 8-34m-3-6 9 39 5-6 10 4-11-40" fill="#665436" stroke="#caa66b" stroke-width="1.3" stroke-linejoin="round"/>',
        '<path d="M584 89l9 7 11 2 4 11 7 9-4 11-1 11-10 5-7 9-11-2-11 1-7-9-10-5-1-11-4-11 7-9 4-11 11-2Z" fill="url(#foil)"/>',
        '<circle cx="583" cy="122" r="22" fill="#333023" stroke="#f5d89a"/>',
        f'<path d="M583 109l3 8 9 .5-7 5.5 2.5 8.5-7.5-5-7.5 5 2.5-8.5-7-5.5 9-.5Z" fill="{AMBER}"/>',
        "</g>",
        _label(624, 105, "GOOGLE STARTUP BUILDATHON", 10, AMBER, weight=630, tracking=.15),
        _label(624, 136, "Regional Finalist", 20, INK, weight=650, face=SANS),
        _label(625, 161, "DrishtiNet", 14, AMBER, face=SANS),
        _label(30, 244, "ACTIVITY SNAPSHOT", 10, PINE, weight=650, tracking=1),
        _label(831, 244, "TOOLCHAIN", 10, AMBER, anchor="end", tracking=.9),
        f'<path class="manifest-strip" d="M30 254.5h802" pathLength="100" stroke-dasharray="100 100" stroke="{RULE}"/>',
        f'<path d="M223.5 269v36m203-36v36" stroke="{RULE}"/>',
        _stat(30, 286, 175, "GitHub contributions", _metric(total), INK, 25),
        _stat(246, 286, 160, label if streak is not None else "GitHub streak", _metric(streak, "d"), PINE, 25),
        _label(451, 281, "Tauri · GPUI · SQLite · Loro CRDT", 16, INK, weight=550, face=SANS),
        _label(451, 303, "macOS · Linux · Windows", 12, MUTED, face=SANS),
        close_svg(),
    ])
    return "\n".join(parts)

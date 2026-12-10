"""LeetCode profile artwork.

[INPUT]: api.index supplies solved counts, calendar activity and earned badges with cached PNG icons.
[OUTPUT]: render_card_svg draws the difficulty breakdown. render_badges_art draws the medal ledger.
[POS]: Uses profile_theme to draw the live LeetCode panels. api.index fetches their data.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

import re
import textwrap
from html import escape

from profile_theme import MONO, P, SANS, close_svg, open_svg

COLS, CELL_W, ROW_H = 3, 202, 80
MEDAL_LIGHT = (
    '<radialGradient id="medalLight" cx="50%" cy="42%" r="75%">'
    '<stop stop-color="#3d352c"/><stop offset=".64" stop-color="#24221f"/>'
    '<stop offset="1" stop-color="#17191c"/></radialGradient>'
    '<linearGradient id="struckRim" x1="0" y1="0" x2="1" y2="1">'
    f'<stop stop-color="{P("champ_hi")}"/><stop offset=".28" stop-color="{P("champagne")}"/>'
    f'<stop offset=".52" stop-color="{P("champ_lo")}"/><stop offset=".78" stop-color="{P("champagne")}"/>'
    f'<stop offset="1" stop-color="{P("champ_lo")}"/></linearGradient>'
    '<clipPath id="upperBevel"><path d="M67 151a52.5 52.5 0 0 1 105 0h-3a49.5 49.5 0 0 0-99 0Z"/></clipPath>'
)
RIM_MOTION = """
@media (prefers-reduced-motion: no-preference) {
  .rim-glint { animation: graze 1.2s cubic-bezier(.77,0,.175,1) .2s 1 both; }
  @keyframes graze { from { transform: translateX(0); } to { transform: translateX(145px); } }
}
"""


W, H = 860, 214
LC = {"Easy": P("steel"), "Medium": P("bronze"), "Hard": P("garnet")}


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


def solved_bar(solved: dict) -> str:
    summary = ", ".join(f"{name} {metric(solved.get(name))}" for name in LC)
    parts = [
        f'<g><title>Solved by difficulty: {summary}</title>',
        f'<rect x="37.5" y="148.5" width="205" height="23" rx="2" fill="{P("well")}" stroke="{P("rule_hi")}"/>',
    ]
    counts = [solved.get(name) for name in LC]
    if all(type(n) is int and n >= 0 for n in counts) and sum(counts):
        total = sum(counts)
        start = 40.0
        for name, color in LC.items():
            width = 200 * solved[name] / total
            if width:
                parts.append(f'<rect x="{start:.3f}" y="152" width="{width:.3f}" height="16" fill="{color}"/>')
                start += width
        parts.append('<rect x="40" y="152" width="200" height="16" fill="url(#engraving)"/>')
    parts.append(f'<path d="M40.5 175v6m20-6v3m20-3v3m20-3v3m20-3v3m20-3v6m20-6v3m20-3v3m20-3v3m20-3v3m20-3v6" stroke="{P("subtle")}"/></g>')
    return "\n".join(parts)


def difficulty_rows(solved: dict, totals: dict) -> str:
    parts = [f'<path d="M280.5 96.5H588m-307.5 49H588" stroke="{P("rule")}"/>']
    for i, (name, color) in enumerate(LC.items()):
        count, total = solved.get(name), totals.get(name)
        width = 304 * min(1, count / total) if type(count) is int and count >= 0 and type(total) is int and total > 0 else 0
        y = 72 + 49 * i
        bar_y = y + 11.5
        parts.extend([
            f'<path d="M281 {y - 10}h4v10h-4z" fill="{color}"/>',
            f'<text x="293" y="{y}" class="tier">{name}</text>',
            f'<text x="585" y="{y}" text-anchor="end" class="count">{metric(count)}'
            f'<tspan class="note"> / {metric(total)}</tspan></text>',
            f'<path d="M281 {bar_y}H585" stroke="{P("rule")}" stroke-width="5"/>',
            f'<path d="M281 {bar_y}h{width:.2f}" stroke="{color}" stroke-width="5"/>',
        ])
    return "\n".join(parts)


def render_card_svg(d: dict, static: bool = False) -> str:
    solved = d.get("solved") or {}
    total_solved = solved.get("All")
    if total_solved is None and all(type(solved.get(name)) is int and solved[name] >= 0 for name in LC):
        total_solved = sum(solved[name] for name in LC)
    totals = d.get("totals") or {}
    calendar = d.get("calendar") or {}
    username = str(d.get("username") or "soumya-chk101")
    username = escape(_ellipsize(username, 48))
    ranking = d.get("ranking")
    rank_label = f"Rank #{ranking:,}" if ranking is not None else "Rank —"
    active_days = calendar.get("active_days")
    label = pick_badge_label(d)
    short_label = _ellipsize(label, 24)
    title = f"LeetCode Stats: {metric(total_solved)} solved ({metric(solved.get('Hard'))} Hard)"
    css = f"""
    text {{ font-family: {MONO}; }}
    .label {{ fill: {P("muted")}; font-size: 11px; font-weight: 600; letter-spacing: .65px; }}
    .tier {{ fill: {P("ink")}; font: 600 14px -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; }}
    .note {{ fill: {P("muted")}; font-size: 12px; }}
    .count {{ fill: {P("ink")}; font-size: 14px; font-weight: 600; }}
    """
    defs = f"""
    <linearGradient id="plate" x2="0" y2="1"><stop stop-color="{P("surface")}"/><stop offset="1" stop-color="{P("chassis")}"/></linearGradient>
    <linearGradient id="well" x2="1" y2="0"><stop stop-color="#191d27"/><stop offset="1" stop-color="{P("chassis2")}"/></linearGradient>
    <pattern id="engraving" patternUnits="userSpaceOnUse" x="40" y="152" width="5" height="16">
      <path d="M.5 6v10" stroke="{P("well")}" stroke-opacity=".62"/>
      <path d="M1.5 7v9" stroke="{P("ink")}" stroke-opacity=".22"/>
    </pattern>
    """
    return "\n".join([
        open_svg(W, H, title, extra_css=css, extra_defs=defs),
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="6" fill="url(#plate)" stroke="{P("rule_hi")}"/>',
        f'<path d="M1 38.5H859" stroke="{P("rule")}"/>',
        f'<path d="M21 26V16h3v10zm5 0V12h3v14zm5 0v-7h3v7z" fill="{P("steel_hi")}"/>',
        f'<text x="44" y="24" class="label" style="fill:{P("ink")}">LEETCODE TELEMETRY</text>',
        f'<text x="836" y="24" class="note" text-anchor="end">leetcode.com/u/{username}</text>',
        f'<rect x="19.5" y="54.5" width="240" height="141" rx="4" fill="url(#well)" stroke="{P("rule_hi")}"/>',
        '<text x="39" y="78" class="label">PROBLEMS SOLVED</text>',
        f'<text x="36" y="136" font-size="58" font-weight="700" letter-spacing="-3.5" fill="{P("ink")}">{metric(total_solved)}</text>',
        solved_bar(solved),
        difficulty_rows(solved, totals),
        f'<path d="M611.5 56V195" stroke="{P("rule_hi")}"/>',
        '<text x="636" y="73" class="label">DAY MAX STREAK</text>',
        f'<text x="633" y="115" font-size="44" font-weight="600" letter-spacing="-2" fill="{P("champ_hi")}">{metric(calendar.get("max_streak"))}</text>',
        f'<g stroke="{P("champagne")}" stroke-linejoin="round">',
        '<path d="M640 137l-1 8 5-3 4 3 1-8" fill="#25221e"/>',
        f'<path d="M644 126l6 3v6l-6 4-6-4v-6z" fill="{P("champ_lo")}"/>',
        '<path d="m641 132 2 2 4-4" fill="none" stroke-width="1.3"/>',
        '</g>',
        f'<g><title>{escape(label)}</title><text x="659" y="139" font-size="12" fill="{P("champagne")}">{escape(short_label)}</text></g>',
        f'<path d="M635 152.5h201" stroke="{P("rule")}"/>',
        f'<text x="636" y="172" class="note">{rank_label}</text>',
        f'<text x="636" y="189" class="note">{metric(active_days)} active {"day" if active_days == 1 else "days"}</text>',
        close_svg(),
    ])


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


def icon_svg(badge: dict, cx: float, cy: int, size: int, icons: dict[str, str]) -> str:
    date = date_earned(badge)
    png = icons.get(str(badge.get("icon") or ""))
    if png:
        return (
            f'<image data-date="{escape(date)}" x="{cx - size / 2:g}" y="{cy - size / 2:g}" '
            f'width="{size}" height="{size}" href="data:image/png;base64,{png}" preserveAspectRatio="xMidYMid meet"/>'
        )
    days = milestone_days(badge)
    initials = "".join(word[0] for word in short_title(badge).split()[:3])
    mark = str(days) if days else initials.upper() or "LC"
    return (
        f'<text x="{cx:g}" y="{cy + 5}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="{size // 3}" font-weight="700" fill="{P("champagne")}">{escape(mark)}</text>'
    )


def title_svg(badge: dict, x: float, y: int, featured: bool = False) -> str:
    title = short_title(badge)
    size, width, leading = (18, 174, 20) if featured else (13, 137, 15)
    lines = textwrap.wrap(title, width=round(width / (size * .55)), max_lines=2, placeholder="…")
    color = P("champ_hi" if featured else "ink")
    weight = 650 if featured else 600
    spans = []
    for i, line in enumerate(lines):
        baseline = y + i * leading - (len(lines) - 1) * leading / 2
        fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if len(line) * size * .60 > width else ""
        spans.append(f'<tspan x="{x:g}" y="{baseline:g}"{fit}>{escape(line)}</tspan>')
    return (
        f'<text font-family="{SANS}" font-size="{size}" font-weight="{weight}" fill="{color}">'
        f'{"".join(spans)}</text>'
    )


def featured_medal(badge: dict, icons: dict[str, str], alone: bool, static: bool = False) -> str:
    offset = (W / 2 - 119.5) if alone else 0
    glint = "" if static else (
        f'<g clip-path="url(#upperBevel)"><path class="rim-glint" d="M50 96h9l-17 56h-9Z" '
        f'fill="{P("champ_hi")}"/></g>'
    )
    return f"""<g text-anchor="middle" transform="translate({offset:g} 0)">
  <title>{escape(badge_name(badge))} · {escape(date_earned(badge) or "—")}</title>
  <rect x="22.5" y="58.5" width="194" height="235" rx="4" fill="url(#medalLight)" stroke="{P("champ_lo")}"/>
  <text x="119.5" y="84" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{P("champagne")}">{category(badge)}</text>
  <path d="m104 185-6 36 12-6 7 9 6-34m5-5 13 35-12-5-6 9-8-34" fill="{P("champ_lo")}" stroke="#a39175" stroke-linejoin="round"/>
  <circle cx="119.5" cy="153" r="54" fill="{P("well")}" stroke="{P("champ_lo")}"/>
  <circle cx="119.5" cy="151" r="54" fill="url(#struckRim)" stroke="{P("champagne")}"/>
  <circle cx="119.5" cy="151" r="51" fill="none" stroke="{P("champ_lo")}" stroke-width="3" stroke-dasharray="1 3"/>
  {glint}
  <circle cx="119.5" cy="151" r="46" fill="{P("well")}" stroke="{P("champ_hi")}" stroke-width="1.5"/>
  {icon_svg(badge, 119.5, 151, 64, icons)}
  {title_svg(badge, 119.5, 247, featured=True)}
  <text x="119.5" y="277" font-family="{MONO}" font-size="11" fill="{P("champagne")}">{escape(date_earned(badge) or "—")}</text>
</g>"""


def ledger_entry(badge: dict, index: int, icons: dict[str, str]) -> str:
    row, col = divmod(index, COLS)
    x, y = 262 + col * CELL_W, 72 + row * ROW_H
    return f"""<g>
  <title>{escape(badge_name(badge))} · {escape(date_earned(badge) or "—")}</title>
  <path d="m{x} {y} 22 12.5v25L{x} {y + 50}l-22-12.5v-25Z" fill="{P("surface")}" stroke="{P("rule_hi")}"/>
  {icon_svg(badge, x, y + 25, 42, icons)}
  <text x="{x + 30}" y="{y + 3}" font-family="{MONO}" font-size="9" letter-spacing="1" fill="{P("muted")}">{category(badge)}</text>
  {title_svg(badge, x + 30, y + 28)}
  <text x="{x + 30}" y="{y + 53}" font-family="{MONO}" font-size="11" fill="{P("muted")}">{escape(date_earned(badge) or "—")}</text>
</g>"""


def render_badges_art(d: dict, static: bool, icons: dict[str, str]) -> str:
    username = str(d.get("username") or "soumya-chk101")
    records = d.get("badges")
    badges = sort_badges(records or [])
    count = len(badges)
    earned = str(count) if records is not None else "—"
    rows = (max(0, count - 1) + COLS - 1) // COLS
    height = 92 + max(3, rows) * ROW_H if count else 204
    parts = [
        open_svg(W, height, f"LeetCode Medals and Milestones: @{username}", extra_defs=MEDAL_LIGHT,
                 extra_css=RIM_MOTION if badges and not static else ""),
        f'<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="6" '
        f'fill="{P("chassis")}" stroke="{P("rule_hi")}"/>',
        f'<text x="22" y="31" font-family="{SANS}" font-size="21" font-weight="650" '
        f'fill="{P("ink")}">LeetCode medals and milestones</text>',
        f'<text x="838" y="29" text-anchor="end" font-family="{MONO}" font-size="10.5" '
        f'letter-spacing=".6" fill="{P("muted")}">{earned} EARNED  /  @{escape(_ellipsize(username.upper(), 40))}</text>',
        f'<path d="M22 46.5h816" stroke="{P("rule_hi")}"/>',
    ]
    if badges:
        featured = max(badges, key=milestone_days)
        badges.remove(featured)
        description = ", ".join(f"{badge_name(b)} {date_earned(b)}".strip() for b in [featured, *badges])
        parts.append(f"<desc>{escape(description)}</desc>")
        parts.append(featured_medal(featured, icons, alone=not badges, static=static))
        for row in range(1, rows):
            width = min(COLS, len(badges) - row * COLS) * CELL_W
            parts.append(f'<path d="M232 {56.5 + row * ROW_H}h{width}" stroke="{P("rule")}"/>')
        for col in range(1, min(COLS, len(badges))):
            occupied_rows = (len(badges) - col + COLS - 1) // COLS
            parts.append(
                f'<path d="M{231 + col * CELL_W} 61.5v{occupied_rows * ROW_H - 10}" stroke="{P("rule")}"/>'
            )
        parts.extend(ledger_entry(badge, i, icons) for i, badge in enumerate(badges))
    else:
        message = "NO BADGES RECORDED YET" if records is not None else "BADGE DATA UNAVAILABLE"
        parts.append(
            f'<text x="{W / 2}" y="{height / 2}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="11" fill="{P("muted")}">{message}</text>'
        )
    parts.extend([
        f'<path d="M22 {height - 27.5}h816" stroke="{P("rule")}"/>',
        f'<g font-family="{MONO}" font-size="9" fill="{P("muted")}">',
        f'<text x="22" y="{height - 11}">LEETCODE.COM/U/{escape(_ellipsize(username.upper(), 40))}</text>',
        f'<text x="838" y="{height - 11}" text-anchor="end">ANNUAL  /  CHALLENGE  /  QUEST LEDGER</text>',
        "</g>",
        close_svg(),
    ])
    return "\n".join(parts)

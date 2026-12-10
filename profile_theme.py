"""
[INPUT]: Receives card dimensions, accessible titles and the formatted visitor count.
[OUTPUT]: Supplies the shared SVG frame, typefaces, palette and visitor badge.
[POS]: Profile renderers share this module. The WSGI entry point supplies live data.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

from html import escape

PAL = {
    "chassis":   "#0c0e12",
    "chassis2":  "#12151c",
    "surface":   "#151820",
    "surface2":  "#1b202b",
    "well":      "#080a0d",
    "track":     "#1c212c",
    "rule":      "#242936",
    "rule_hi":   "#373f52",
    "ink":       "#f3f4f6",
    "muted":     "#a1a9b8",
    "subtle":    "#7d8799",
    "champagne": "#e0cfb4",
    "champ_hi":  "#efe3cf",
    "champ_lo":  "#595043",
    "champ_bg":  "#191612",
    "sage":      "#64a382",
    "sage_hi":   "#80bd9c",
    "sage_lo":   "#2c4e3f",
    "sage_bg":   "#121d18",
    "steel":     "#7c9cb8",
    "steel_hi":  "#9cb8d1",
    "steel_lo":  "#344659",
    "steel_bg":  "#131922",
    "bronze":    "#c79263",
    "garnet":    "#c2706d",
    "garnet_hi": "#d88b88",
    "garnet_lo": "#573131",
    "garnet_bg": "#1c1314",
}

MONO = "'SF Mono', ui-monospace, 'Cascadia Mono', Menlo, Consolas, monospace"
SANS = "'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"


def P(key: str) -> str:
    return PAL[key]


def crisp_style(extra: str = "") -> str:
    base = (
        "text{-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;}"
        "@media (prefers-reduced-motion: reduce){*{animation:none !important;transition:none !important;}}"
    )
    return f"<style>{base}{extra}</style>"


def open_svg(w: int, h: int, title: str = "", extra_css: str = "", extra_defs: str = "") -> str:
    aria = f' role="img" aria-label="{escape(title)}"' if title else ""
    ttl = f"<title>{escape(title)}</title>\n" if title else ""
    defs = (
        "<defs>\n"
        '  <linearGradient id="gPlate" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{P("chassis2")}"/>'
        f'<stop offset="100%" stop-color="{P("chassis")}"/>'
        "</linearGradient>\n"
        '  <linearGradient id="gBar" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#191d27"/>'
        f'<stop offset="100%" stop-color="{P("surface")}"/>'
        "</linearGradient>\n"
        f"{extra_defs}</defs>"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}"{aria} text-rendering="geometricPrecision" '
        f'shape-rendering="geometricPrecision">\n{ttl}{crisp_style(extra_css)}\n{defs}\n'
    )


def close_svg() -> str:
    return "</svg>\n"

def render_visitor_svg(count_str: str, static: bool = False) -> str:
    count = str(count_str or "—")
    digits = count.zfill(3) if count.isascii() and count.isdigit() else count
    divider = 139
    count_width = max(54, len(digits) * 8 + 24)
    width = divider + count_width
    return "\n".join((
        open_svg(width, 32, f"Profile views: {count}"),
        f'<path d="M5 .5H{width - .5}V25l-6.5 6.5H.5v-26Z" fill="#101318" stroke="#545c67"/>',
        '<path d="M5.5 1H32v23l-7 7H1V5Z" fill="#22272e"/>',
        '<g fill="none" stroke="#f2ce92" stroke-width="1.5" stroke-linejoin="round">'
        '<path d="M5.5 16Q15.5 2.5 25.5 16Q15.5 29.5 5.5 16Z"/>'
        '<circle cx="15.5" cy="16" r="3.5"/></g>',
        '<circle cx="16.6" cy="14.7" r="1" fill="#efe3cf"/>',
        f'<path d="M{divider} 6v20" stroke="#595043"/>',
        f'<text x="39" y="20" font-family="{MONO}" font-size="11" font-weight="600" '
        'letter-spacing=".45" fill="#f1f2f4">PROFILE VIEWS</text>',
        f'<text x="{divider + count_width / 2:g}" y="20.5" text-anchor="middle" '
        f'font-family="{MONO}" font-size="12" font-weight="700" fill="#f2ce92">{escape(digits)}</text>',
        close_svg(),
    ))

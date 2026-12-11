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
    divider = 148
    count_width = max(62, len(digits) * 8 + 25)
    width = divider + count_width
    motion = "" if static else """
@media (prefers-reduced-motion:no-preference) {
  .iris { animation:camera-iris .7s cubic-bezier(.2,.76,.25,1) both; transform-box:fill-box;transform-origin:center; }
  .counter-glaze { animation:stamp-counter .9s cubic-bezier(.17,.7,.25,1) both; }
  @keyframes camera-iris { from {transform:scale(.42);opacity:.4;} to {transform:none;opacity:1;} }
  @keyframes stamp-counter { from {opacity:.2;} to {opacity:1;} }
}
"""
    defs = """
<linearGradient id="meterPlate" x1="0%" y1="0%" x2="100%" y2="100%">
  <stop stop-color="#24382b"/><stop offset=".7" stop-color="#111b14"/><stop offset="1" stop-color="#101713"/>
</linearGradient>
<linearGradient id="meterFoil" x1="0%" y1="100%" x2="100%" y2="0%">
  <stop stop-color="#54432a"/><stop offset=".48" stop-color="#3a3322"/><stop offset="1" stop-color="#695238"/>
</linearGradient>
"""
    return "\n".join((
        open_svg(width, 36, f"Profile views: {count}", motion, defs),
        f'<rect x=".5" y=".5" width="{width - 1}" height="35" rx="7" fill="url(#meterPlate)" stroke="#4b6251"/>',
        f'<path d="M38.5 7v22M{divider - 1}.5 7v22" fill="none" stroke="#48604e"/>',
        '<path d="M7.5 11V8h5m12 0h5v3m0 14v3h-5m-12 0h-5v-3" fill="none" stroke="#60866b"/>',
        '<path d="M8 18c3.2-4.9 6.7-7 10.5-7s7.3 2.1 10.5 7c-3.2 4.9-6.7 7-10.5 7S11.2 22.9 8 18Z" fill="none" stroke="#9cf2ad" stroke-width="1.35"/>',
        '<g class="iris"><circle cx="18.5" cy="18" r="3.65" fill="#9cf2ad"/>'
        '<circle cx="19.85" cy="16.65" r="1.15" fill="#f0f5e9"/></g>',
        f'<text x="47" y="22" font-family="{MONO}" font-size="10" font-weight="650" '
        'letter-spacing=".45" fill="#f0f5e9">PROFILE VIEWS</text>',
        f'<rect class="counter-glaze" x="{divider + 5}" y="5.5" width="{count_width - 11}" height="25" '
        'rx="4" fill="url(#meterFoil)" stroke="#a48353"/>',
        f'<text x="{divider + count_width / 2:g}" y="23" text-anchor="middle" '
        f'font-family="{MONO}" font-size="14" font-weight="700" fill="#f7dd9c">{escape(digits)}</text>',
        close_svg(),
    ))

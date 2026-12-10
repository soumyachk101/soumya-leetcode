"""Render the engineering highlights and dossier panels.

[INPUT]: Accepts GitHub contribution and LeetCode statistics from api/index.py.
[OUTPUT]: Provides render_highlights_svg and render_info_card_svg.
[POS]: Combines fixed profile artwork with fetched metrics for the two profile panels.
[PROTOCOL]: Update this header on change, then check AGENTS.md
"""

from string import Template


PANEL = Template("""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="290" viewBox="0 0 860 290" role="img" aria-label="Engineering Highlights: Systems, Awards &amp; Telemetry" text-rendering="geometricPrecision" shape-rendering="geometricPrecision">
  <title>Engineering Highlights: Systems, Awards &amp; Telemetry</title>
  <style>
    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; fill: #f3f4f6; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
    .label, .metric { font-family: 'SF Mono', ui-monospace, 'Cascadia Mono', Menlo, Consolas, monospace; }
    .label { font-size: 10px; font-weight: 600; letter-spacing: .8px; fill: #a1a9b8; }
    .name { font-size: 18px; font-weight: 700; }
    .note { font-size: 13px; }
    .secondary { font-size: 12.5px; fill: #a1a9b8; }
    .metric { font-size: 19px; font-weight: 700; }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
  </style>
  <defs>
    <linearGradient id="plate" x2="0%" y2="100%"><stop stop-color="#151820"/><stop offset="1" stop-color="#0c0e12"/></linearGradient>
    <linearGradient id="signal" x2="100%" y2="0%"><stop stop-color="#263342"/><stop offset="1" stop-color="#151820"/></linearGradient>
  </defs>
  <rect x=".5" y=".5" width="859" height="289" rx="6" fill="url(#plate)" stroke="#373f52"/>
  <text x="24" y="29" font-size="20" font-weight="700">ENGINEERING HIGHLIGHTS</text>
  <text x="836" y="27" text-anchor="end" class="label">SYSTEMS · AWARDS · TELEMETRY</text>
  <path d="M24 41.5H836" stroke="#373f52"/>
  <path d="M20.5 52.5H493.5l9 9v42H20.5Z" fill="url(#signal)" stroke="#435667"/>
  <path d="M22 162.5H503 M22 219.5H503 M521.5 52V272" fill="none" stroke="#373f52"/>

  <g aria-hidden="true" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <g transform="translate(42 78)">
      <path d="M-10 0h5c5 0 6-10 11-10h5M-6 0H11M-5 0c5 0 6 10 11 10h5" stroke="#9cb8d1" stroke-width="1.8"/>
      <path d="m-12-4 4 4-4 4-4-4Z" fill="#c5d7e5"/>
      <path d="M9-13h6v6H9Zm0 10h6v6H9Zm0 10h6v6H9Z" fill="#9cb8d1"/>
    </g>
    <g transform="translate(42 136)" stroke="#a1a9b8" stroke-width="1.6">
      <ellipse rx="16" ry="7" transform="rotate(-34)"/>
      <circle r="3.5" fill="#a1a9b8" stroke="none"/><circle cx="11" cy="-9" r="2.7" fill="#f3f4f6" stroke="none"/>
    </g>
    <g transform="translate(42 193)" stroke="#a1a9b8" stroke-width="1.6">
      <path d="m-13-5 13-7 13 7L0 2Zm0 6L0 8l13-7m-26 6L0 14l13-7"/>
    </g>
    <g transform="translate(42 249)" stroke="#a1a9b8" stroke-width="1.6">
      <path d="M-8 8V-8m15 1v3c0 5-3 7-9 7h-5"/>
      <g fill="#151820"><circle cx="-8" cy="-9" r="3"/><circle cx="-8" cy="10" r="3"/><circle cx="7" cy="-8" r="3"/></g>
    </g>
  </g>

  <g transform="translate(70 0)">
    <text y="73" class="label" style="fill:#9cb8d1">MULTI-AGENT CLIENT</text>
    <text y="94" class="name">Ensembyte</text>
    <text y="131" class="label">DEVICE ENGINE</text>
    <text y="152" class="name">Orbit</text>
    <text y="188" class="label">WORKTREE MEMORY</text>
    <text y="209" class="name">SwarmAI</text>
    <text y="245" class="label">AI PR REVIEW</text>
    <text y="266" class="name">VERCODE</text>
  </g>
  <g transform="translate(235 0)">
    <text y="75" class="note">Swift ∞ Hydra parallel heads</text>
    <text y="93" class="secondary">GPUI + Loro CRDT across OS</text>
    <text y="133" class="note">Lightweight orchestration runtime</text>
    <text y="151" class="secondary">Drives Claude Code, Cursor &amp; Codex</text>
    <text y="190" class="note">Hybrid BM25 + dense n-gram</text>
    <text y="208" class="secondary">Shared recall across parallel worktrees</text>
    <text y="247" class="note">Deterministic static analysis</text>
    <text y="265" class="secondary">Semgrep &amp; ESLint + task-routed LLM</text>
  </g>

  <g transform="translate(543 0)">
    <text y="68" class="label">VERIFIED RECOGNITION</text>
    <text y="95" font-size="13.5" font-weight="600">Credow · FusioniX '26 Joint Winner</text>
    <text y="117" font-size="13.5" font-weight="600">DrishtiNet · DeepMind × Cloud '26 Finalist</text>
    <text y="143" class="secondary">ISRO BAH '26 · Hacktoberfest '26 · SWOC S7</text>
    <path d="M0 161.5H293" stroke="#373f52"/>
    <text y="184" class="label">LIVE TELEMETRY</text>
    <text y="208" class="metric">${gh_total}</text>
    <text y="225" class="secondary">Contributions</text>
    <text x="158" y="208" class="metric">${gh_streak}</text>
    <text x="158" y="225" class="secondary">${gh_streak_label}</text>
    <text y="253" class="metric">${lc_all}</text>
    <text y="270" class="secondary">LC solved</text>
    <text x="97" y="253" class="metric">${lc_hard}</text>
    <text x="97" y="270" class="secondary">Hard</text>
    <text x="187" y="253" class="metric">${lc_streak}</text>
    <text x="187" y="270" class="secondary">Max LC streak</text>
  </g>
</svg>
""")

DOSSIER = Template("""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="286" viewBox="0 0 860 286" role="img" aria-label="Soumya Chakraborty: Engineering Dossier" text-rendering="geometricPrecision" shape-rendering="geometricPrecision">
  <title>Soumya Chakraborty: Engineering Dossier</title>
  <style>
    text { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; fill: #f3f4f6; -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
    .label, .technical { font-family: 'SF Mono', ui-monospace, 'Cascadia Mono', Menlo, Consolas, monospace; }
    .label { font-size: 10px; letter-spacing: 1px; font-weight: 600; fill: #a1a9b8; }
    .lead { font-size: 15px; font-weight: 600; }
    .detail { font-size: 13px; fill: #a1a9b8; }
    .technical { font-size: 11px; fill: #a1a9b8; }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
  </style>
  <defs>
    <linearGradient id="plate" x2="0%" y2="100%"><stop stop-color="#151820"/><stop offset="1" stop-color="#0c0e12"/></linearGradient>
    <linearGradient id="medal" x1="0%" y1="0%" x2="100%" y2="85%"><stop stop-color="#efe3cf"/><stop offset=".55" stop-color="#e0cfb4"/><stop offset="1" stop-color="#a69377"/></linearGradient>
  </defs>
  <rect x=".5" y=".5" width="859" height="285" rx="6" fill="url(#plate)" stroke="#373f52"/>
  <g class="label">
    <text class="label" x="24" y="25">ENGINEERING DOSSIER</text>
    <text class="label" x="836" y="25" text-anchor="end">PROFILE &amp; ARCHITECTURE SPEC</text>
  </g>
  <path d="M24 38.5H836 M325.5 53V266 M579.5 53V266 M344 155.5H836" fill="none" stroke="#373f52"/>
  <text x="24" y="67" class="label">IDENTITY</text>
  <text x="23" y="98" font-size="25" font-weight="700">Soumya Chakraborty</text>
  <text x="24" y="122" class="detail">B.Tech CSE · Kolkata, IN</text>
  <text x="24" y="143" class="technical">soumyachakraborty.dev</text>

  <path d="M24.5 162.5H295.5L307.5 174.5V263.5H24.5Z" fill="#151820" stroke="#4a443d"/>
  <g transform="translate(59 204)" aria-hidden="true">
    <path d="m-13 11-6 28 12-7 6 6 4-26m0-2 7 27 5-7 10 2-11-26" fill="#595043" stroke="#a69377" stroke-width="1.2" stroke-linejoin="round"/>
    <path d="m0-24 20 11v23L0 22l-20-12v-23Z" fill="url(#medal)"/>
    <path d="m0-18 15 8V8L0 17l-15-9v-18Z" fill="#191d27"/>
    <path d="M0-13 3-3 11 0 3 3 0 12-3 3-11 0-3-3Z" fill="#efe3cf"/>
  </g>
  <text x="95" y="184" class="label" style="fill:#e0cfb4">DEEPMIND × CLOUD '26</text>
  <text x="94" y="209" font-size="19" font-weight="700" fill="#efe3cf" style="fill:#efe3cf">Regional Finalist</text>
  <text x="95" y="231" class="detail">DrishtiNet · 10 City Buildathons</text>
  <text x="95" y="250" class="technical">Nov 28, 2026 · Pitch Showcase</text>

  <g transform="translate(347 0)">
    <text y="68" class="label">LANGUAGES</text>
    <text y="96" class="lead">Rust · TypeScript · Swift</text>
    <text y="118" class="detail">Python · Go / C++ · SQL</text>
    <text y="138" class="technical">macOS · Linux · Windows</text>
    <text y="182" class="label">ENGINEERING FOCUS</text>
    <text y="210" class="lead">Multi-Agent Orchestration</text>
    <text y="232" class="detail">Deterministic Static Analysis</text>
    <text y="252" class="technical">Attack-Path Risk &amp; x402 Vaults</text>
  </g>
  <g transform="translate(602 0)">
    <text y="68" class="label">RUNTIMES &amp; SYNC</text>
    <text y="96" class="lead">Hydra · GPUI · Tauri v2</text>
    <text y="118" class="detail">Loro CRDT · SQLite Local-First</text>
    <text y="138" class="technical">Parallel Git Worktree Isolation</text>
    <text y="182" class="label">SHIP LOG &amp; TELEMETRY</text>
    <text y="210" class="lead">FusioniX '26 Joint Winner</text>
    <text y="232" class="detail">Credow · Algorand track</text>
    $activity
  </g>
</svg>
""")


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


def render_highlights_svg(gh: dict, lc: dict, static: bool = False) -> str:
    gh = gh or {}
    lc = lc or {}
    solved = lc.get("solved") or {}
    all_solved = _count(solved.get("All"))
    if all_solved is None:
        levels = [_count(solved.get(level)) for level in ("Easy", "Medium", "Hard")]
        if all(value is not None for value in levels):
            all_solved = sum(levels)
    streak, label = _github_streak(gh)
    return PANEL.substitute(
        gh_total=_metric(_count(gh.get("total"))),
        gh_streak=_metric(streak, "d"),
        gh_streak_label=label if streak is not None else "GitHub streak",
        lc_all=_metric(all_solved),
        lc_hard=_metric(_count(solved.get("Hard"))),
        lc_streak=_metric(_count((lc.get("calendar") or {}).get("max_streak")), "d"),
    )


def render_info_card_svg(gh_data: dict, static: bool = False) -> str:
    gh_data = gh_data or {}
    total = _count(gh_data.get("total"))
    streak, label = _github_streak(gh_data)
    figures = []
    if total is not None:
        unit = "contribution" if total == 1 else "contributions"
        figures.append(f"{total:,} {unit}")
    if streak is not None:
        figures.append(f"{streak:,}d {label.lower()}")
    activity = " · ".join(figures) or "Activity unavailable"
    lines = figures if len(activity) > 34 else [activity]
    return DOSSIER.substitute(activity="".join(
        f'<text y="{252 + index * 16}" class="technical">{line}</text>'
        for index, line in enumerate(lines)
    ))

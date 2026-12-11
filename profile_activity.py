"""Editorial animated SVG instruments for LeetCode cadence and the GitHub contribution atlas.

[INPUT]: Normalized activity snapshots from api/index.py.
[OUTPUT]: Three standalone data-driven SVGs, including static and reduced-motion views.
[POS]: Activity renderers for the public image routes; profile_theme supplies SVG framing.
"""

import datetime as dt
import math
from html import escape
from itertools import groupby
from statistics import median

from profile_theme import MONO, SANS, close_svg, open_svg

INK = "#f0f5e9"
MUTE = "#b6c3b6"
QUIET = "#95a79b"
PINE = "#9cf2ad"
AMBER = "#f0cd83"
RULE = "#35483b"

def _safe(value):
    return escape(str(value), quote=True)

def _count(d, k, *, grouped=False):
    v = d.get(k)
    return "—" if v is None else f"{v:,}" if grouped else str(v)

def _text(x, y, label, size=14, color=MUTE, *, weight=450, anchor="start", spacing=0, face=MONO):
    return (f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size:g}" '
            f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}" '
            f'letter-spacing="{spacing:g}">{_safe(label)}</text>')

def _value(x,y,label,width=220,size=50,**kw):
    return _text(x,y,label,min(size,width/max(1,len(str(label))*.64)),INK,weight=640,spacing=-1.5,**kw)

def _defs():
    return """
<linearGradient id="mesh-bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#202e23"/><stop offset=".48" stop-color="#101713"/><stop offset="1" stop-color="#101a15"/></linearGradient>
<linearGradient id="warm-metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#efe2aa"/><stop offset=".38" stop-color="#f4c77d"/><stop offset="1" stop-color="#ad8151"/></linearGradient>
<linearGradient id="signal" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#597b60"/><stop offset="1" stop-color="#b2fac3"/></linearGradient>
<linearGradient id="weekly-ink" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#83e7aa" stop-opacity=".4"/><stop offset="1" stop-color="#83e7aa" stop-opacity=".02"/></linearGradient>
<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 .5H.5V20" fill="none" stroke="#738e79" stroke-opacity=".078"/></pattern>"""

def _css(static):
    if static:
        return ""
    return """
@media (prefers-reduced-motion: no-preference){
  .rule-in{transform-box:fill-box;transform-origin:left center;animation:scale-rule 1.1s cubic-bezier(.23,.78,.22,1) both}
  .chip-in{animation:stage .65s cubic-bezier(.23,.78,.22,1) both}
  .chip-b{animation-delay:.12s}.chip-c{animation-delay:.21s}
  .turn-page{transform-box:fill-box;transform-origin:center bottom;animation:turn-leaf .95s cubic-bezier(.18,.68,.22,1) both}
  .trace-in{animation:trace 1.25s cubic-bezier(.25,.73,.25,1) both}
  .sector{animation:sector-in .55s ease-out both}
  @keyframes scale-rule{from{transform:scaleX(0)}to{transform:scaleX(1)}}
  @keyframes stage{from{opacity:.18;transform:translateY(4px)}to{opacity:1;transform:none}}
  @keyframes turn-leaf{from{opacity:.5;transform:translateY(-4px) rotate(-3deg)}to{opacity:1;transform:none}}
  @keyframes trace{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
  @keyframes sector-in{from{opacity:.45}to{opacity:1}}
}"""

def _frame(h, title, static, *, extra_defs=""):
    return [open_svg(860,h,title,extra_css=_css(static),extra_defs=_defs()+extra_defs),
            f'<rect x=".5" y=".5" width="859" height="{h-1}" rx="17" fill="url(#mesh-bg)" stroke="{RULE}"/>',
            f'<rect x="1" y="1" width="858" height="{h-2}" rx="17" fill="url(#grid)"/>']

def _eyebrow(parts, label, handle, accent):
    parts.extend([f'<path d="M25 23h4v8h-4zm7-3h4v11h-4zm7-3h4v14h-4Z" fill="{accent}"/>',
                  _text(57,29,label,13,INK,weight=620,spacing=1.5),
                  _text(835,29,handle,12,QUIET,anchor="end"),
                  f'<path d="M24 44.5H836" stroke="{RULE}"/>'])

def _ticks(x,y,r,accent):
    ticks=[]
    for i in range(31):
        a=math.radians(150+i*8)
        inside = r - (7 if i%5==0 else 3)
        ticks.append(f'<path d="M{x+math.cos(a)*inside:.1f} {y+math.sin(a)*inside:.1f}L{x+math.cos(a)*r:.1f} {y+math.sin(a)*r:.1f}" stroke="{accent if i%5==0 else RULE}" stroke-width="1.5"/>')
    return "".join(ticks)

def _gauge(cx,cy,current,longest):
    acc = PINE
    # The dial measures an actual ratio, not fabricated daily history.
    usable = isinstance(current,int) and isinstance(longest,int) and longest>0 and 0 <= current <= longest
    frac = current/longest if usable else None
    def pos(deg,r):
        rad=math.radians(deg)
        return f"{cx+r*math.cos(rad):.1f} {cy+r*math.sin(rad):.1f}"
    def arc(end):
        return f"M{pos(150,51)}A51 51 0 {int(end-150>180)} 1 {pos(end,51)}"
    parts=['<g><title>Current streak relative to longest streak</title>',_ticks(cx,cy,61,acc),
           f'<path d="{arc(390)}" fill="none" stroke="#334738" stroke-width="5.5" stroke-linecap="round"/>']
    if frac is not None and frac>0:
        parts.append(f'<path class="trace-in" d="{arc(150+240*frac)}" fill="none" stroke="url(#signal)" stroke-width="5.5" stroke-linecap="round" pathLength="100" stroke-dasharray="100 100"/>')
    percent = f"{100*frac:.0f}%" if frac is not None else "—"
    parts.extend([_text(cx,cy+7,percent,22,acc,weight=600,anchor="middle"),
                  _text(cx,cy+25,"OF BEST",9,QUIET,anchor="middle",spacing=1),"</g>"])
    return "".join(parts)

def render_github_streak_svg(gh: dict, static: bool=False) -> str:
    current,record,total=(_count(gh,"current_streak"),_count(gh,"longest_streak"),_count(gh,"total",grouped=True))
    best=gh.get("best_day") or {}
    parts=_frame(223,f"GitHub shipping velocity: current streak {current} days; longest {record}; {total} contributions",static)
    _eyebrow(parts,"GITHUB  /  STREAK MONITOR","@"+str(gh.get("username") or "soumyachk101"),PINE)
    parts.extend([_text(30,76,"CURRENT STREAK",12,MUTE,weight=600,spacing=1.4),
                  _value(24,156,current,235,83),_text(31,185,"consecutive days",17,INK,face=SANS),
                  _gauge(297,129,gh.get("current_streak"),gh.get("longest_streak")),
                  f'<path d="M388.5 68v124m238-124v124" stroke="{RULE}"/>',
                  '<g class="chip-in chip-b">',_text(414,91,"LONGEST STREAK",12,MUTE,weight=600,spacing=1),
                  _value(410,147,record,193,49),_text(414,173,"days on record",15,QUIET,face=SANS),'</g>',
                  '<g class="chip-in chip-c">',_text(654,91,"CONTRIBUTIONS",12,MUTE,weight=600,spacing=1),
                  _value(650,147,total,175,44),_text(654,173,"last 12 months",15,QUIET,face=SANS),'</g>',
                  f'<path d="M24 202.5H836" stroke="{RULE}"/>',
                  _text(30,217,"BEST DAY  /  "+_count(best,"count",grouped=True)+" contributions",10,QUIET,spacing=.65),
                  close_svg()])
    return "\n".join(parts)

def render_streak_svg(d: dict, static: bool=False) -> str:
    cal=d.get("calendar") or {}; solved=d.get("solved") or {}
    record=_count(cal,"max_streak"); days=_count(cal,"active_days",grouped=True); total=_count(solved,"All",grouped=True)
    parts=_frame(228,f"LeetCode cadence: {record} day max streak; {days} active days; {total} problems solved",static)
    _eyebrow(parts,"LEETCODE  /  CADENCE","@"+str(d.get("username") or "soumya-chk101"),AMBER)
    # Archive leaves and binding are illustration, intentionally not a fictitious activity timeline.
    parts.extend(['<g aria-hidden="true"><path d="M34 80l155-9 7 121-156 10Z" fill="#253629" stroke="#435a40"/><path d="M32 77l156-4 4 120-157 6Z" fill="#26372c" stroke="#50694e"/></g>',
                  '<g class="turn-page"><rect x="34" y="70" width="154" height="123" rx="5" fill="url(#warm-metal)" stroke="#f4d69a"/>',
                  '<path d="M34 92h154" stroke="#756443"/><path d="M64 76V66a4 4 0 0 1 8 0v10m80 0V66a4 4 0 0 1 8 0v10" fill="none" stroke="#2b3224" stroke-width="3"/>',
                  _text(110,149,record,min(59,127/max(1,len(record)*.62)),"#18261c",weight=700,anchor="middle",spacing=-2),
                  _text(111,173,"DAYS",12,"#334431",weight=660,anchor="middle",spacing=2.1),'</g>',
                  _text(213,106,"Longest",29,INK,weight=590,face=SANS),
                  _text(213,140,"solve streak",29,INK,weight=590,face=SANS),
                  _text(214,167,"PERSONAL BEST",11,AMBER,weight=610,spacing=1.4),
                  f'<path d="M404.5 70v124m216-124v124" stroke="{RULE}"/>',
                  '<g class="chip-in chip-b">',_text(430,95,"ACTIVE DAYS",12,MUTE,weight=600,spacing=1.3),
                  _value(427,153,days,164,55),_text(431,178,"days with activity",15,QUIET,face=SANS),'</g>',
                  '<g class="chip-in chip-c">',_text(646,95,"PROBLEMS SOLVED",12,MUTE,weight=600,spacing=1.1),
                  _value(642,153,total,179,55),_text(646,178,f"{_count(solved,'Hard')} hard · {_count(solved,'Medium')} medium",14,QUIET,face=SANS),'</g>',
                  f'<path d="M24 207.5H836" stroke="{RULE}"/>',close_svg()])
    return "\n".join(parts)

LEVEL_COLORS = ("#18251e", "#305a3b", "#468655", "#66b77b", "#9cf2ad")
MONTH_NAMES = (
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)


def percentile_tiers(days: list[dict]) -> list[int]:
    """Map daily contribution counts to 0..4 visual tiers without losing baseline nuance."""
    # The caller passes only observed days. A recorded zero always uses the empty tier.
    nz = sorted(int(d.get("count", 0)) for d in days if int(d.get("count", 0)) > 0)
    if len(nz) < 12:
        return [
            max(1, min(4, int(d.get("level") or 1))) if int(d["count"]) > 0 else 0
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


def _weekly_trace(weekly: list[int | None], peak: int, static: bool) -> str:
    left, right, top, baseline = 22, 246, 249, 280
    parts = [f'<path d="M{left} {top}H{right}" stroke="{RULE}" stroke-dasharray="2 4"/>',
             f'<path d="M{left} {baseline}H{right}" stroke="{RULE}"/>']
    step = (right - left) / max(1, len(weekly))
    for recorded, run in groupby(enumerate(weekly), key=lambda item: item[1] is not None):
        if not recorded:
            continue
        points = [(left + (col + .5) * step,
                   baseline - (value / max(1, peak)) ** .5 * (baseline - top))
                  for col, value in run]
        if len(points) == 1:
            x, y = points[0]
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2" fill="{PINE}"/>')
            continue
        line = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in points)
        parts.append(f'<path d="{line} V{baseline} H{points[0][0]:.2f}Z" fill="url(#weekly-ink)"/>')
        parts.append(f'<path d="{line}" fill="none" stroke="{PINE}" stroke-width="1.6" stroke-linejoin="round"/>')
        if not static:
            parts.append(f'<path class="trace-in" d="{line}" fill="none" stroke="{INK}" stroke-opacity=".78" '
                         'stroke-width="1.6" stroke-linejoin="round" pathLength="100" stroke-dasharray="100 100"/>')
    if peak:
        for col, value in enumerate(weekly):
            if value == peak:
                x = left + (col + .5) * step
                parts.append(f'<circle cx="{x:.2f}" cy="{top}" r="1.9" fill="{INK}"/>')
    return "\n".join(parts)


def _calendar_band(weeks, start_col, stop_col, first, last, grid_start,
                   y, pitch, cell, best_date, peak, static) -> str:
    """Draw consecutive Sunday columns, leaving dates outside the window blank."""
    left, right = 304, 844
    row_step = cell + 2
    parts = []
    months = []
    previous_month = None
    for row, label in enumerate(("Su", "Mo", "Tu", "We", "Th", "Fr", "Sa")):
        baseline = y + row * row_step + cell / 2 + 3
        parts.append(f'<text x="{left - 4}" y="{baseline:.1f}" text-anchor="end" '
                     f'font-size="9" fill="{QUIET}">{label}</text>')

    for col in range(start_col, stop_col):
        week = weeks[col]
        sunday = grid_start + dt.timedelta(weeks=col)
        center = left + (col - start_col + .5) * pitch
        x = center - cell / 2
        total = sum(count for _, count, _ in week.values())
        summary = f'Week of {sunday.isoformat()}: {total:,} contributions' if week else (
            f'Week of {sunday.isoformat()}: no observations')
        if week and len(week) < 7:
            summary += f' ({len(week)}/7 days recorded)'
        is_peak = peak > 0 and total == peak
        if is_peak:
            summary += ' · Peak week'
        pad = min(1.4, (pitch - cell) / 2)
        frame_width = cell + 2 * pad
        frame_height = 6 * row_step + cell + 2 * pad
        stroke = f' stroke="{PINE}" stroke-width="1"' if is_peak else ""
        delay = ((col - start_col) * .019 + (.13 if start_col else 0))
        motion = "" if static else f' class="sector" style="animation-delay:{delay:.3f}s"'
        parts.append(f'<g{motion}><title>{summary}</title><rect x="{x - pad:.1f}" y="{y - pad:.1f}" '
                     f'width="{frame_width:.1f}" height="{frame_height:.1f}" rx="3" '
                     f'fill="transparent"{stroke}/>')
        for row in range(7):
            day = sunday + dt.timedelta(days=row)
            if day < first or day > last:
                continue
            month = (day.year, day.month)
            if month != previous_month:
                label = MONTH_NAMES[day.month - 1]
                if previous_month is None or previous_month[0] != day.year:
                    label += f' {day.year}'
                months.append((x, label))
                previous_month = month
            cy = y + row * row_step
            if row not in week:
                parts.append(f'<g><title>{day.isoformat()}: no contribution data</title>'
                             f'<rect x="{x:.1f}" y="{cy:.1f}" width="{cell:.1f}" '
                             f'height="{cell:.1f}" fill="transparent"/>'
                             f'<path d="M{center - cell * .2:.1f} {cy + cell * .7:.1f} '
                             f'l{cell * .4:.1f} {-cell * .4:.1f}" stroke="{QUIET}"/></g>')
                continue
            date, count, tier = week[row]
            border = ""
            if date == best_date:
                border = f' stroke="{INK}" stroke-width="1.7"'
            elif tier == 0:
                border = f' stroke="{RULE}" stroke-width=".8"'
            parts.append(f'<rect x="{x:.1f}" y="{cy:.1f}" width="{cell:.1f}" '
                         f'height="{cell:.1f}" rx="2" fill="{LEVEL_COLORS[tier]}"{border}>'
                         f'<title>{escape(date)}: {count:,} contributions</title></rect>')
        parts.append('</g>')

    # A Sunday column can contain two months. Keep both labels on the plate.
    labels = []
    next_x = left
    for x, label in months:
        width = len(label) * 6
        label_x = max(x, next_x)
        labels.append((label_x, width, label))
        next_x = label_x + width + 6
    end_x = right
    for x, width, label in reversed(labels):
        label_x = min(x, end_x - width)
        parts.append(f'<text x="{label_x:.1f}" y="{y - 7:.1f}" font-size="10">{label}</text>')
        end_x = label_x - 6
    return "\n".join(parts)


def render_github_heatmap_svg(data: dict, static: bool = False) -> str:
    w, h = 860, 414
    days = sorted(data.get("days") or [], key=lambda day: day["date"])
    observed = [day for day in days if day.get("count") is not None]
    recorded_total = sum(int(day["count"]) for day in observed)
    total = data.get("total")
    if total is None and observed:
        total = recorded_total
    total_label = f"{int(total):,}" if total is not None else "—"
    best = max(observed, key=lambda day: int(day["count"]), default=data.get("best_day") or {})
    best_count = best.get("count")
    best_label = f"{int(best_count):,}" if best_count is not None else "—"
    best_date = str(best.get("date") or "") if best_count and int(best_count) > 0 else ""
    best_ties = sum(int(day["count"]) == int(best_count) for day in observed) if best_date else 0
    best_note = f"First of {best_ties} tied days" if best_ties > 1 else ""
    streak = data.get("current_streak")
    streak_label = f"{streak}d" if streak is not None else "—"
    active = sum(int(day["count"]) > 0 for day in observed)
    active_label = f"{active} active days" if observed else "Activity unavailable"
    mean_day = f"{recorded_total / len(observed):.1f}" if observed else "—"

    weeks = []
    period = "Dates unavailable"
    has_missing = False
    if days:
        first, last = (dt.date.fromisoformat(day["date"]) for day in (days[0], days[-1]))
        grid_start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
        weeks = [{} for _ in range((last - grid_start).days // 7 + 1)]
        for day, tier in zip(observed, percentile_tiers(observed)):
            date = dt.date.fromisoformat(day["date"])
            col, row = divmod((date - grid_start).days, 7)
            weeks[col][row] = (day["date"], int(day["count"]), tier)
        week_unit = "week" if len(weeks) == 1 else "weeks"
        period = f"{len(weeks)} {week_unit} · {first.isoformat()} – {last.isoformat()}"
        has_missing = len(observed) < (last - first).days + 1
        if not observed:
            active_label = "No contribution data"
        elif has_missing:
            active_label += f" · {len(observed)} days recorded"

    weekly = [sum(count for _, count, _ in week.values()) if week else None for week in weeks]
    samples = [value for value in weekly if value is not None]
    peak = max(samples, default=0)
    median_label = f"{median(samples):,g}" if samples else "—"
    peak_label = f"{peak:,}" if samples else "—"
    peak_note = "No weekly data"
    if samples:
        peak_note = "No positive weeks"
        if peak:
            ties = weekly.count(peak)
            if ties == 1:
                peak_start = grid_start + dt.timedelta(weeks=weekly.index(peak))
                peak_note = f"Peak week of {peak_start.isoformat()}"
            else:
                peak_note = f"{ties} weeks tied for peak"

    total_heading = "RECORDED CONTRIBUTIONS" if has_missing and data.get("total") is None else "ANNUAL CONTRIBUTIONS"
    parts = _frame(h, f"GitHub Contribution Matrix: {total_label} contributions", static)
    _eyebrow(parts, "GITHUB  /  CONTRIBUTION ATLAS", "@"+str(data.get("username") or "soumyachk101"), PINE)
    parts.extend([f'<g transform="translate(0 47)" font-family="{MONO}" fill="{MUTE}" font-size="11">',
        '<path d="M11 11h249v307H11z" fill="#14221a" stroke="#344c3a"/>',
        f'<path d="M24 116.5h219m-219 94h219M16 326.5h828" stroke="{RULE}"/>',
        _text(23,35,total_heading,11,QUIET,weight=620,spacing=1),
        _value(20,84,total_label,224,52),_text(23,105,active_label,11,PINE),
        _text(23,140,"Best day",12,MUTE),_text(245,140,best_label,18,INK,anchor="end",weight=610),
        _text(23,156,best_note,10,QUIET),_text(245,156,best_date,10,QUIET,anchor="end"),
        _text(23,178,"Current streak",12,MUTE),_text(245,178,streak_label,16,INK,anchor="end"),
        _text(23,199,"Daily mean",12,MUTE),_text(245,199,mean_day,16,INK,anchor="end"),
        _text(23,235,"WEEKLY TOTALS",11,INK,weight=620,spacing=.8),_text(246,235,"SQRT SCALE",10,QUIET,anchor="end"),
        _text(23,299,f"Median {median_label}/wk",11,MUTE),_text(246,299,f"Peak {peak_label}",11,MUTE,anchor="end"),
        _text(23,312,peak_note,10,QUIET),
        _text(24,348,"SYNC  /  "+str(data.get("fetched") or "—"),10.5,QUIET,spacing=.4),
        _text(284,24,"Activity by day",19,INK,weight=620,face=SANS),_text(844,24,period,10.5,QUIET,anchor="end"),
        _weekly_trace(weekly,peak,static),
    ])

    if weeks:
        cols = len(weeks)
        two_bands = cols > 27
        band_cols = (cols + 1) // 2 if two_bands else cols
        pitch = min(30, 540 / band_cols)
        cell = min(15 if two_bands else 24, pitch * .82)
        tops = (56, 201) if two_bands else ((358 - (7 * cell + 12)) / 2,)
        for band, top in enumerate(tops):
            start = band * band_cols
            parts.append(_calendar_band(weeks, start, min(start + band_cols, cols), first, last,
                                        grid_start, top, pitch, cell, best_date, peak, static))
    else:
        parts.append(f'<text x="564" y="181" text-anchor="middle" font-size="13" '
                     f'fill="{INK}">No contribution data</text>')

    if best_date:
        parts.append(f'<rect x="284" y="337" width="10" height="10" rx="2" fill="{LEVEL_COLORS[1]}" stroke="{INK}" stroke-width="1.7"/>')
        parts.append('<text x="300" y="346">Best day</text>')
    if peak:
        parts.append(f'<rect x="367" y="336" width="7" height="13" rx="2" fill="none" stroke="{PINE}"/>')
        parts.append('<text x="380" y="346">Peak week</text>')
    if has_missing:
        parts.append(f'<path d="M457 346l6-7" stroke="{QUIET}"/><text x="469" y="346">Missing</text>')
    parts.append('<text x="687" y="346" text-anchor="end">PERCENTILE SCALE</text>')
    parts.append('<text x="710" y="346" text-anchor="end">0</text>')
    for i, color in enumerate(LEVEL_COLORS):
        border = f' stroke="{RULE}" stroke-width=".8"' if i == 0 else ""
        parts.append(f'<rect x="{718 + 16 * i}" y="336" width="12" height="12" rx="2" fill="{color}"{border}/>')
    parts.append('<text x="844" y="346" text-anchor="end">More</text></g>')
    parts.append(close_svg())
    return "\n".join(parts)

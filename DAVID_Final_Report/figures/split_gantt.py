"""Split the full Gantt chart into one page per year (Appendix E).

Input : gantt_chart_full.tex  (master chart, a copy of Motor-Control/Gantt_Chart.tex)
Output: gantt_2026.tex  (Sep 1 to Dec 31, 2026)
        gantt_2027.tex  (Jan 4 to Apr 30, 2027)

Both pages keep the task table on the left exactly as in the master file.
The timeline on the right (phase band, weeks, days, grid, today marker and
bars) is rebuilt for each page from the start and due dates in the table.
The geometry follows the master file: the timeline starts at x = 26.8 cm and
each weekday is 0.5 cm wide. A bar runs from its start date to its due date,
due day included; a date on a weekend moves to the nearest weekday inside
the task.

Run from this folder:   python3 split_gantt.py
then compile each page: pdflatex gantt_2026.tex ; pdflatex gantt_2027.tex
"""
import datetime as dt
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = HERE / "gantt_chart_full.tex"

T0 = 26.8           # x where the timeline starts (cm)
DAY = 0.5           # width of one weekday (cm)
OLD_W = 79.3        # right edge of the master chart (cm)
TODAY = dt.date(2026, 12, 8)
OLD_TODAY_X = 42.3  # x of the today column in the master chart

PHASES = [  # (label, short label, fill colour, first day, last day)
    ("PHASE ONE: DESIGN (MTE 481)", "PHASE ONE", "phaseonebg",
     dt.date(2026, 9, 1), dt.date(2026, 12, 11)),
    ("PHASE TWO: BUILD (MTE 482)", "PHASE TWO", "phasetwobg",
     dt.date(2026, 12, 14), dt.date(2027, 1, 8)),
    ("PHASE THREE: SCALE, TEST AND TUNE", "PHASE THREE", "phasethreebg",
     dt.date(2027, 1, 11), dt.date(2027, 3, 19)),
]

PAGES = {
    "gantt_2026": (dt.date(2026, 9, 1), dt.date(2026, 12, 31)),
    "gantt_2027": (dt.date(2027, 1, 4), dt.date(2027, 4, 30)),
}

NUM = r"(-?\d+(?:\.\d+)?)"
PT = r"\(" + NUM + r", ?" + NUM + r"\)"
BAR_RE = re.compile(r"\\draw\[(bar\w+)\] " + PT + r" rectangle " + PT + r";")
NODE_RE = re.compile(r"\\node\[[^\]]*\] at " + PT + r" \{(.*)\};$")
X_RE = re.compile(PT)
TODAY_X_RE = re.compile(r"\((42\.300|42\.800)")


def weekdays(first, last):
    days, d = [], first
    while d <= last:
        if d.weekday() < 5:
            days.append(d)
        d += dt.timedelta(days=1)
    return days


def parse_date(s):
    m, d, y = (int(v) for v in s.split("/"))
    return dt.date(2000 + y, m, d)


def xs(line):
    return [float(x) for x, _ in X_RE.findall(line)]


def fmt(v):
    return f"{v:.3f}"


def read_rows(lines):
    """Row centre y -> start date, due date, owner, percentage complete."""
    rows = {}
    for ln in lines:
        m = NODE_RE.match(ln.strip())
        if not m:
            continue
        x, y, txt = float(m.group(1)), round(float(m.group(2)), 3), m.group(3)
        if not -45.28 < y < -2.12:  # header band and legend are not task rows
            continue
        r = rows.setdefault(y, {})
        if x == 14.975:
            r["start"] = parse_date(txt)
        elif x == 16.725:
            r["due"] = parse_date(txt)
        elif x == 12.875:
            r["owner"] = txt
        elif x == 20.675:
            r["pct"] = txt
    return rows


def bar_style(row):
    """Colour rule of the master chart (checked against every master bar)."""
    if row.get("owner") == "All":
        return "barorange"
    if row.get("pct") == r"100\%":
        return "bargreen"
    return "barblue"


def build_page(lines, rows, first, last):
    days = weekdays(first, last)
    index = {d: i for i, d in enumerate(days)}
    width = T0 + DAY * len(days)
    W = fmt(width)

    def x_of(d):
        return T0 + DAY * index[d]

    def clip(start, due):
        s = max(start, days[0])
        e = min(due, days[-1])
        while s <= e and s not in index:
            s += dt.timedelta(days=1)
        while e >= s and e not in index:
            e -= dt.timedelta(days=1)
        return (s, e) if s <= e else None

    def bar(style, y, start, due):
        span = clip(start, due)
        if not span:
            return None
        s, e = span
        return (rf"\draw[{style}] ({fmt(x_of(s) + 0.03)}, {fmt(y - 0.175)}) "
                rf"rectangle ({fmt(x_of(e) + DAY - 0.03)}, {fmt(y + 0.175)});")

    # Weeks: runs of consecutive page days in the same ISO week.
    weeks = []
    for d in days:
        if weeks and d.isocalendar()[:2] == weeks[-1][0].isocalendar()[:2]:
            weeks[-1].append(d)
        else:
            weeks.append([d])

    phase_starts = set()
    phase_tex = []
    for label, short, colour, p0, p1 in PHASES:
        span = clip(p0, p1)
        if not span:
            continue
        s, e = span
        x0, x1 = x_of(s), x_of(e) + DAY
        text = label if x1 - x0 >= 6.0 else short
        phase_tex.append(rf"\fill[{colour}] ({fmt(x0)}, -0.680) rectangle ({fmt(x1)}, 0);")
        phase_tex.append(rf"\node[font=\sffamily\bfseries\small, text=ink] at "
                         rf"({fmt((x0 + x1) / 2)}, -0.340) {{{text}}};")
        for edge in (x0, x1):
            if T0 < edge < width - 1e-6:
                phase_starts.add(round(edge, 3))

    week_lines = [round(x_of(w[0]), 3) for w in weeks[1:]]
    week_tex = [rf"\draw[gridweek, line width=0.5pt] ({fmt(x)}, -45.280) -- ({fmt(x)}, -0.680);"
                for x in week_lines if x not in phase_starts]
    phase_line_tex = [rf"\draw[gridphase, line width=0.8pt] ({fmt(x)}, -45.280) -- ({fmt(x)}, 0);"
                      for x in sorted(phase_starts)]
    day_tex = [rf"\draw[gridlight, line width=0.25pt] ({fmt(T0 + DAY * i)}, -45.280) -- "
               rf"({fmt(T0 + DAY * i)}, -1.240);"
               for i in range(1, len(days)) if round(T0 + DAY * i, 3) not in week_lines]
    week_label_tex = [rf"\node[font=\sffamily\bfseries\scriptsize, text=ink] at "
                      rf"({fmt((x_of(w[0]) + x_of(w[-1]) + DAY) / 2)}, -0.960) "
                      rf"{{{w[0].strftime('%b')} {w[0].day}}};"
                      for w in weeks if len(w) >= 3]
    has_today = TODAY in index
    today_header = []
    if has_today:
        tx = x_of(TODAY)
        today_header.append(rf"\fill[todayfill] ({fmt(tx)}, -2.120) rectangle ({fmt(tx + DAY)}, -1.240);")
    day_label_tex = []
    for i, d in enumerate(days):
        cx = fmt(T0 + DAY * i + DAY / 2)
        day_label_tex.append(rf"\node[font=\sffamily\scriptsize, text=ink] at ({cx}, -1.460) {{{'MTWRF'[d.weekday()]}}};")
        day_label_tex.append(rf"\node[font=\sffamily\tiny, text=muted] at ({cx}, -1.900) {{{d.day}}};")

    out, bars_done = [], set()
    shift = (x_of(TODAY) - OLD_TODAY_X) if has_today else None
    inserted = set()
    for ln in lines:
        s = ln.strip()
        if s.startswith(r"\documentclass") or s.startswith(r"\usepackage[paperwidth"):
            if s.startswith(r"\usepackage[paperwidth"):
                # tight page: the chart spans y = +0.8 (title) to -46.0 (legend), plus 0.3 cm
                out.append(rf"\usepackage[paperwidth={width + 0.8:.2f}cm, paperheight=47.90cm, margin=0.30cm]{{geometry}}")
            else:
                out.append(ln)
            continue
        if s == r"\end{tikzpicture}":
            # bars for rows that have dates but no bar in the master chart
            for y, r in sorted(rows.items(), reverse=True):
                if y not in bars_done and "start" in r and "due" in r:
                    b = bar(bar_style(r), y, r["start"], r["due"])
                    if b:
                        out.append(b)
            out.append(ln)
            continue
        if not s.startswith("\\"):
            out.append(ln)
            continue
        xv = xs(s)
        # today column, today header cell and dashed today lines
        if s.startswith(r"\fill[todayfill") or s.startswith(r"\draw[todayline"):
            # the header cell is rebuilt after the day band; the rest moves to the new today x
            if has_today and not s.startswith(r"\fill[todayfill] (42.300, -2.120)"):
                out.append(TODAY_X_RE.sub(lambda m: "(" + fmt(float(m.group(1)) + shift), ln))
            continue
        # legend entry for "Today": only on the page that shows today
        if xv and 14.0 < xv[0] < 16.0 and ("Today" in s or s.startswith(r"\filldraw[fill=todayfill")):
            if has_today:
                out.append(ln)
            continue
        m = BAR_RE.match(s)
        if m and xv[0] >= T0:
            y = round((float(m.group(3)) + float(m.group(5))) / 2, 3)
            bars_done.add(y)
            r = rows.get(y, {})
            if "start" in r and "due" in r:
                b = bar(m.group(1), y, r["start"], r["due"])
                if b:
                    out.append(b)
            continue
        # timeline elements that are rebuilt for the page
        if s.startswith(r"\fill[phase") or (s.startswith(r"\node") and xv and xv[0] > T0):
            if s.startswith(r"\fill[phase") and "phase" not in inserted:
                out.extend(phase_tex)
                inserted.add("phase")
            continue
        if s.startswith(r"\draw[gridlight, line width=0.25pt]") and xv[0] > T0:
            if "day" not in inserted:
                out.extend(day_tex)
                inserted.add("day")
            continue
        if s.startswith(r"\draw[gridweek, line width=0.5pt]") and xv[0] > T0 and xv[0] == xv[1]:
            if "week" not in inserted:
                out.extend(week_tex)
                inserted.add("week")
            continue
        if s.startswith(r"\draw[gridphase"):
            if "phaseline" not in inserted:
                out.extend(phase_line_tex)
                inserted.add("phaseline")
            continue
        # full-width and timeline-width elements: move the right edge
        new = re.sub(r"\((79\.30{0,2}),", "(" + W + ",", ln)
        out.append(new)
        if s.startswith(r"\fill[weekbg]"):
            out.extend(week_label_tex)
        if s.startswith(r"\fill[daybg]"):
            out.extend(today_header)
            out.extend(day_label_tex)
    return "\n".join(out) + "\n", width


def main():
    lines = MASTER.read_text().splitlines()
    rows = read_rows(lines)
    # check the colour rule against the master bars
    for ln in lines:
        m = BAR_RE.match(ln.strip())
        if m and float(m.group(2)) >= T0:
            y = round((float(m.group(3)) + float(m.group(5))) / 2, 3)
            assert bar_style(rows[y]) == m.group(1), (y, rows[y], m.group(1))
    for name, (first, last) in PAGES.items():
        tex, width = build_page(lines, rows, first, last)
        (HERE / f"{name}.tex").write_text(tex)
        print(f"{name}.tex: {first} to {last}, chart width {width:.1f} cm")


if __name__ == "__main__":
    main()

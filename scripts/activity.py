"""Render assets/activity.svg: the last year of GitHub contributions as a dot-matrix panel.

Data comes from the GitHub GraphQL API (token in GH_TOKEN or GITHUB_TOKEN), or from a JSON
file of {"YYYY-MM-DD": count} with --json for local previews.
Private-repo work only shows up if "Include private contributions on my profile" is on.
"""

import argparse
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

from dotmatrix import DIM, FAINT, MUTED, OFF, ON, RED, columns, esc, frame, write

W, H = 1000, 310
PAD = 48
PITCH = 13.0
LEVEL_R = [2.1, 2.9, 3.6, 4.3, 5.0]
LEVEL_FILL = [OFF, "#6e6e6c", "#a9a9a7", "#d6d6d4", ON]

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        sys.exit(f"GraphQL error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def grid(counts, today):
    """53 week-columns ending with the week that holds `today`, Sunday first."""
    end = today + dt.timedelta(days=(5 - today.weekday()) % 7)  # Saturday of this week
    start = end - dt.timedelta(days=53 * 7 - 1)
    weeks, day = [], start
    while day <= end:
        week = []
        for _ in range(7):
            week.append((day, counts.get(day.isoformat(), 0) if day <= today else None))
            day += dt.timedelta(days=1)
        weeks.append(week)
    return weeks


def levels(values):
    nz = sorted(v for v in values if v)
    if not nz:
        return lambda v: 0
    q = [nz[int(len(nz) * f) - 1 if int(len(nz) * f) else 0] for f in (0.25, 0.5, 0.75)]
    return lambda v: 0 if not v else 1 + sum(v > t for t in q)


def streaks(days):
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    tail = days[:-1] if days and not days[-1][1] else days  # today with nothing yet doesn't break it
    for _, c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest


def number(text, x0, y0, pitch, r):
    out = []
    for cx, col in enumerate(columns(text)):
        for cy, lit in enumerate(col):
            if lit:
                out.append(f'<circle cx="{x0 + cx * pitch + pitch / 2:.1f}" cy="{y0 + cy * pitch + pitch / 2:.1f}" r="{r}"/>')
    return "".join(out), len(columns(text)) * pitch


def build(counts, today):
    weeks = grid(counts, today)
    days = [(d, c) for w in weeks for d, c in w if c is not None]
    days = [(d, c) for d, c in days if d > today - dt.timedelta(days=365)]
    total = sum(c for _, c in days)
    lv = levels([c for _, c in days])
    current, longest = streaks(days)
    busiest = max(days, key=lambda dc: (dc[1], dc[0])) if total else None
    weekday_totals = [0] * 7
    for d, c in days:
        weekday_totals[(d.weekday() + 1) % 7] += c
    names = ["Sundays", "Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays"]
    top_weekday = names[weekday_totals.index(max(weekday_totals))] if total else "—"
    active = sum(1 for _, c in days if c)

    cal_x = W - PAD - 53 * PITCH
    cal_y = 92
    cells, months, last_month = [], [], None
    for k, week in enumerate(weeks):
        x = cal_x + k * PITCH + PITCH / 2
        dots = []
        for cy, (d, c) in enumerate(week):
            y = cal_y + cy * PITCH + PITCH / 2
            if c is None:
                continue
            if busiest and d == busiest[0]:
                dots.append(f'<circle class="hot" cx="{x:.1f}" cy="{y:.1f}" r="{LEVEL_R[4]}" fill="{RED}"><title>{d:%b %d}: {c}</title></circle>')
                continue
            l = lv(c)
            dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{LEVEL_R[l]}" fill="{LEVEL_FILL[l]}"/>')
            if d == today:
                dots.append(f'<circle class="now" cx="{x:.1f}" cy="{y:.1f}" r="6.2" fill="none" stroke="{DIM}" stroke-width="1"/>')
        cells.append(f'<g class="rv" style="animation-delay:{0.2 + k * 0.014:.3f}s">{"".join(dots)}</g>')
        first = week[0][0]
        if first.month != last_month and k < 52:
            if last_month is not None or first.day <= 7:
                months.append(f'<text x="{x - PITCH / 2:.1f}" y="{cal_y + 7 * PITCH + 20}" fill="{MUTED}" font-size="13">{first:%b}</text>')
            last_month = first.month

    num_svg, num_w = number(f"{total}", PAD, cal_y + 2, 8.0, 2.9)

    rule_y = cal_y + 7 * PITCH + 46
    stat_y = rule_y + 36
    colw = (W - 2 * PAD) / 4
    stats = [
        ("LONGEST STREAK", f"{longest} days"),
        ("CURRENT STREAK", f"{current} days"),
        ("BUSIEST DAY", f"{busiest[0]:%b %d} · {busiest[1]}" if busiest else "—"),
        ("MOSTLY ON", top_weekday),
    ]
    stat_svg = "".join(
        f'<g class="up" style="animation-delay:{1.2 + i * 0.12:.2f}s">'
        f'<text x="{PAD + i * colw:.0f}" y="{stat_y}" fill="{DIM}" font-size="13" letter-spacing="2">{esc(label)}</text>'
        f'<text x="{PAD + i * colw:.0f}" y="{stat_y + 25}" fill="{ON}" font-size="17" font-weight="700">{esc(value)}</text></g>'
        for i, (label, value) in enumerate(stats)
    )

    span = 53 * PITCH
    css = f"""
.hot {{ animation: blink 1.1s steps(1) 1.4s infinite; }}
.now {{ animation: pulse 2.4s ease-in-out 1.4s infinite; }}
.play {{ animation: play 9s steps(53) 2.2s infinite; opacity: 0; }}
@keyframes play {{ 0% {{ transform: translateX(0); opacity: 0; }} 4% {{ opacity: .9; }}
  62% {{ transform: translateX({span - PITCH:.0f}px); opacity: .9; }} 66%, 100% {{ transform: translateX({span - PITCH:.0f}px); opacity: 0; }} }}"""
    body = f"""
<g class="fade" style="animation-delay:.1s">
<text x="{PAD}" y="58" fill="{DIM}" font-size="14" letter-spacing="3">ACTIVITY / LAST 12 MONTHS</text>
<text x="{W - PAD}" y="58" fill="{DIM}" font-size="14" letter-spacing="3" text-anchor="end">UPDATED {today:%Y-%m-%d}</text>
</g>
<g class="fade" style="animation-delay:.3s"><g fill="{ON}" filter="url(#glow)">{num_svg}</g>
<text x="{PAD}" y="{cal_y + 7 * 8 + 32}" fill="{DIM}" font-size="15">contributions</text>
<text x="{PAD}" y="{cal_y + 7 * 8 + 52}" fill="{MUTED}" font-size="13">{active} active days</text>
</g>
<g filter="url(#soft)">{"".join(cells)}</g>
<rect class="play" x="{cal_x + 1:.1f}" y="{cal_y - 5}" width="{PITCH - 2}" height="{7 * PITCH + 10}" rx="5.5" fill="none" stroke="{RED}" stroke-width="1.5"/>
<g class="fade" style="animation-delay:1s">{"".join(months)}</g>
<line class="fade" style="animation-delay:1.1s" x1="{PAD}" y1="{rule_y}" x2="{W - PAD}" y2="{rule_y}" stroke="{FAINT}" stroke-width="1" stroke-dasharray="2 6"/>
{stat_svg}"""
    return frame(W, H, body, title="GitHub activity, last 12 months",
                 desc=f"{total} contributions over {active} active days. Longest streak {longest} days, current streak {current} days.",
                 css=css)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--login", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "Isaqdn03"))
    ap.add_argument("--json", help="local {date: count} file instead of the API")
    ap.add_argument("--today", help="YYYY-MM-DD, defaults to today (UTC)")
    ap.add_argument("--out", default="assets/activity.svg")
    a = ap.parse_args()

    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    if a.json:
        counts = json.loads(Path(a.json).read_text())
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("set GH_TOKEN or GITHUB_TOKEN")
        counts = fetch(a.login, token)
    parsed = {}
    for k, v in counts.items():
        parsed[dt.date.fromisoformat(k).isoformat()] = int(v)

    write(a.out, build(parsed, today))


if __name__ == "__main__":
    main()

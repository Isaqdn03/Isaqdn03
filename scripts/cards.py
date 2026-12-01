"""Render the project cards (assets/card-*.svg): dot-matrix title, status LED, a small dot chart
of real numbers, and one headline stat.

Numbers are snapshots. Commit counts come from
  git log --author=Isaque --format=%ad --date=format:%Y-%m | sort | uniq -c
"""

from dotmatrix import DIM, FAINT, MUTED, OFF, ON, RED, dot_text, esc, f, frame, led, width, write

W, H = 490, 350
P = 34

CARDS = [
    dict(
        slug="hub", title="VF HUB", index="01", status="LIVE · PRODUCTION", led=(RED, "pulse"),
        lines=["Construction management platform.",
               "Estimates, contracts, e-sign, payments.",
               "React · Express · Postgres · MCP."],
        viz=("bars", [36, 80, 44, 117, 157, 85, 11, 36, 17, 9, 47, 31, 225, 80]),
        viz_label="COMMITS / MONTH · ~1K TOTAL",
        stat="170+", stat_label="MCP TOOLS",
    ),
    dict(
        slug="cos", title="VF-COS", index="02", status="RUNNING DAILY", led=(ON, "pulse"),
        lines=["AI chief of staff for two construction",
               "companies. Claude Code on live job data:",
               "briefs, risk scans, contracts by asking."],
        viz=("bars", [11, 13, 6, 3, 7, 23, 48, 30, 17, 37]),
        viz_label="COMMITS / MONTH · SINCE FEB",
        stat="2", stat_label="COMPANIES RUN",
    ),
    dict(
        slug="loop", title="MARK LOOP", index="03", status="BUILDING · PHASE 1", led=(RED, "blink"),
        lines=["Agents QA my apps in a disposable VM.",
               "A bug only counts once a plain script",
               "reproduces it. Trust by placement."],
        viz=("phases", [(1, 5), (6, 7), (0, 1), (0, 1), (0, 1), (0, 1)]),
        viz_label="ROLLOUT · P0 → P5",
        stat="NO AI", stat_label="IN THE VERDICT",
    ),
    dict(
        slug="data", title="PORTFOLIO", index="04", status="SHIPPED · 2025", led=(ON, "none"),
        lines=["Twelve analyses, first EDA to ML.",
               "Churn, funnels, A/B tests, cohorts,",
               "RFM segments, a live Tableau board."],
        viz=("units", 12),
        viz_label="12 PROJECTS · EDA → ML",
        stat="93%", stat_label="CHURN MODEL ACC.",
    ),
]

VX, VY, VW, VH = P, 246, 236, 60  # viz box


def bars(values):
    n = len(values)
    px = VW / n
    py = VH / 7
    hi = max(values)
    out = []
    for i, v in enumerate(values):
        lit = 0 if not v else max(1, round(7 * v / hi))
        x = VX + i * px + px / 2
        for row in range(7):  # row 0 = bottom
            y = VY + VH - row * py - py / 2
            if row < lit:
                fill = RED if v == hi else ON
                d = 0.9 + i * 0.05 + row * 0.035
                out.append(f'<circle class="rv" style="animation-delay:{d:.2f}s" cx="{f(x)}" cy="{f(y)}" r="3" fill="{fill}"/>')
            else:
                out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="1.4" fill="{OFF}"/>')
    return "".join(out)


def phases(segs):
    cols_per, gap = 4, 1
    n = len(segs) * cols_per + (len(segs) - 1) * gap
    px = VW / n
    py = VH / 7
    out = []
    for s, (done, total) in enumerate(segs):
        lit = round(cols_per * 7 * done / total)
        active = 0 < done < total

        for c in range(cols_per):
            x = VX + (s * (cols_per + gap) + c) * px + px / 2
            for row in range(7):
                y = VY + VH - row * py - py / 2
                k = c * 7 + row
                if k < lit:
                    d = 0.9 + s * 0.12 + k * 0.012
                    out.append(f'<circle class="rv" style="animation-delay:{d:.2f}s" cx="{f(x)}" cy="{f(y)}" r="2.9" fill="{ON}"/>')
                elif active and k == lit:
                    out.append(f'<circle class="blink" style="animation-delay:1.6s" cx="{f(x)}" cy="{f(y)}" r="2.9" fill="{RED}"/>')
                else:
                    out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="1.4" fill="{OFF}"/>')
    return "".join(out)


def units(n):
    per_row = 6
    px = VW / per_row
    py = VH / 2
    out = []
    for i in range(n):
        x = VX + (i % per_row) * px + px / 2
        y = VY + (i // per_row) * py + py / 2
        fill = RED if i == 10 else ON  # project 11: the churn model
        out.append(f'<circle class="rv" style="animation-delay:{0.9 + i * 0.07:.2f}s" cx="{f(x)}" cy="{f(y)}" r="6" fill="{fill}"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="9.5" fill="none" stroke="{FAINT}" stroke-dasharray="1.5 3"/>')
    return "".join(out)


def card(c):
    color, anim = c["led"]
    status_led = led(P + 5, 44, color=color, anim=anim if anim != "none" else "", delay=.2)

    lit, off, _ = dot_text(c["title"], P, 70, 7, 2.6, off_r=1.15,
                           col_delay=lambda k: 0.25 + k * 0.012, wave=lambda k: 4.2 + k * 0.02)

    desc = "".join(
        f'<text x="{P}" y="{162 + i * 24}" fill="{DIM}" font-size="16">{esc(line)}</text>'
        for i, line in enumerate(c["lines"])
    )

    kind, data = c["viz"]
    viz = {"bars": bars, "phases": phases, "units": units}[kind](data)

    sp = 6.0
    sw = width(c["stat"], sp)
    slit, _, _ = dot_text(c["stat"], W - P - sw, VY + 8, sp, 2.3, col_delay=lambda k: 1.2 + k * 0.015)

    css = f"""
.wv {{ animation: wv 9s linear infinite; }}
@keyframes wv {{ 0%, 100% {{ fill: {ON}; }} 1.2% {{ fill: {RED}; }} 4.5% {{ fill: {ON}; }} }}"""

    body = f"""
{status_led}
<g class="fade" style="animation-delay:.15s">
<text x="{P + 18}" y="50" fill="{DIM}" font-size="15" letter-spacing="2">{esc(c["status"])}</text>
<text x="{W - P}" y="49" fill="{MUTED}" font-size="15" letter-spacing="2" text-anchor="end">{c["index"]}</text>
</g>
<g fill="{OFF}">{off}</g>
<g fill="{ON}" filter="url(#glow)">{lit}</g>
<g class="up" style="animation-delay:.7s">{desc}</g>
<line class="fade" style="animation-delay:.8s" x1="{P}" y1="226" x2="{W - P}" y2="226" stroke="{FAINT}" stroke-dasharray="2 6"/>
<g filter="url(#soft)">{viz}</g>
<g fill="{ON}" filter="url(#soft)">{slit}</g>
<g class="fade" style="animation-delay:1.1s">
<text x="{P}" y="{VY + VH + 26}" fill="{MUTED}" font-size="14" letter-spacing="1">{esc(c["viz_label"])}</text>
<text x="{W - P}" y="{VY + VH + 26}" fill="{MUTED}" font-size="14" letter-spacing="1" text-anchor="end">{esc(c["stat_label"])}</text>
</g>"""
    title = c["title"].title() if c["slug"] != "cos" else "VF-COS"
    return frame(W, H, body, title=title, desc=" ".join(c["lines"]), css=css)


if __name__ == "__main__":
    for c in CARDS:
        write(f"assets/card-{c['slug']}.svg", card(c))

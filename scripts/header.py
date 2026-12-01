"""Render assets/header.svg: the name on a glowing dot-matrix display, boot flicker, a red sweep,
and an LED ticker underneath."""

import random
import sys

from dotmatrix import DIM, OFF, ON, RED, columns, dot_text, f, frame, led, write

W, H = 1000, 456
PAD = 48
PITCH, R, OFF_R = 13.0, 4.6, 2.2
TICKER = "DATA ANALYST  *  FULL-STACK BUILDER  *  AI AGENTS  *  CONSTRUCTION TECH  *  "
TP = 6.0  # ticker pitch


def ticker(x, y, w):
    pad = 12
    h = 7 * TP + 2 * pad
    ix, iy = x + pad, y + pad
    cols = columns(TICKER)
    n = len(cols)
    dots = []
    for copy in range(2):
        for k, col in enumerate(cols):
            cx = ix + (copy * n + k) * TP + TP / 2
            for cy, v in enumerate(col):
                if v:
                    fill = "" if v == 1 else f' fill="{RED}"'
                    dots.append(f'<circle cx="{f(cx)}" cy="{f(iy + cy * TP + TP / 2)}" r="2.1"{fill}/>')
    css = (f".tk {{ animation: tk {n * 0.055:.2f}s steps({n}) infinite; }}"
           f"@keyframes tk {{ to {{ transform: translateX(-{f(n * TP)}px); }} }}")
    svg = f"""<g class="fade" style="animation-delay:1.3s">
<defs><pattern id="tkoff" x="{f(ix)}" y="{f(iy)}" width="{TP}" height="{TP}" patternUnits="userSpaceOnUse"><circle cx="{TP / 2}" cy="{TP / 2}" r="1.1" fill="{OFF}"/></pattern>
<clipPath id="tkclip"><rect x="{f(ix)}" y="{f(iy)}" width="{f(w - 2 * pad)}" height="{f(7 * TP)}"/></clipPath></defs>
<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="9" fill="#0c0c0d" stroke="#232326"/>
<rect x="{f(ix)}" y="{f(iy)}" width="{f(w - 2 * pad)}" height="{f(7 * TP)}" fill="url(#tkoff)"/>
<g clip-path="url(#tkclip)"><g class="tk" fill="{ON}" filter="url(#soft)">{"".join(dots)}</g></g>
</g>"""
    return svg, css, h


def noise(rng, boxes, n):
    """Random lit dots over the name's grid for the boot flicker."""
    out = []
    for _ in range(n):
        x0, y0, cols = rng.choice(boxes)
        x = x0 + rng.randrange(cols) * PITCH + PITCH / 2
        y = y0 + rng.randrange(7) * PITCH + PITCH / 2
        fill = f' fill="{RED}"' if rng.random() < 0.12 else ""
        out.append(f'<circle class="nz" style="animation-delay:{rng.uniform(0, .45):.2f}s" cx="{f(x)}" cy="{f(y)}" r="{R}"{fill}/>')
    return "".join(out)


def build():
    rng = random.Random(7)
    y1 = 96
    y2 = y1 + 7 * PITCH + 26
    reveal = lambda k: 0.55 + k * 0.012
    sweep = lambda k: 3.4 + k * 0.02
    lit1, off1, n1 = dot_text("ISAQUE", PAD, y1, PITCH, R, off_r=OFF_R, col_delay=reveal, wave=sweep)
    lit2, off2, n2 = dot_text("NASCIMENTO", PAD, y2, PITCH, R, off_r=OFF_R, col_delay=reveal, wave=sweep)
    tail_x = PAD + (n2 + 1) * PITCH + PITCH / 2
    tail_y = y2 + 6 * PITCH + PITCH / 2
    flicker = noise(rng, [(PAD, y1, n1), (PAD, y2, n2)], 150)

    tag_y = y1 + 7 * PITCH / 2
    tk_y = y2 + 7 * PITCH + 34
    tk_svg, tk_css, _ = ticker(PAD, tk_y, W - 2 * PAD)

    css = f"""
.wv {{ animation: wv 9s linear infinite; }}
.nz {{ animation: nz .7s steps(1) both; }}
.tail {{ animation: blink 1.1s steps(1) 1.8s infinite; }}
@keyframes wv {{ 0%, 100% {{ fill: {ON}; }} 1.2% {{ fill: {RED}; }} 4.5% {{ fill: {ON}; }} }}
@keyframes nz {{ 0% {{ opacity: 0; }} 12% {{ opacity: 1; }} 30% {{ opacity: 0; }} 46% {{ opacity: .9; }} 62% {{ opacity: 0; }} 78% {{ opacity: .6; }} 100% {{ opacity: 0; }} }}
{tk_css}"""

    body = f"""
<g class="fade" style="animation-delay:.1s">
<text x="{PAD}" y="60" fill="{DIM}" font-size="14" letter-spacing="3">DATA / SYSTEMS / SOFTWARE</text>
<text x="{W - PAD - 18}" y="60" fill="{DIM}" font-size="14" letter-spacing="3" text-anchor="end">FLORIDA, US</text>
</g>
{led(W - PAD - 4, 55, delay=.4)}
<g fill="{OFF}">{off1}{off2}</g>
<g fill="{ON}" filter="url(#glow)">
{flicker}
{lit1}
{lit2}
<circle class="tail" cx="{f(tail_x)}" cy="{f(tail_y)}" r="{R}" fill="{RED}"/>
</g>
<g class="up" style="animation-delay:1.1s">
<text x="{W - PAD}" y="{f(tag_y - 6)}" fill="{ON}" font-size="22" font-weight="700" text-anchor="end">Data analyst.</text>
<text x="{W - PAD}" y="{f(tag_y + 22)}" fill="{DIM}" font-size="16" text-anchor="end">Now I build the whole stack.</text>
</g>
{tk_svg}"""
    return frame(W, H, body, title="Isaque do Nascimento",
                 desc="Data analyst. Now I build the whole stack: full-stack apps, AI agents, construction tech.", css=css)


if __name__ == "__main__":
    write(sys.argv[1] if len(sys.argv) > 1 else "assets/header.svg", build())

"""5x7 dot-matrix glyphs, palette and the shared card frame for the README's SVGs."""

G = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 10001 11001 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    "+": "00000 00100 00100 11111 00100 00100 00000",
    "%": "11000 11001 00010 00100 01000 10011 00011",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    ".": "00 00 00 00 00 11 11",
    "*": "000 000 020 222 020 000 000",  # red separator
    " ": "000 000 000 000 000 000 000",
}
GLYPHS = {k: v.split() for k, v in G.items()}
ROWS = 7

# Palette: near-black, white, one red.
BG = "#0a0a0b"
GRID = "#161618"
OFF = "#1c1c1f"
ON = "#f2f2f0"
DIM = "#8a8a88"
FAINT = "#3a3a3c"
MUTED = "#5e5e60"
RED = "#d71921"
MONO = "'JetBrains Mono','SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def columns(text, gap=1):
    """Columns of 7 values for `text`: 0 off, 1 white, 2 red."""
    cols = []
    for i, ch in enumerate(text.upper()):
        g = GLYPHS[ch]
        for x in range(len(g[0])):
            cols.append([int(g[y][x]) for y in range(ROWS)])
        if i < len(text) - 1:
            cols.extend([[0] * ROWS for _ in range(gap)])
    return cols


def width(text, pitch, gap=1):
    return len(columns(text, gap)) * pitch


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def dot_text(text, x0, y0, pitch, r, *, off_r=None, col_delay=None, wave=None, gap=1):
    """Dot-matrix text. Returns (lit_svg, off_svg, n_columns).

    Lit dots are grouped per column so each column can reveal (`col_delay(k)` -> seconds) and
    carry a travelling colour wave (`wave(k)` -> seconds). Off dots are returned separately so
    the glow filter only touches lit ones.
    """
    lit, off = [], []
    cols = columns(text, gap)
    for k, col in enumerate(cols):
        x = x0 + k * pitch + pitch / 2
        white, red = [], []
        for cy, v in enumerate(col):
            y = y0 + cy * pitch + pitch / 2
            if v == 1:
                white.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>')
            elif v == 2:
                red.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{RED}"/>')
            elif off_r:
                off.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(off_r)}"/>')
        if not (white or red):
            continue
        inner = "".join(white + red)
        if wave:
            inner = f'<g class="wv" style="animation-delay:{wave(k):.3f}s">{inner}</g>'
        if col_delay:
            inner = f'<g class="rv" style="animation-delay:{col_delay(k):.3f}s">{inner}</g>'
        lit.append(inner)
    return "".join(lit), "".join(off), len(cols)


BASE_CSS = f"""
text {{ font-family: {MONO}; }}
.rv {{ animation: rv .45s ease-out both; }}
.up {{ animation: up .6s ease-out both; }}
.fade {{ animation: rv 1s ease-out both; }}
.blink {{ animation: blink 1.1s steps(1) infinite; }}
.pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
@keyframes rv {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes blink {{ 0% {{ opacity: 1; }} 50% {{ opacity: .12; }} }}
@keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .25; }} }}
"""


def frame(W, H, body, *, title, desc, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{esc(title)}</title>
<desc id="d">{esc(desc)}</desc>
<style>{BASE_CSS}{css}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<defs>
<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r="1" fill="{GRID}"/></pattern>
<radialGradient id="vig" cx="50%" cy="0%" r="90%"><stop offset="0" stop-color="#ffffff" stop-opacity=".035"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<filter id="glow" x="-20%" y="-40%" width="140%" height="180%" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceGraphic" stdDeviation="2.6" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB">
<feGaussianBlur in="SourceGraphic" stdDeviation="1.6" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#grid)"/>
<rect width="{W}" height="{H}" fill="url(#vig)"/>
{body}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#232326"/>
</svg>
"""


def led(x, y, *, color=RED, anim="blink", delay=0.0, r=4.5):
    return (f'<circle class="{anim}" style="animation-delay:{delay}s" cx="{f(x)}" cy="{f(y)}" r="{r}" '
            f'fill="{color}" filter="url(#soft)"/>')


def write(path, svg):
    from pathlib import Path
    p = Path(path)
    if not p.is_absolute():
        p = Path(__file__).resolve().parent.parent / p  # relative to the repo root
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(svg)
    print(f"wrote {p} ({len(svg) // 1024} KB)")

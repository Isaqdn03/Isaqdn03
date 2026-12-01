"""Render assets/stack.svg: four columns of tools with monochrome logos (Simple Icons, CC0)."""

import re
from pathlib import Path

from dotmatrix import DIM, FAINT, ON, RED, esc, frame, write

W, H = 1000, 412
PAD = 48
ICONS = Path(__file__).resolve().parent / "icons"

STACK = [
    ("01", "ANALYZE", [("python", "Python"), ("pandas", "pandas"), ("postgresql", "SQL"), ("scipy", "SciPy"),
                       ("scikitlearn", "scikit-learn"), ("plotly", "Plotly"), ("tableau", "Tableau"), ("jupyter", "Jupyter")]),
    ("02", "BUILD", [("typescript", "TypeScript"), ("react", "React"), ("nextdotjs", "Next.js"), ("nodedotjs", "Node.js"),
                     ("express", "Express"), ("prisma", "Prisma"), ("postgresql", "Postgres"), ("tailwindcss", "Tailwind")]),
    ("03", "AUTOMATE", [("claude", "Claude Code"), ("anthropic", "Claude API"), ("modelcontextprotocol", "MCP"),
                        ("langchain", "LangChain"), ("streamlit", "Streamlit"), ("obsidian", "Obsidian")]),
    ("04", "RUN", [("archlinux", "Arch Linux"), ("hyprland", "Hyprland"), ("docker", "Docker"), ("nginx", "Nginx"),
                   ("githubactions", "GitHub Actions"), ("digitalocean", "DigitalOcean")]),
]


def icon(slug):
    return re.search(r'<path d="([^"]+)"', (ICONS / f"{slug}.svg").read_text()).group(1)


def build():
    colw = (W - 2 * PAD) / 4
    parts = []
    n = 0
    for i, (num, verb, items) in enumerate(STACK):
        x = PAD + i * colw
        parts.append(
            f'<g class="up" style="animation-delay:{0.2 + i * 0.1:.2f}s">'
            f'<text x="{x:.0f}" y="104" fill="{RED}" font-size="13" letter-spacing="1">{num}</text>'
            f'<text x="{x + 30:.0f}" y="104" fill="{ON}" font-size="16" font-weight="700" letter-spacing="2.5">{verb}</text>'
            f'<line x1="{x:.0f}" y1="120" x2="{x + colw - 28:.0f}" y2="120" stroke="{FAINT}" stroke-dasharray="2 6"/></g>'
        )
        for j, (slug, name) in enumerate(items):
            y = 156 + j * 32
            d = 0.5 + i * 0.08 + j * 0.06
            parts.append(
                f'<g class="up" style="animation-delay:{d:.2f}s">'
                f'<path d="{icon(slug)}" fill="{ON}" filter="url(#soft)" transform="translate({x:.0f} {y - 15}) scale(.8333)"/>'
                f'<text x="{x + 32:.0f}" y="{y}" fill="{DIM}" font-size="16">{esc(name)}</text></g>'
            )
            n += 1
    body = f"""
<g class="fade" style="animation-delay:.1s">
<text x="{PAD}" y="60" fill="{DIM}" font-size="14" letter-spacing="3">STACK / WHAT I REACH FOR</text>
<text x="{W - PAD}" y="60" fill="{DIM}" font-size="14" letter-spacing="3" text-anchor="end">{n} TOOLS</text>
</g>
{"".join(parts)}"""
    names = "; ".join(f"{v.lower()}: " + ", ".join(nm for _, nm in items) for _, v, items in STACK)
    return frame(W, H, body, title="Stack", desc=names)


if __name__ == "__main__":
    write("assets/stack.svg", build())

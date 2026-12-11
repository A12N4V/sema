"""Regenerate the animated README figures: docs/img/hero.svg and docs/img/flow.svg.

    python docs/img/src/make_readme_svgs.py

Pure SVG + CSS animation (GitHub renders it inside <img>, no scripts),
light and dark via prefers-color-scheme.
"""
import math
import base64
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
STYLE = """
  :root{--bg:#0b0d10;--ink:#e8eaee;--dim:#8b93a1;--line:#2a2f37;--trace:#c9ced6;--accent:#5aa9ff;--cursor:#ff7a45;--panel:#12151a}
  @media (prefers-color-scheme: light){:root{--bg:#ffffff;--ink:#14171c;--dim:#5d6572;--line:#d9dde3;--trace:#3b424d;--accent:#1f6fd1;--cursor:#e2571f;--panel:#f5f7fa}}
  text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
"""


def trace(seed, w, h, n=600, spike=None):
    rnd = random.Random(seed)
    f1, f2 = rnd.uniform(8, 12), rnd.uniform(1, 3)
    ph = rnd.uniform(0, 6.28)
    pts = []
    for i in range(n + 1):
        t = i / n
        y = 0.45 * math.sin(2 * math.pi * f1 * t * 4 + ph) * (0.6 + 0.4 * math.sin(2 * math.pi * f2 * t))
        y += 0.25 * math.sin(2 * math.pi * 50 * t * 2.1 + ph) * 0.3 + rnd.gauss(0, 0.12)
        if spike is not None:
            y += 1.6 * math.exp(-((t - spike) ** 2) / 0.00012)
        pts.append((t * w, -y * h))
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def hero():
    W, H = 1200, 360
    rows, top, gap = 10, 44, 30
    logo = base64.b64encode((Path(__file__).parent / "logo-200.png").read_bytes()).decode()
    names = ["Fp1", "Fp2", "Fz", "C3", "Cz", "C4", "P3", "Pz", "P4", "O1"]
    rowsvg = []
    for r in range(rows):
        d = trace(r * 7 + 3, W - 140, 10, spike=0.62)
        rowsvg.append(
            f'<g transform="translate(110 {top + r * gap})">'
            f'<text x="-14" y="4" text-anchor="end" class="lab">{names[r]}</text>'
            f'<path d="{d}" class="tr"/><path d="{d}" class="tr hi" clip-path="url(#seen)"/></g>'
        )
    span = W - 140
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Sema: EEG traces revealed by a playback cursor sweeping across them">
<style>{STYLE}
  .bg{{fill:var(--bg)}} .lab{{fill:var(--dim);font-size:11px}}
  .tr{{fill:none;stroke:var(--trace);stroke-width:1;opacity:.22}}
  .tr.hi{{opacity:.95}}
  .seen{{transform-box:fill-box;transform-origin:0 0;animation:grow 7s linear infinite}}
  .cur{{stroke:var(--cursor);stroke-width:1.6;animation:sweep 7s linear infinite}}
  .band{{fill:var(--cursor);opacity:.10;animation:sweep 7s linear infinite}}
  .title{{fill:var(--ink);font-size:52px;font-weight:700;letter-spacing:18px}}
  .sub{{fill:var(--dim);font-size:15px}} .acc{{fill:var(--accent)}}
  .plate{{fill:var(--bg);opacity:.88}}
  .logo{{animation:breathe 7s ease-in-out infinite;transform-origin:{W/2}px {H/2-66}px}}
  @keyframes breathe{{0%,100%{{opacity:.92}}50%{{opacity:1;transform:scale(1.03)}}}}
  @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
  @keyframes sweep{{from{{transform:translateX(110px)}}to{{transform:translateX({110 + span}px)}}}}
  @media (prefers-reduced-motion: reduce){{.seen,.cur,.band,.logo{{animation:none}}}}
</style>
<defs><clipPath id="seen" clipPathUnits="userSpaceOnUse"><rect class="seen" x="0" y="-40" width="{span}" height="80"/></clipPath></defs>
<rect class="bg" width="{W}" height="{H}" rx="14"/>
{''.join(rowsvg)}
<rect class="band" x="-14" y="28" width="28" height="{rows * gap}"/>
<line class="cur" x1="0" y1="28" x2="0" y2="{28 + rows * gap}"/>
<rect class="plate" x="{W/2-300}" y="{H/2-118}" width="600" height="218" rx="14"/>
<image class="logo" href="data:image/png;base64,{logo}" x="{W/2-62}" y="{H/2-110}" width="124" height="87"/>
<text class="title" x="{W/2+9}" y="{H/2+28}" text-anchor="middle">SEMA</text>
<text class="sub" x="{W/2}" y="{H/2+62}" text-anchor="middle"><tspan class="acc">σῆμα</tspan> · an EEG workbench over MNE-Python, in the browser</text>
</svg>"""


def flow():
    W, H = 1200, 250
    steps = ["Load", "Filter", "Bad ch.", "ICA", "Epoch", "Evoked"]
    x0, dx, y = 70, 150, 92
    nodes, links = [], []
    for i, s in enumerate(steps):
        x = x0 + i * dx
        nodes.append(
            f'<g class="node" style="animation-delay:{i * 0.6:.1f}s"><rect x="{x-52}" y="{y-20}" width="104" height="40" rx="9"/>'
            f'<text x="{x}" y="{y+5}" text-anchor="middle">{s}</text></g>'
        )
        if i:
            links.append(f'<line class="ln" x1="{x-dx+52}" y1="{y}" x2="{x-52}" y2="{y}"/>')
    # a branch off ICA
    bx = x0 + 3 * dx
    links.append(f'<path class="ln dash" d="M{bx} {y+20} C {bx} {y+60}, {bx+40} {y+78}, {bx+100} {y+78}"/>')
    nodes.append(f'<g class="node br" style="animation-delay:2.4s"><rect x="{bx+100}" y="{y+60}" width="150" height="36" rx="9"/>'
                 f'<text x="{bx+175}" y="{y+83}" text-anchor="middle">branch: no ICA</text></g>')
    ex = x0 + len(steps) * dx + 40
    out = (f'<g class="node out" style="animation-delay:3.8s"><rect x="{ex-40}" y="{y-58}" width="200" height="116" rx="10"/>'
           f'<text x="{ex-24}" y="{y-34}" class="code k">pipeline.py</text>'
           f'<text x="{ex-24}" y="{y-12}" class="code">raw.filter(1, 40)</text>'
           f'<text x="{ex-24}" y="{y+8}" class="code">ica.fit(raw)</text>'
           f'<text x="{ex-24}" y="{y+28}" class="code">mne.Epochs(…)</text>'
           f'<text x="{ex-24}" y="{y+48}" class="code">.average()</text></g>')
    links.append(f'<line class="ln" x1="{x0+(len(steps)-1)*dx+52}" y1="{y}" x2="{ex-40}" y2="{y}"/>')
    track = f"M{x0-52} {y} H{ex-40}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Each operation is recorded in a ledger; branches are allowed; the kept branch exports as pipeline.py">
<style>{STYLE}
  .bg{{fill:var(--bg)}}
  .node rect{{fill:var(--panel);stroke:var(--line);stroke-width:1.2}}
  .node text{{fill:var(--dim);font-size:14px}}
  .node{{animation:lit 6s ease-in-out infinite}}
  .node rect{{animation:litr 6s ease-in-out infinite;animation-delay:inherit}}
  .br text{{font-style:italic}}
  .code{{fill:var(--ink);font-size:12.5px}} .k{{fill:var(--accent);font-weight:700}}
  .ln{{stroke:var(--line);stroke-width:1.5;fill:none}} .dash{{stroke-dasharray:5 4}}
  .pulse{{fill:none;stroke:var(--accent);stroke-width:3;stroke-linecap:round;stroke-dasharray:40 2000;stroke-dashoffset:40;animation:run 6s linear infinite}}
  .cap{{fill:var(--dim);font-size:13px}} .cap b{{fill:var(--ink)}}
  @keyframes run{{0%{{stroke-dashoffset:40}}70%,100%{{stroke-dashoffset:-1060}}}}
  @keyframes litr{{0%,8%{{stroke:var(--line)}}14%,85%{{stroke:var(--accent)}}100%{{stroke:var(--line)}}}}
  @keyframes lit{{0%,100%{{opacity:.75}}14%,85%{{opacity:1}}}}
  @media (prefers-reduced-motion: reduce){{.node,.node rect,.pulse{{animation:none}}}}
</style>
<rect class="bg" width="{W}" height="{H}" rx="14"/>
{''.join(links)}
<path class="pulse" d="{track}"/>
{''.join(nodes)}
{out}
<text class="cap" x="{x0-52}" y="{H-22}">every step → a ledger entry (op, params, MNE version) · branch from any step · export the branch you keep as a runnable script</text>
</svg>"""


(OUT / "hero.svg").write_text(hero())
(OUT / "flow.svg").write_text(flow())
print("wrote", OUT / "hero.svg", OUT / "flow.svg")

"""Regenerate the animated figures: docs/img/hero.svg and docs/img/ledger.svg.

    python docs/img/src/make_readme_svgs.py

Pure SVG + CSS animation (GitHub renders it inside <img>, no scripts),
light and dark via prefers-color-scheme, still under prefers-reduced-motion.
The logo is docs/img/src/logo-200.png, the dithered brain (make_logo.py).
"""
import math
import base64
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
STYLE = """
  :root{--bg:#000000;--ink:#ecebe8;--dim:#8a8a90;--line:#26282c;--trace:#c9c9cf;--accent:#7fb8ff;--cursor:#ff7a2f;--panel:#0a0a0a}
  @media (prefers-color-scheme: light){:root{--bg:#ffffff;--ink:#141414;--dim:#5d5d64;--line:#dcdcdc;--trace:#3b3b42;--accent:#1f6fd1;--cursor:#d9500f;--panel:#f6f6f6}}
  text{font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
"""


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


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
  .tr{{fill:none;stroke:var(--trace);stroke-width:1;opacity:.2}}
  .tr.hi{{opacity:.95}}
  .seen{{transform-box:fill-box;transform-origin:0 0;animation:grow 7s linear infinite}}
  .cur{{stroke:var(--cursor);stroke-width:1.6;animation:sweep 7s linear infinite}}
  .band{{fill:var(--cursor);opacity:.10;animation:sweep 7s linear infinite}}
  .title{{fill:var(--ink);font-size:52px;font-weight:700;letter-spacing:18px}}
  .sub{{fill:var(--dim);font-size:15px}} .acc{{fill:var(--cursor)}}
  .plate{{fill:var(--bg);opacity:.9}}
  .logo{{image-rendering:pixelated;animation:breathe 7s ease-in-out infinite;transform-origin:{W/2}px {H/2-70}px}}
  @keyframes breathe{{0%,100%{{opacity:.9}}50%{{opacity:1;transform:scale(1.03)}}}}
  @keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
  @keyframes sweep{{from{{transform:translateX(110px)}}to{{transform:translateX({110 + span}px)}}}}
  @media (prefers-reduced-motion: reduce){{.seen,.cur,.band,.logo{{animation:none}}}}
</style>
<defs><clipPath id="seen" clipPathUnits="userSpaceOnUse"><rect class="seen" x="0" y="-40" width="{span}" height="80"/></clipPath></defs>
<rect class="bg" width="{W}" height="{H}" rx="14"/>
{''.join(rowsvg)}
<rect class="band" x="-14" y="28" width="28" height="{rows * gap}"/>
<line class="cur" x1="0" y1="28" x2="0" y2="{28 + rows * gap}"/>
<rect class="plate" x="{W/2-300}" y="{H/2-128}" width="600" height="228" rx="14"/>
<image class="logo" href="data:image/png;base64,{logo}" x="{W/2-72}" y="{H/2-120}" width="144" height="101"/>
<text class="title" x="{W/2+9}" y="{H/2+36}" text-anchor="middle">SEMA</text>
<text class="sub" x="{W/2}" y="{H/2+68}" text-anchor="middle"><tspan class="acc">σῆμα</tspan> · an EEG workbench over MNE-Python, in the browser</text>
</svg>"""


STEPS = [
    ("load", "synthetic_raw.fif", "raw = mne.io.read_raw_fif('synthetic_raw.fif', preload=True)"),
    ("montage", "standard_1020", "raw.set_montage('standard_1020')"),
    ("filter", "1–40 Hz · FIR", "raw.filter(l_freq=1.0, h_freq=40.0)"),
    ("notch", "60 Hz", "raw.notch_filter(freqs=[60.0])"),
    ("ica", "20 comp · picard", "ica = ICA(n_components=20, method='picard').fit(raw)"),
    ("exclude", "ICLabel: eye, muscle", "ica.exclude = [0, 3]; ica.apply(raw)"),
    ("epochs", "−0.2 … 0.8 s", "epochs = mne.Epochs(raw, events, tmin=-0.2, tmax=0.8)"),
    ("evoked", "average", "evoked = epochs.average()"),
]


def ledger():
    """The ledger fills row by row while pipeline.py types itself alongside; then a branch forks."""
    W, H, T = 1200, 430, 14.0  # T: loop length, seconds
    t0, dt = 0.6, 1.25
    pct = lambda t: f"{100 * t / T:.2f}"
    end = pct(T - 0.7)
    css, rows, code, clips = [], [], [], []
    lx, ly, rh = 40, 86, 34
    cx = 470
    for i, (op, par, py) in enumerate(STEPS):
        ta = t0 + i * dt
        css.append(f"@keyframes r{i}{{0%,{pct(ta)}%{{opacity:0;transform:translateX(-8px)}}{pct(ta + .25)}%,{end}%{{opacity:1;transform:none}}100%{{opacity:0}}}}")
        css.append(f"@keyframes c{i}{{0%,{pct(ta + .15)}%{{transform:scaleX(0)}}{pct(ta + .95)}%,100%{{transform:scaleX(1)}}}}")
        css.append(f"@keyframes h{i}{{0%,{pct(ta)}%{{opacity:0}}{pct(ta + .1)}%{{opacity:1}}{pct(ta + dt)}%,100%{{opacity:0}}}}")
        y = ly + i * rh
        rows.append(
            f'<g style="animation:r{i} {T}s infinite both">'
            f'<rect class="row" x="{lx}" y="{y}" width="390" height="{rh - 6}" rx="4"/>'
            f'<rect class="hot" x="{lx}" y="{y}" width="390" height="{rh - 6}" rx="4" style="animation:h{i} {T}s infinite both"/>'
            f'<text class="n" x="{lx + 14}" y="{y + 19}">{i + 1:02d}</text>'
            f'<text class="op" x="{lx + 48}" y="{y + 19}">{op}</text>'
            f'<text class="par" x="{lx + 150}" y="{y + 19}">{esc(par)}</text>'
            f'<text class="ok" x="{lx + 372}" y="{y + 19}" text-anchor="end">✓</text></g>'
        )
        clips.append(f'<clipPath id="cl{i}"><rect x="{cx + 40}" y="{y}" width="690" height="{rh}" style="transform-box:fill-box;transform-origin:0 0;animation:c{i} {T}s infinite both"/></clipPath>')
        code.append(
            f'<text class="ln" x="{cx + 16}" y="{y + 19}" style="animation:r{i} {T}s infinite both">{i + 1}</text>'
            f'<text class="py" x="{cx + 44}" y="{y + 19}" clip-path="url(#cl{i})">{esc(py)}</text>'
        )
    n = len(STEPS)
    tb = t0 + n * dt + .2
    css.append(f"@keyframes br{{0%,{pct(tb)}%{{opacity:0;stroke-dashoffset:300}}{pct(tb + 1)}%,{end}%{{opacity:1;stroke-dashoffset:0}}100%{{opacity:0}}}}")
    css.append(f"@keyframes run{{0%,{pct(tb + .6)}%{{opacity:0}}{pct(tb + 1)}%,{end}%{{opacity:1}}100%{{opacity:0}}}}")
    fy, ey = ly + 2 * rh + 14, ly + n * rh + 18
    branch = (f'<path class="fork" style="animation:br {T}s infinite both" stroke-dasharray="300" '
              f'd="M{lx + 2} {fy} C {lx - 28} {fy + 40}, {lx - 28} {ey - 20}, {lx + 8} {ey}"/>'
              f'<text class="alt" x="{lx + 18}" y="{ey + 5}" style="animation:run {T}s infinite both">branch b · filter 0.1–40 Hz · kept beside a</text>')
    run = f'<text class="run" x="{cx + 16}" y="{ly + n * rh + 23}" style="animation:run {T}s infinite both">$ python pipeline.py   # the same evoked response, no Sema needed</text>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Each step in Sema adds a ledger row and the matching MNE line in pipeline.py; a branch keeps an alternative filter beside the original.">
<style>{STYLE}
  .bg{{fill:var(--bg)}} .panel{{fill:var(--panel);stroke:var(--line)}}
  .hd{{fill:var(--dim);font-size:12px;letter-spacing:2px}}
  .row{{fill:var(--panel);stroke:var(--line)}} .hot{{fill:none;stroke:var(--cursor);stroke-width:1.5}}
  .n,.ln{{fill:var(--dim);font-size:12px}} .op{{fill:var(--ink);font-size:14px;font-weight:700}}
  .par{{fill:var(--dim);font-size:13px}} .ok{{fill:var(--cursor);font-size:13px}}
  .py{{fill:var(--trace);font-size:13.5px}} .run{{fill:var(--cursor);font-size:13.5px}}
  .fork{{fill:none;stroke:var(--accent);stroke-width:1.4}} .alt{{fill:var(--accent);font-size:12.5px}}
  {''.join(css)}
  @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<defs>{''.join(clips)}</defs>
<rect class="bg" width="{W}" height="{H}" rx="14"/>
<text class="hd" x="{lx}" y="{ly - 22}">LEDGER · WHAT YOU CLICKED</text>
<text class="hd" x="{cx}" y="{ly - 22}">PIPELINE.PY · WHAT SEMA EXPORTS</text>
<rect class="panel" x="{cx}" y="{ly - 6}" width="{W - cx - 40}" height="{n * rh + 44}" rx="8"/>
{''.join(rows)}
{branch}
{''.join(code)}
{run}
</svg>"""


(OUT / "hero.svg").write_text(hero())
(OUT / "ledger.svg").write_text(ledger())
print("wrote", OUT / "hero.svg", OUT / "ledger.svg")

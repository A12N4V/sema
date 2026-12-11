<div align="center">

<img src="docs/img/hero.svg" alt="SEMA: EEG traces revealed by a sweeping playback cursor" width="100%">

**Clean, explore and analyse EEG with [MNE-Python](https://mne.tools/), from a browser tab.**<br>
Every click is a real MNE call. Every call is recorded. The session exports as the script that reproduces it.

[![Try it in your browser](https://img.shields.io/badge/▶_try_it-in_your_browser-5aa9ff?style=for-the-badge)](https://a12n4v.github.io/sema/)
[![Guide](https://img.shields.io/badge/read-the_guide-2a2f37?style=for-the-badge)](docs/GUIDE.md)
[![Good first issues](https://img.shields.io/badge/good_first-issues-ff7a45?style=for-the-badge)](https://github.com/A12N4V/sema/labels/good%20first%20issue)

[![check](https://github.com/A12N4V/sema/actions/workflows/check.yml/badge.svg)](https://github.com/A12N4V/sema/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10–3.12-3776AB?logo=python&logoColor=white)](backend/pyproject.toml)
[![MNE](https://img.shields.io/badge/MNE--Python-≥1.7-1c5a9c)](https://mne.tools/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React_19-20232a?logo=react&logoColor=61DAFB)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)](https://vite.dev/)
[![Tailwind](https://img.shields.io/badge/Tailwind_4-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Pyodide](https://img.shields.io/badge/Pyodide-WebAssembly-654FF0?logo=webassembly&logoColor=white)](https://pyodide.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](Dockerfile)

</div>

## Abstract

Sema is an open-source EEG workbench. It puts the preprocessing and analysis
steps of MNE-Python (filtering, bad channels, ICA, epochs, evoked responses,
time-frequency, source estimates) behind a fast, keyboard-driven interface with
one shared timeline. Every operation is stored in a branching provenance
ledger, and any branch exports as a plain `pipeline.py` that reruns the
analysis without Sema. It runs locally, in Docker, or entirely inside the
browser via WebAssembly, so data never has to leave the machine.

## The problem

- **GUIs are not reproducible.** Point-and-click tools make cleaning fast, but
  the clicks rarely become a script, so methods sections describe what was
  *meant* to happen.
- **Scripts are reproducible but slow to look at.** MNE is the standard
  Python toolkit, yet inspecting data means re-running cells and opening
  Matplotlib windows. Judgement calls such as bad channels or ICA components
  suffer most.
- **Exploration leaves no trail.** Trying "with ICA" and "without ICA" usually
  means two notebooks and no record of which one produced the figure.
- **Setup is a barrier.** Students and collaborators often stop at
  installing Python, before they ever see the data.

## What Sema offers

| | |
|---|---|
| 🧾 **Reproducible by construction** | Every step is a ledger row (operation, parameters, MNE version). Export any branch as `pipeline.py`, `raw.fif`, `epochs.fif` or `summary.csv`. |
| 🌿 **Branching provenance** | Branch from any step and switch between branches; keep the one you trust. Nothing is overwritten. |
| ⏯️ **One player for every view** | Raw traces, topomaps, epochs, evoked responses and time-frequency maps follow the same cursor. Play, scrub, or step trial by trial. |
| 🧭 **Guided preprocessing** | A prep strip (montage → filter → line noise → bad channels → re-reference → ICA → epochs) shows what is done, what is next, and a before/after spectrum for any step. |
| 🔒 **Private by default** | Runs on your machine, or fully in the browser with MNE compiled to WebAssembly. Nothing is uploaded. |
| 🔌 **Extensible in a few lines** | One decorator turns a function into a first-class operation with a form, a ledger entry and a line in the exported script. |
| 📂 **Reads what MNE reads** | EDF, BDF, GDF, FIF, BrainVision, EEGLAB, CNT, EGI, Persyst, SNIRF, CTF, KIT, EyeLink, Curry, plus the MNE sample datasets in one click. |

## See it

<div align="center">
<img src="docs/img/demo.gif" alt="Playing a synthetic recording: the waveform scrolls while the topomap and spectrum follow the cursor" width="100%">
<sub>Press play: the waveform, the topomap at the cursor and the spectrum stay in sync.</sub>
</div>

<br>

<img src="docs/img/flow.svg" alt="Each step becomes a ledger entry; branch from any step; the kept branch exports as pipeline.py" width="100%">

<table>
<tr>
<td width="33%"><img src="docs/img/ica.png" alt="ICA components"><br><sub><b>ICA</b> · components and their labels</sub></td>
<td width="33%"><img src="docs/img/evoked.png" alt="Evoked response"><br><sub><b>Evoked</b> · butterfly plot and topomaps</sub></td>
<td width="33%"><img src="docs/img/tfr.png" alt="Time-frequency map"><br><sub><b>Time-frequency</b> · power per channel</sub></td>
</tr>
<tr>
<td><img src="docs/img/channels.png" alt="Channel view"><br><sub><b>Channels</b> · layout and bad channels</sub></td>
<td><img src="docs/img/source.png" alt="Source estimate"><br><sub><b>Source</b> · minimum-norm estimates</sub></td>
<td><img src="docs/img/pipeline.png" alt="Pipeline ledger"><br><sub><b>Pipeline</b> · the ledger and its branches</sub></td>
</tr>
</table>

## Quick start

**No install:** open the [browser demo](https://a12n4v.github.io/sema/) and load the synthetic sample.

**Locally** (needs Node 20+; Python is fetched for you by [`uv`](https://docs.astral.sh/uv/)):

```bash
git clone https://github.com/A12N4V/sema.git && cd sema
./scripts/setup.sh   # uv + Python 3.11 venv + frontend deps, safe to re-run
./dev.sh             # http://localhost:5173  (API docs: :8123/docs)
```

**Docker:** `docker build -t sema . && docker run -p 7860:7860 sema`, then open http://localhost:7860.

| | Local / Docker | Browser demo |
|---|---|---|
| EEG operations, viewer, exports | ✓ | ✓ (first load ~40 MB, then cached) |
| 3D source views, ICLabel | ✓ | ✗ (no PyVista / ONNX in WebAssembly) |
| MNE dataset downloads | ✓ | ✗ (bring your own file) |

## For researchers

- **Publish the analysis, not the clicks.** Attach the exported `pipeline.py`
  to a paper or preregistration; reviewers can rerun it with plain MNE.
- **Methods are documented.** The [MNE capability map](docs/MNE_CAPABILITY_MAP.md)
  lists what is wrapped and how; [EEGLAB parity](docs/EEGLAB_PARITY.md) maps
  familiar EEGLAB steps to their Sema equivalents.
- **Found something statistically wrong?** That is the most valuable issue
  you can open: [method review](https://github.com/A12N4V/sema/issues/new?template=method.yml).
- **Citing Sema:** use [CITATION.cff](CITATION.cff) or GitHub's
  "Cite this repository" button, and cite MNE-Python too.

## For developers

Add an operation without touching the core:

```python
import sema, mne

@sema.operation(label="Detrend", stage="Filter & repair")
def detrend(raw, order: int = 1):
    raw.apply_function(lambda x: mne.filter.detrend(x, order), verbose="ERROR")
```

That decorator gives a palette entry, a form generated from the type hints,
a ledger row, and a line in the exported `pipeline.py`.

```
backend/    FastAPI + MNE: operation registry, sessions, ledger, renderers
            app/browser.py runs the same API inside Pyodide for the static build
frontend/   React + Vite + Tailwind: shell, panels, canvas plots
scripts/    setup, check, static build, screenshots
docs/       guide, architecture, design rationale, MNE capability map
```

Start here: [ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
[DESIGN_RATIONALE.md](docs/DESIGN_RATIONALE.md) ·
[CONTRIBUTING.md](CONTRIBUTING.md). `./scripts/check.sh fast` runs the same
checks as CI.

**Most wanted:** new operations (connectivity, BIDS import, iEEG), file
formats, a waveform before/after view, and accessibility fixes. Browse
[`good first issue`](https://github.com/A12N4V/sema/labels/good%20first%20issue)
or [open an issue](https://github.com/A12N4V/sema/issues/new/choose).

<details>
<summary>Also in this repository: two RNA-seq workbenches</summary>

The same launcher opens **Plethos** (bulk RNA-seq: DESeq2 or PyDESeq2, GSEA)
and **Karyon** (snRNA-seq: scanpy, pseudobulk DE). Both treat the animal, not
the nucleus, as the unit of replication. Method notes:
[bulk](docs/FORMAT_BULK_RNASEQ.md) · [single-nucleus](docs/FORMAT_SNRNASEQ.md).
</details>

## Credits

Everything numerical is [MNE-Python](https://mne.tools/) (BSD-3); ICA labels
come from [`mne-icalabel`](https://mne.tools/mne-icalabel/); the in-browser
build runs on [Pyodide](https://pyodide.org/). Sema is [MIT](LICENSE).
The animated figures are regenerated by `docs/img/src/make_readme_svgs.py`.

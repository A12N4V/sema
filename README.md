<div align="center">

<img src="docs/img/hero.svg" alt="SEMA: EEG traces revealed by a sweeping playback cursor, under the dithered Sema brain" width="100%">

**[Documentation](https://a12n4v.github.io/sema/)** · **[Live app](https://a12n4v.github.io/sema/app/)**

MNE-Python · FastAPI<br>
React 19 · TypeScript · Vite · Tailwind 4<br>
Pyodide (WebAssembly) · Docker

</div>

## Abstract

Sema is an open-source EEG workbench. It puts the preprocessing and analysis
steps of MNE-Python (filtering, bad channels, ICA, epochs, evoked responses,
time-frequency, source estimates) behind a fast, keyboard-driven interface with
one shared timeline. Every operation is stored in a branching provenance
ledger, and any branch exports as a plain `pipeline.py` that reruns the
analysis without Sema. It runs locally, in Docker, or entirely inside the
browser via WebAssembly, so data never has to leave the machine.

## Installation

**No install:** open the [live app](https://a12n4v.github.io/sema/app/) and load the synthetic sample.

**Locally** (Node 20+; Python is fetched for you by [`uv`](https://docs.astral.sh/uv/)):

```bash
git clone https://github.com/A12N4V/sema.git && cd sema
./scripts/setup.sh   # uv + Python 3.11 venv + frontend deps, safe to re-run
./dev.sh             # http://localhost:5173
```

**Docker:**

```bash
docker build -t sema . && docker run -p 7860:7860 sema   # http://localhost:7860
```

Everything else (guide, tab-by-tab walkthroughs, methods, architecture, how to cite) is in the [documentation](https://a12n4v.github.io/sema/).

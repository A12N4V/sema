---
hide: [navigation, toc]
---

# Sema { .home-title }

<div align="center" markdown>

![Sema](img/hero.svg){ width="100%" }

**Clean, explore and analyse EEG with [MNE-Python](https://mne.tools/), from a browser tab.**<br>
Every click is a real MNE call. Every call is recorded. The session exports as the script that reproduces it.

[Open the app :material-play:](https://a12n4v.github.io/sema/app/){ .md-button .md-button--primary }
[Read the guide](GUIDE.md){ .md-button }
[Source on GitHub](https://github.com/A12N4V/sema){ .md-button }

</div>

## What it is

Sema puts MNE-Python's preprocessing and analysis steps (filtering, bad
channels, ICA, epochs, evoked responses, time-frequency, source estimates)
behind a fast, keyboard-driven interface with one shared timeline. Every
operation is stored in a branching provenance ledger, and any branch exports
as a plain `pipeline.py` that reruns the analysis without Sema. The
[app](https://a12n4v.github.io/sema/app/) runs MNE inside your browser via
WebAssembly: nothing is uploaded.

![Playing a recording: the waveform scrolls while the topomap and spectrum follow the cursor](img/demo.gif)

| | |
|---|---|
| **Reproducible by construction** | Every step is a ledger row (operation, parameters, MNE version). Export any branch as `pipeline.py`, `raw.fif`, `epochs.fif` or `summary.csv`. |
| **Branching provenance** | Branch from any step and switch between branches. Nothing is overwritten. |
| **One player for every view** | Traces, topomaps, epochs, evoked responses and time-frequency maps follow the same cursor. |
| **Guided preprocessing** | A prep strip shows what is done, what is next, and a before/after spectrum for any step. |
| **Private by default** | Local, Docker, or fully in the browser. |
| **Extensible** | One decorator turns a function into a first-class operation. |

![Each step becomes a ledger entry; branch from any step; the kept branch exports as pipeline.py](img/flow.svg)

## Where to go next

<div class="grid cards" markdown>

- **[Guide](GUIDE.md)**: a walkthrough, how the pieces fit, and the comparison with EEGLAB.
- **[Keyboard & commands](COMMANDS.md)**: every shortcut and palette command.
- **[MNE capability map](MNE_CAPABILITY_MAP.md)**: what is wrapped, and how.
- **[Architecture](ARCHITECTURE.md)**: for contributors adding operations or views.

</div>

## Run it locally

```bash
git clone https://github.com/A12N4V/sema.git && cd sema
./scripts/setup.sh   # uv + Python 3.11 venv + frontend deps
./dev.sh             # http://localhost:5173
```

Found a bug, or something statistically wrong? [Open an issue](https://github.com/A12N4V/sema/issues/new/choose).
If you use Sema in a paper, cite it with the repository's
[CITATION.cff](https://github.com/A12N4V/sema/blob/main/CITATION.cff) and cite MNE-Python too.

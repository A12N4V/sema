# Sema critic report — 2026-12-02

Scope: the `hub` branch after this pass. It covers design choices, front-end quality, the new static (GitHub Pages) build, the repo structure and how easy it is to contribute.
Method:
- read the code;
- run the app (local and static builds) in a browser;
- measure contrast on rendered pixels (an alpha-composited canvas audit, light and dark, 1280 px and 375 px);
- run `tsc`, vitest, oxlint and pytest.

Verdict key: **fixed** = changed in this pass and verified · **open** = still a problem, with a recommendation · **ok** = checked and fine.

---

## 1. Summary

| Area | State after this pass |
|---|---|
| Static build | Works. MNE runs in the browser via Pyodide. Session, waveform, topomap, PSD, filter op and exports all verified, and sessions survive a reload (IndexedDB). |
| Contrast (WCAG AA) | 0 failures on the launcher and session pages, light and dark, desktop and phone. |
| Tabs | One `.tab` style across every tab strip. |
| Lint | 0 errors. One real rules-of-hooks bug fixed. 34 stylistic warnings remain. |
| Tests | vitest 278/278 · `tsc` clean · pytest 256 pass, 6 fail (local-data dependent, pre-existing). |
| README | 504 lines cut to 80 (features, quick start, contribute). The long material moved to `docs/GUIDE.md`. |
| Contribution on-ramp | Five issue forms plus a chooser config (bug form now asks about the browser demo), CONTRIBUTING, `check.sh fast`. |

Biggest remaining risks, in order:
1. The browser demo's first load is about 40 MB of Python wheels.
2. Type sizes of 10–11 px are used across the workbench.
3. The static build runs one Python request at a time, so heavy operations block plotting.

---

## 2. Static build (GitHub Pages)

**How it works.**
- `VITE_STATIC=1` builds the same React app. A service worker (`frontend/public/sw.js`) answers `<base>api/*` by relaying each request to the page, which forwards it to a Pyodide Web Worker (`src/static/py.worker.ts`). The worker runs the real FastAPI app through `app/browser.py` (ASGI).
- `<base>omics/api/*` GETs are served from a recorded snapshot (`scripts/snapshot_omics.py`). Omics POSTs get a 501 that says to install locally.
- Going through a service worker rather than patching `fetch` means `<img src>` and download links work unchanged. This was the right call: no component needed to know it was static.

| Finding | Verdict |
|---|---|
| Threads don't exist in Pyodide. `threading.Thread.start`, `ThreadPoolExecutor`, starlette's `run_in_threadpool` and `anyio.to_thread.run_sync` are patched to run inline. Without the anyio patch, `FileResponse` exports hung forever. | **fixed** |
| Boot blocked the whole UI for about 10 s on every page load. The app now renders as soon as the service worker controls the page, and a progress pill shows Python loading. | **fixed** |
| Sessions were lost on reload. `/home/pyodide/.sema` is now mounted on IDBFS: it is loaded at boot and saved (throttled, 2 s) after every non-GET request. Verified: create session → reload → `/api/sessions/<id>` returns 200. | **fixed** |
| The launcher offered MNE dataset downloads that can't work from a browser (no CORS on the mirrors). They are hidden in static mode. | **fixed** |
| The snapshot leaked absolute local paths (run logs, notebooks inside export zips). The recorder now scrubs the repo root and `$HOME` in text and in zip members. 0 leaks verified across 297 responses. | **fixed** |
| **First load is heavy**: about 40 MB of Pyodide plus wheels (numpy, scipy, sklearn, matplotlib, pandas, mne), and about 40 MB if the omics snapshot is opened. A warm-cache boot takes about 9 s. | **open**: precache the wheels in the service worker, drop matplotlib/pandas from the boot set if no op needs them up front, and lazy-load sklearn on first ICA. |
| **Single-threaded queue**: requests are serialized, so a long ICA fit stalls topomap/PSD renders behind it. | **open**: a second worker for read-only renders, or yield between chunks. Acceptable for a demo. |
| 3D source views and ICLabel aren't available (no PyVista/ONNX in WASM). | **ok**, documented in the README table. Consider disabling those controls with a tooltip instead of letting them error. |
| The omics Run button is enabled in the demo. It returns a clear 501 message rather than failing silently. | **open (minor)**: disable it with a "local install" tooltip when `STATIC`. |
| "Recent sessions" on the launcher is fetched before Python finishes booting, so in the demo it stays empty even though persisted sessions open by URL. | **open (minor)**: refetch `recent` when the boot pill reports ready. |
| The progress pill is fixed at `bottom-10` and can sit over the footer at phone width. | **open (minor)**. |
| Pages needs the snapshot, but `frontend/public/snapshot/` (40 MB) is gitignored. CI pulls `omics-snapshot.zip` from a `snapshot` release and the build still works without it (omics then shows "not in snapshot"). | **ok**, see §8 for publishing. |

---

## 3. Visual design and accessibility

| Finding | Verdict |
|---|---|
| **Contrast.** `fg-faint` failed AA on both themes and the `text-fg-faint/NN` opacity variants made it worse. Light-theme accent `#2072d8` failed on `accent/15` tints: active Segmented at 3.87:1, the "Set" button at 4.13:1. New values: `fg-faint` `#7c828e` (dark) / `#686e7a` (light), accent `#1a5fbd` (light). The opacity variants were removed. The re-audit found **0 failures** (launcher and session pages, both themes, 1280 and 375 px). | **fixed** |
| **Tabs were five different styles**: the Ribbon, ContainerStrip, omics Ribbon, PipelinePage and NounStrip each had their own padding, underline and active colour. They now share one `.tab` class (same height, underline accent, hover, focus ring). | **fixed** |
| `Segmented` toggles didn't expose state to assistive tech. Added `aria-pressed`. | **fixed** |
| **Type scale is very small**: most workbench text is 10–12 px, and 9 text nodes on the launcher alone are under 11 px. The look is deliberately dense, but 10 px mono is hard to read on a non-retina screen. | **open**: make 12 px the floor for anything a user must read, and keep 10–11 px for axis ticks and chips only. |
| Dark theme is true black (`#000`). It looks sharp but causes halation with thin light text. | **ok / taste**: consider `#0b0c0e`. |
| Phone width: there's no horizontal scroll on the launcher, and the workbench collapses to a bottom bar. | **ok** |
| Signal colours stay distinguishable in both themes, and the waveform canvas follows the theme tokens. | **ok** |

---

## 4. Front-end code quality

| Finding | Verdict |
|---|---|
| `ContainerStrip.tsx` called `useMediaQuery` after an early `return null`, so the hook order changed when a session appeared. That is a real rules-of-hooks bug that can crash on session switch. | **fixed** |
| `Annotations.tsx` rebuilt `items` on every render, re-firing the effects that depend on it. Now wrapped in `useMemo`. `StaticFigure.tsx` declared `zoom` after the effects that read it. | **fixed** |
| 34 oxlint warnings remain: 19 `set-state-in-effect`, 9 `only-export-components`, plus a few exhaustive-deps/refs/no-control-regex. None is a correctness bug on inspection. | **open (low)**: handle them gradually. They are good first issues. |
| The tests cover the store, ops, the ledger and parsing (278). Nothing covers the static boot path. | **open**: add a Playwright smoke test against `vite preview` with `VITE_STATIC=1`: boot, open sample, filter, export. |

---

## 5. Backend

| Finding | Verdict |
|---|---|
| `app.main` imported the omics routers unconditionally, and they pull in scanpy/pydeseq2, which can't load in Pyodide. The import is now guarded, so the EEG API runs without omics. | **fixed** |
| `tests/omics/test_live.py` has 6 failures (409s). They need local demo-run checkpoints and fail identically with this pass stashed. | **open**: mark them `@pytest.mark.live`, skip by default, and say so in CONTRIBUTING. A newcomer's first `check.sh` shouldn't be red. |
| Persistence uses `threading.Thread(...).start()` for async saves. That works inline in Pyodide but adds latency to the request that triggers it. | **ok** for now. |

---

## 6. Repository structure and README

| Finding | Verdict |
|---|---|
| The README was 504 lines mixing pitch, install, architecture, method notes and roadmap. It is now 80 lines: hero and demo link, a feature list, a 3-line quick start, a local-vs-browser table, a repo map, contribute steps and credits. Everything else moved to `docs/GUIDE.md` with links fixed. | **fixed** |
| Top-level `PROGRESS.md` was stale internal notes. | **fixed** (removed) |
| The README overclaimed in places ("branch and merge"; shortcuts with no link). It is now "branch from any step and export the branch you keep", and the shortcuts link to `docs/COMMANDS.md`. | **fixed** |
| `bench/` and `agents/` are maintainer tooling at the top level and add noise for newcomers. | **open (low)**: they're labelled in the repo map. Consider moving them under `tools/`. |
| Untracked `PITCH_RODRIGO.md` and `.agents/` in the other checkout. | **open**: don't commit them. |

---

## 7. Contribution on-ramp

| Finding | Verdict |
|---|---|
| Issue forms: bug, feature, new file format, method review, docs, plus a `config.yml` chooser. The bug template now has a "Browser demo (github.io)" option, so demo bugs are triaged separately. | **ok** / **fixed** |
| CONTRIBUTING exists and is short. Its "extending" link pointed at a README section that no longer exists; it now points to `docs/GUIDE.md#extending-it`. | **fixed** |
| The README's "good first issue" link only works if issues carry that label. | **open**: label 5–10 issues (the lint warnings in §4 and the minor items in §2 are ready-made). |
| Adding an operation is one decorated function: `@sema.operation` generates the form and the exported script line. That is the project's best contributor story, and the README now leads with it. | **ok** |

---

## 8. Publishing checklist (needs the owner's go-ahead)

Nothing here has been published.

1. Record and upload the omics snapshot (optional; without it the omics workbenches show "not in snapshot"):
   ```bash
   python scripts/snapshot_omics.py && (cd frontend/public && zip -qr ../../omics-snapshot.zip snapshot)
   gh release create snapshot omics-snapshot.zip --title "Static demo snapshot" --notes "Read-only omics runs for the GitHub Pages demo"
   ```
2. In the repository, set Settings → Pages → Source to **GitHub Actions**.
3. Merge `hub` to `main`. `.github/workflows/pages.yml` builds with `SEMA_BASE=/sema/` and deploys to `https://a12n4v.github.io/sema/`.
4. Build locally with `SEMA_BASE=/sema/ scripts/build_static.sh` and preview with `npx vite preview --base /sema/` from `frontend/`.

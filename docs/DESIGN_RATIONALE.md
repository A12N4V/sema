# Why Sema looks the way it does

This doc covers why Sema is laid out the way it is, which figures it draws and which it should, and what stands between it and being the tool EEG labs reach for first.
It is written against the `hub` branch, 2026-12-03.

---

## 1. The tab arrangement

Sema has two tab strips, and they answer different questions.

| Strip | Where | Tabs | Answers |
|---|---|---|---|
| **Ribbon** | top | Home · Clean · Decompose · Epoch · Localize · Export | *What can I do next?* (verbs, the operations) |
| **Prep strip** | under the ribbon | Montage → Filter → Line noise → Bad channels → Re-reference → ICA → Epochs | *Where am I in the cleaning?* (see §5) |
| **Container strip** | bottom | Raw · Channels · ICA · Epochs · Evoked · TFR · Source · (Connectivity, locked) · Pipeline | *What do I have?* (nouns, the data objects) |

**Why verbs on top and nouns on the bottom.**
- MNE itself is organised this way. Its objects are `Raw`, `ICA`, `Epochs`, `Evoked`, `AverageTFR` and `SourceEstimate`, and the bottom strip is exactly that list, in the order each is derived from the one before it.
- The ribbon lists the operations, grouped by the stage of the standard pipeline at which you'd reach for them: clean the signal, decompose it, epoch, go to source, export.
- Someone who knows MNE reads the strips as their own script. Someone who doesn't learns the pipeline from them.

**Why left to right is the pipeline order.**
- Each container is made from the one to its left (Raw → ICA → Epochs → Evoked → TFR/Source).
- A tab that can't exist yet shows a lock and a hint naming the prerequisite ("cut trials around events"), so the order teaches you what to do next. That beats hiding the tab.

**Why the nouns sit at the bottom.**
- They behave like the sheets in a spreadsheet: they switch what the main canvas shows, not what the tools do.
- The bottom is also where a phone's thumb is, and on a phone the strip becomes the app's bottom bar.

**Why the active tab now lights its label and icon instead of drawing a border.**
- A 1 px top border was the only cue, and at 10–12 px type it was easy to miss.
- Colour plus weight (accent, 600) is visible at a glance, and the weight change means it doesn't rely on colour alone (WCAG 1.4.1).
- In the dark theme the icon gets a soft glow. The light theme has no glow, because glows read as blur on a pale background.

**What is weak about the arrangement (honest list).**
1. ~~**"Epochs" and "Source" appear in both strips.**~~ **Fixed:** the ribbon groups are now verbs, "Epoch" and "Localize", so they no longer read as the containers.
2. ~~**"View" in the ribbon is not a pipeline stage.**~~ **Fixed:** the View tab is gone. The window length (2–60 s) and Maximize moved into the transport, next to the time they control, and Theme was already in the title bar.
3. **The "Pipeline" tab mixes a history view with data containers.** The ledger and branches are a different kind of thing. They would fit better as a side panel that can stay open while you work, like Git in an editor.
4. **The strips cost vertical space**: about 70 px for the ribbon and container strip, plus 28 px for the new Prep strip. That is worth it on a desktop. The Prep strip folds to one "Prep 3/7" chip (remembered), and the ribbon should collapse to icons below about 900 px tall.

---

## 2. Why the interface is designed this way

| Choice | Reason | Cost |
|---|---|---|
| **Every control is a real MNE call**, recorded in a ledger that exports as `pipeline.py` | Reproducibility is the main thing GUIs lack and scripts have. Sema gives a GUI that keeps the script. | Every new operation needs a registry entry (one decorator, so the cost is low). |
| **Branching ledger, not undo** | Analysts compare choices (notch or not, 1 Hz or 0.1 Hz high-pass). Undo throws the alternative away; a branch keeps it. | A concept new users must learn. |
| **Canvas waveform; server-rendered PNG topomaps** | Scrolling 64+ channels needs canvas speed. Topomaps have to match `mne.viz` exactly, so MNE draws them. | Two drawing systems to keep visually consistent. |
| **Background "filmstrip" precompute** | Topomaps follow the cursor without waiting on the server. | CPU and disk while idle. |
| **Dense, dark, small type** | Matches the tools the audience already uses (Analyzer, EEGLAB, IDEs), and fits many channels on screen. | Hard to read at 10–11 px. See the critic report: 12 px should be the floor. |
| **Tiled, resizable panes** | People compare views side by side: signal with a topomap, PSD before and after. | Layout state to persist and test. |
| **Locked tabs with reasons** | The pipeline has real prerequisites (a montage before ICA, events before epochs). Showing them beats a disabled button with no explanation. | none |
| **Runs locally or entirely in the browser** | Clinical and lab data often can't be uploaded. Nothing leaves the machine in either mode. | Browser first load is about 40 MB. |

---

## 3. Figures: what Sema shows, and what it should

**Shown now (every figure, where it lives, and what it answers):**

| Container | Figure | Answers | Linked to the player |
|---|---|---|---|
| Raw | Multichannel waveform (canvas, paged channels, gain) | What does the signal look like right now? | yes, cursor and window |
| Raw | Whole-recording overview strip (under the transport, on every container) | Where in the recording am I; where are the bad spans? | yes, drag to seek |
| Raw | Topomap at the cursor | What is the scalp field at time *t*? | yes, follows *t* (precomputed filmstrip) |
| Raw | Band topomaps (δ θ α β γ) | Where is the power in each band? | per window |
| Raw | Sensor layout | Are the electrodes where I think? | no |
| Raw | 3D field | The field at *t* on a head | yes |
| Raw | Spectrum (PSD, log-frequency, band shading) | Is there line noise, drift, an alpha peak? | no |
| Raw | **Before/after** (new): mean spectrum before vs after any one ledger step, plus band-change chips | What did that step do? | opened from the Prep strip |
| Raw | Band power | How is power split across bands? | per window |
| Channels | Channel table with bad flags; annotations list | Which channels and spans are excluded? | annotations seek the cursor |
| ICA | Component topomaps, activation traces | Which components are eyes, heart, muscle? | traces follow *t* |
| ICA | Component properties (topomap, spectrum, epochs image, variance), explained variance | Is this component safe to remove? | no |
| Epochs | Epochs image (ERP image), epoch grid | Are trials consistent; which are bad? | yes, trial and latency (§5) |
| Evoked | Butterfly plot with GFP, topography over time, 3D field | What is the average response and when does it peak? | yes, latency |
| TFR | Time-frequency power | Which rhythms change after the event? | yes, latency |
| Source | Inflated-brain estimate (MNE / dSPM / sLORETA; lateral, medial, dorsal; L, R, both) | Where in the brain? | yes, follows *t* |
| Pipeline | Ledger with branches; exported `pipeline.py` | What was done, in what order, and can I rerun it? | no |

**Missing, ranked by how much an analyst needs them:**

1. ~~**Before/after comparison per operation.**~~ **Built (spectrum).** Still missing: a short before/after *waveform* overlay, which shows what a spectrum can't (an ICA blink removal, a re-reference shift).
2. **Data-quality summary.** One panel that answers "is this recording usable?": percentage of bad channels, a channel-variance and flatness heatmap, line-noise peak height, a drop-log bar chart for epochs (`drop_log` is already computed in the API but not drawn), and epochs kept per condition.
3. **Event timeline.** Events as a raster over the recording, with counts per condition. Wrong event codes are the most common silent failure in EEG analysis.
4. **Evoked joint plot and condition contrasts.** `plot_joint`-style butterfly plus topomaps at the peaks, and A − B difference waves with a confidence band.
5. **Statistics.** Permutation cluster tests with the clusters drawn on the time × channel image. Without them a result can't go into a paper.
6. **Ledger as a flow diagram.** The branches drawn as a small node graph, with the parameters that differ between branches highlighted.
7. **Connectivity** (needs `mne-connectivity`): a coherence/PLI matrix and a circle plot. The tab exists but is locked.
8. **Coregistration and forward-model check** for source work: head–MRI alignment, so source maps can be trusted.
9. **Report.** One `mne.Report` HTML export with every figure above, to send to a supervisor or attach to a preregistration.

**Deliberately not shown:** 3D animated glass brains and other figures that look good but say little.

---

## 4. What stops Sema from becoming the industry standard

Today labs use, in rough order: EEGLAB (MATLAB), BrainVision Analyzer (commercial), FieldTrip, MNE-Python scripts, and Brainstorm. Sema's angle, "a GUI that writes the MNE script", is real and none of those offer it cleanly. What blocks adoption, most serious first:

1. **Single subject only.** Research is done on groups. There is no "apply this ledger to 40 recordings", and no group average or group statistics. This is the biggest gap. *Fix:* a batch runner that replays a ledger over a folder or BIDS dataset, then a group view (grand average, cluster test).
2. **No BIDS.** Labs and journals are converging on BIDS, and MNE-BIDS is the standard bridge. There is no BIDS import or derivatives export yet (the UI itself says "not built yet"). *Fix:* read `mne_bids.BIDSPath`, and write processed data and the ledger as BIDS derivatives.
3. **No statistics, so no papers.** Without cluster permutation tests, results still leave Sema to be finished in scripts. Then Sema is a preprocessing toy rather than the whole workflow.
4. **Trust and validation.** A reviewer will ask: "is the GUI result identical to the script?" *Fix:* a published equivalence test suite (the exported `pipeline.py` reproduces the session bit for bit, run in CI), a JOSS paper and a DOI, so it can be cited.
5. **Bus factor.** One maintainer, no release cadence, no versioned docs. Labs won't build a thesis on a tool that might disappear. *Fix:* tagged releases, a changelog, 2–3 outside maintainers (MNE community), and governance under or alongside the MNE organisation.
6. **Installation in real labs.** Many labs have locked-down Windows machines and no Node. *Fix:* a one-file installer (or `pip install sema` serving the built frontend), plus the browser demo for trying it out.
7. **Scale.** 256-channel high-density EEG, hour-long recordings and MEG (300+ sensors) need streaming and decimation, not loading everything into memory. This hasn't been benchmarked publicly.
8. **Focus.** RNA-seq in the same app blurs what Sema is (see the earlier discussion: move Plethos/Karyon to their own repo).
9. **Readability.** The 10–11 px type and dense chrome put off newcomers and anyone on a projector in a lab meeting.

**Suggested order:** focus (8) → batch + BIDS (1, 2) → equivalence suite + JOSS paper (4) → statistics (3) → installer (6). Items 1, 2 and 4 together are what would make a PI say "use Sema" rather than "try Sema".

---

## 5. One player, and a prep strip before analysis

**The problem.** Each container drew its own idea of time. Raw, ICA and Source had a transport; Epochs, Evoked and TFR had none, so the moment you started analysing, the player disappeared and the views stopped moving together. Cleaning steps were scattered across ribbon tabs with no sign of which were done.

**One clock.** There is one cursor *t* (recording seconds) and one play loop (`App.tsx`). Every view reads *t*. The epoch views read it through `epochAt` (`lib/epochClock.ts`), which says which trial the cursor is in and at what latency. So the transport now sits on every container except Pipeline, and what a step means depends on the container:

| | Raw · Channels · ICA · Source | Epochs · Evoked · TFR |
|---|---|---|
| ◀ ▶ and ← → | page the window | previous / next trial (lands on the event, latency 0) |
| Play | sweeps the recording | runs through the trials and skips the gaps between them |
| Readout | `0:05.00 / 3:00` | the same, plus `trial 4/17 · +384 ms` |
| Extra controls | window length (2–60 s), maximize waveform | none |

The overview strip stays underneath on both, so a trial is always shown in the place it came from. Verified in the browser: on Epochs, → steps trials 2 → 3 → back to 2, and 3 s of play never shows "between trials".

**The prep strip.** A slim row under the ribbon lists the usual cleaning path: Montage → Filter → Line noise → Bad channels → Re-reference → ICA → Epochs. Optional steps are in italics.
- It is read from the ledger (the current branch's path), not stored separately, so it cannot disagree with what was done and it follows a branch switch.
- An unfinished step opens that operation's form (or the ICA / Epochs container). The next required one is ringed.
- A finished step that changed the signal opens **Before/after** on exactly that step. So every check mark can be inspected, in the same window as the waveform and the player.
- Once all required steps are done it says "ready for analysis". It folds to one chip.

**Still to do.**
1. A waveform before/after (a few seconds, same window as the player), next to the spectrum one.
2. Data-quality numbers on the prep chips (for example "Bad channels · 3 of 32").
3. Play on Evoked could sweep *latency* inside the average rather than the recording, since there is only one trial.
4. Order warnings ("ICA on data high-passed below 1 Hz").

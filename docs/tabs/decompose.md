# Decompose

![Fitting ICA, opening a component, marking it and removing it](../img/tabs/decompose.gif)

*Recorded live: fit 20 components, inspect IC 1, mark it, apply the removal.*

Decompose splits the cleaned signal into independent components, so eye
blinks, heartbeat and muscle can be removed without discarding channels.

| Group | Controls | MNE underneath |
|---|---|---|
| **ICA** | components · **Fit** | `mne.preprocessing.ICA(n_components).fit(raw)` |
| **Prerequisites** | montage ✓ · ≥1 Hz high-pass ✓ · fitted ✓ | checks only, shown as chips |
| **Classify** | **ICLabel** · **Mark artifacts…** | `mne_icalabel.label_components()` |
| **Review** | done on the ICA view | `ica.exclude`, `ica.apply(raw)` |

## Reviewing components

The **ICA** view shows every component's scalp map with its share of variance.
Click one to see its activation and spectrum beside the waveform; double-click
to mark it for removal. **Apply: remove N** applies the exclusion as one ledger
step, so you can branch before it and compare.

## Why its own tab

ICA has prerequisites, a slow fit and a review step, and it is optional. As
its own tab it can show its prerequisites as chips and stay out of the way when
you skip it.

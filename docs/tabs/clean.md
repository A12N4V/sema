# Clean

![Applying a 1–40 Hz band-pass and a 60 Hz notch, then checking the before/after spectrum](../img/tabs/clean.gif)

*Recorded live: band-pass, notch, then the before/after spectrum and an average reference.*

Clean removes what isn't brain before anything tries to model what is.

| Group | Controls | MNE underneath |
|---|---|---|
| **Band-pass** | high-pass · low-pass (Hz) · **Apply** | `raw.filter(l_freq, h_freq)` |
| **Notch** | line frequency (50 or 60 Hz) · **Apply** | `raw.notch_filter()` |
| **Reference** | average · REST · chosen channels · **Apply** | `raw.set_eeg_reference()` |
| **Artifacts** | **By amplitude…** · **Detect muscle** | amplitude annotations, `annotate_muscle_zscore()` |
| **Automatic** | **Detect bad channels** · **Interpolate** | flat and noisy channel detection, `interpolate_bads()` |

## Check every step

Open **Before/after** in either visualization pane: it overlays the spectrum
before and after the latest step, so a notch shows as a removed spike and a
high-pass as a lowered floor. Each applied step also ticks its chip in the
[prep strip](views.md#the-prep-strip).

## Why it comes before Decompose

ICA is unstable on slow drifts, so MNE recommends a high-pass of at least 1 Hz
before fitting. Decompose won't fit until that is done, and it says so.

# Epoch

![Cutting epochs, averaging to an evoked response, and computing Morlet time-frequency](../img/tabs/epoch.gif)

*Recorded live: create epochs, view them, average, then compute a 4–40 Hz Morlet TFR.*

Epoch turns a continuous recording into trials, the unit most EEG statistics
work on.

| Group | Controls | MNE underneath |
|---|---|---|
| **Cut trials** | tmin · tmax (s) · reject (µV) · **Create epochs** | `mne.Epochs(raw, events, tmin, tmax, reject)` |
| **Average** | **To evoked** | `epochs.average()` |
| **Time-frequency** | from · to (Hz) · **Morlet** | `epochs.compute_tfr('morlet', freqs)` |
| **Chain** | events → epochs → evoked → tfr | shows which objects exist |

Events come from the recording's annotations or stim channel. Without any,
Sema cuts fixed-length epochs (`mne.make_fixed_length_events`) and says so in
the ledger.

## Views it fills

**Epochs** (trial image and butterfly), **Evoked** (butterfly plus joint
topomaps) and **TFR** (power over time and frequency, baseline-corrected in dB).
All three follow the shared cursor.

## Why after Decompose

Artifacts removed from the continuous data stay removed in every trial. Doing
it the other way round means rejecting more trials.

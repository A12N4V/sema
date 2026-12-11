# Home

![Loading the synthetic sample, playing it, paging channels, raising the gain and switching figures](../img/tabs/home.gif)

*Recorded live on the synthetic sample.*

Home is where you land after opening a recording. It sets the facts the rest of
the pipeline depends on, and it controls the figures.

| Group | Controls | MNE underneath |
|---|---|---|
| **Montage** | layout (`standard_1020`, `standard_1005`, `biosemi32/64/128`, `easycap-M1`, `GSN-HydroCel-128`) · **Set** | `raw.set_montage()` |
| **Channels** | **Bad channels…** · **Interpolate** | `raw.info['bads']`, `raw.interpolate_bads()` |
| **Sampling** | rate (Hz) · **Resample** | `raw.resample()` |
| **Figures** | **Prepare all** | renders every figure for the current signal ahead of time |

## The workspace

- **Waveform** (left): the traces. Page channels with ◀ ▶, change the gain with
  ＋ −, drag to zoom.
- **Visualization A and B** (right): two panes, each showing **Topography**,
  **3D field**, **Spectrum**, **Before/after** or **Band power**. The topography
  follows the cursor; the band chips (alpha, beta…) choose what it maps.
- **Transport** (bottom): play and pause (space), step a window, 1×/2×/4×
  speed, window length from 2 to 60 s, and an overview of the whole recording.

## Why it comes first

A montage is a prerequisite for topomaps, ICA and source estimation, and the
sampling rate decides how much everything after costs. Both belong before any
cleaning, so they sit on the first tab.

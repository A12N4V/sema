# Localize

![Computing a dSPM source estimate at the cursor and viewing it on the cortex](../img/tabs/localize.gif)

*Recorded live: dSPM on the fsaverage template, around the cursor.*

Localize estimates which cortical sources produce what the sensors record.

| Group | Controls | MNE underneath |
|---|---|---|
| **Inverse** | method: dSPM · MNE · sLORETA · eLORETA · **Compute at cursor** | `make_inverse_operator()`, `apply_inverse_raw()` |
| **Window** | ± seconds around the cursor | the stretch of data that is projected |
| **Template** | fsaverage (first run downloads about 770 MB) | `mne.datasets.fetch_fsaverage()` |

The **Source** view shows the estimate on an inflated cortex (left, right or
both hemispheres; lateral, medial or dorsal), and below it the time course of
the peak vertex. Click the time course to move the shared cursor. If the cursor
leaves the computed window, **Recompute here** projects the new stretch.

## Without an MRI

The template head means you need no subject MRI, which suits teaching and
exploration. For publication-grade localisation use the subject's own
anatomy in MNE directly; the exported `pipeline.py` is the starting point.

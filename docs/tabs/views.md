# Views and the prep strip

## The views (bottom strip)

| View | Shows | Made from |
|---|---|---|
| **Raw** | waveform plus two figure panes | the recording |
| **Channels** | sensor layout, bad channels, per-channel statistics | Raw |
| **ICA** | component maps, activations, spectra | Raw after Fit |
| **Epochs** | trial image and butterfly | Raw plus events |
| **Evoked** | the averaged response with joint topomaps | Epochs |
| **TFR** | time-frequency power | Epochs |
| **Source** | cortical estimate and peak time course | Raw plus inverse |
| **Pipeline** | the ledger and the exported script | everything |

A view that can't exist yet is locked and names its prerequisite. Every view
follows the same cursor, so the transport (play, step, speed, window) drives
them all.

## The prep strip

Under the ribbon:

**Montage → Filter → Line noise → Bad channels → Re-reference → ICA → Epochs**

Each chip is *done*, *next* or *optional*. Clicking one jumps to the ribbon
group that does it. Hover for the recommendation (for example "band-pass, e.g.
1–40 Hz; ICA wants ≥1 Hz"). The strip folds to a single **Prep 5/7** chip if
you want the room.

## Keyboard

Space plays and pauses, the arrows step, and ⌘K searches every operation by
name. See [Keyboard & commands](../COMMANDS.md).

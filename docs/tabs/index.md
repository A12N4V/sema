# Why these tabs

Sema has three strips, and each answers a different question.

| Strip | Where | Tabs | Answers |
|---|---|---|---|
| **Ribbon** | top | Home · Clean · Decompose · Epoch · Localize · Export | *What can I do next?* (verbs: the operations) |
| **Prep strip** | under the ribbon | Montage → Filter → Line noise → Bad channels → Re-reference → ICA → Epochs | *Where am I in the cleaning?* |
| **Views** | bottom | Raw · Channels · ICA · Epochs · Evoked · TFR · Source · Pipeline | *What do I have?* (nouns: the data objects) |

## Verbs on top, nouns at the bottom

MNE-Python is organised the same way. Its objects are `Raw`, `ICA`, `Epochs`,
`Evoked`, `AverageTFR` and `SourceEstimate`, and the bottom strip is that list,
in the order each is made from the one before it. The ribbon holds the
operations, grouped by the stage of the standard pipeline where you reach for
them. If you know MNE, you read the strips as your own script. If you don't,
you learn the pipeline from them.

## Left to right is the pipeline

Each ribbon tab is the stage after the one on its left:

1. **[Home](home.md)**: get oriented. Montage, channels, sampling rate, and the figures.
2. **[Clean](clean.md)**: remove what is not brain. Filters, line noise, reference, bad channels.
3. **[Decompose](decompose.md)**: separate the sources that are left, and remove eye and muscle components.
4. **[Epoch](epoch.md)**: cut trials around events, average them, go to time-frequency.
5. **[Localize](localize.md)**: from sensors to cortex.
6. **[Export](export.md)**: take the result, and the script that made it, with you.

A step that can't run yet shows *why* ("needs a montage and a ≥1 Hz high-pass")
instead of disappearing, so the interface teaches the order.

## Why the views sit at the bottom

They behave like the sheets of a spreadsheet: they switch what the canvas
shows, not what the tools do. The bottom is also where a thumb rests, so on a
phone the strip becomes the app's bottom bar. See
[Views and the prep strip](views.md).

## Why the active tab lights up instead of underlining

A 1 px border at 10–12 px type was easy to miss. The active tab now lights
its label and icon in the accent and raises the weight, so it doesn't rely on
colour alone (WCAG 1.4.1).

The full reasoning, including what is still weak about the arrangement, is in
the [design rationale](../DESIGN_RATIONALE.md).

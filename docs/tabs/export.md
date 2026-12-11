# Export

![Opening the Export tab and the Pipeline view, which lists each step with its MNE code](../img/tabs/export.gif)

*Recorded live: the Pipeline view lists every step with the code it ran.*

Export is where the session leaves Sema.

| Group | Download | What it is |
|---|---|---|
| **Reproduce** | `pipeline.py` | a runnable MNE script for every step on the current branch |
| **Data** | `raw.fif` (and `epochs.fif` once trials exist) | the processed data in MNE's own format |
| **Data** | `summary.csv` | one row per step: operation, parameters, MNE version |

## The Pipeline view

The **Pipeline** view at the bottom is the ledger: one row per step, from
*pristine* to the latest, each with its MNE call. Click a row to see its
parameters, **check out** to go back to it, and branch from there. The right
pane shows the script as it will be exported.

## Why last

It is the end of the chain and depends on all of it. It is also the reason
for the rest of the design: if everything is recorded, the export is always
complete.

---
hide: [navigation, toc]
title: Sema, a reproducible EEG workbench
---

# Sema { .home-title }

<div class="board" markdown>

<section class="center" markdown>

![Sema](img/hero.svg){ width="100%" }

<p class="kicker">for EEG and MEG research</p>
<p class="lede">The EEG workbench that <em>writes your methods section</em>.</p>
<p class="sub">Clean, decompose, epoch and localize with MNE-Python from a browser tab. Every click is a real MNE call, every call is recorded, and the whole session exports as the script that reproduces it.</p>

[Open the live app](https://a12n4v.github.io/sema/app/){ .md-button .md-button--primary }
[Read the guide](GUIDE.md){ .md-button }
[Cite Sema](#cite){ .md-button }

<div class="claims" markdown>
<div><b>Real MNE</b>Not a reimplementation. Each operation calls the MNE-Python function your reviewers already trust.</div>
<div><b>Recorded</b>Operation, parameters and MNE version go into a ledger, one row per click.</div>
<div><b>Rerunnable</b>Any branch exports as <code>pipeline.py</code>, which reruns without Sema installed.</div>
</div>

</section>

<section markdown>

<p class="kicker">the problem</p>
<p class="lede">"How exactly did you clean the data?"</p>

Reviewers ask it, and most EEG papers can't fully answer. Point-and-click tools
lose the parameters. Hand-written scripts drift from what was actually run, and
the bad channel someone dropped in a GUI three months ago is gone from both.
Sema keeps the answer as you work: the ledger on the left is what you clicked,
the code on the right is what it exports.

![The ledger: every click becomes a row, and the session exports as an MNE script](img/ledger.svg){ width="100%" }

</section>

<section markdown>

<p class="kicker">see it work</p>
<p class="lede">One player drives every view.</p>

Press play and the traces scroll while the topomap and spectrum follow the
cursor. Step back and every figure moves with you. This is the real app on its
synthetic sample, recorded live.

![Loading the synthetic sample, playing the recording and switching the figures](img/tabs/home.gif)

</section>

<section markdown>

<p class="kicker">why researchers use it</p>
<p class="lede">Built for papers, theses and teaching.</p>

<div class="reasons" markdown>
<div markdown>
### <span class="n">01</span>A methods section you can hand over
The exported `pipeline.py` lists each MNE call with its exact parameters, in
order. Paste it into supplementary material, or run it on the next subject.
</div>
<div markdown>
### <span class="n">02</span>Validated maths
Filtering, ICA, epoching, time-frequency and source estimates are MNE-Python's,
with MNE's defaults and MNE's citations. Sema adds the interface, not new
algorithms.
</div>
<div markdown>
### <span class="n">03</span>Branch instead of overwrite
Try a 0.1 Hz and a 1 Hz high-pass side by side. Both branches are kept, and both
export. Comparing preprocessing choices becomes an afternoon, not a rewrite.
</div>
<div markdown>
### <span class="n">04</span>Patient data stays on the machine
The [live app](https://a12n4v.github.io/sema/app/) runs MNE in your browser
through WebAssembly; nothing is uploaded. For larger files, run it locally or in
Docker inside your institution.
</div>
<div markdown>
### <span class="n">05</span>Teach a lab in a browser tab
Students open a link and are looking at EEG in under a minute, with no Python
install. The prep strip shows what is done and what comes next, and locked tabs
name their prerequisites.
</div>
<div markdown>
### <span class="n">06</span>Open and citable
MIT licensed, with a `CITATION.cff`. Adding a method takes one decorator, and
it then appears in the ribbon, the palette, the ledger and the export.
</div>
</div>

</section>

<section markdown>

<p class="kicker">the interface</p>
<p class="lede">Raw to source in six tabs, left to right.</p>

The ribbon is ordered like the standard pipeline, and the strip at the bottom
lists the MNE objects each step produces. [Why these tabs?](tabs/index.md)

<div class="tabs">
<a href="tabs/home/"><b>Home</b><span>montage, channels, sampling and the figures</span></a>
<a href="tabs/clean/"><b>Clean</b><span>band-pass, notch, reference, artifacts</span></a>
<a href="tabs/decompose/"><b>Decompose</b><span>ICA, ICLabel, removing components</span></a>
<a href="tabs/epoch/"><b>Epoch</b><span>trials, evoked responses, time-frequency</span></a>
<a href="tabs/localize/"><b>Localize</b><span>dSPM, sLORETA and eLORETA on fsaverage</span></a>
<a href="tabs/export/"><b>Export</b><span>pipeline.py, FIF files, summary tables</span></a>
</div>

</section>

<section markdown>

<p class="kicker">how it compares</p>
<p class="lede">The speed of a GUI and the record of a script.</p>

| | GUI toolboxes | Hand-written scripts | **Sema** |
|---|---|---|---|
| Interactive figures while you clean | yes | slow to write | **yes** |
| Exact parameters kept | often lost | yes | **yes, per click** |
| Rerunnable without the tool | rarely | yes | **yes, `pipeline.py`** |
| Compare preprocessing variants | redo by hand | copy the script | **branches** |
| Install for students | licence or toolbox | Python setup | **a link** |

See the [EEGLAB parity table](EEGLAB_PARITY.md) for a step-by-step comparison.

</section>

<section class="center" markdown>

<p class="kicker" id="cite">use it, cite it</p>
<p class="lede">Try it on the synthetic sample now.</p>

[Open the live app](https://a12n4v.github.io/sema/app/){ .md-button .md-button--primary }
[Install locally](GUIDE.md#1-get-a-recording-in){ .md-button }

```bash
git clone https://github.com/A12N4V/sema.git && cd sema
./scripts/setup.sh && ./dev.sh      # http://localhost:5173
```

If Sema helped your analysis, cite it with the repository's
[CITATION.cff](https://github.com/A12N4V/sema/blob/main/CITATION.cff), and cite
[MNE-Python](https://mne.tools/stable/documentation/cite.html), which does the work underneath.

</section>

</div>

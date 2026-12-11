import { Play, Pause, ChevronsLeft, ChevronsRight, Maximize2, Minimize2 } from "lucide-react";
import { OgStrip } from "../panels/OgStrip";
import { fmtTime } from "../../lib/plot/scales";
import { epochAt, trialEvent, trialFrom } from "../../lib/epochClock";
import { useStore } from "../../store/store";
import { Segmented } from "../ui/primitives";
import type { Page } from "../../lib/router";

/**
 * The session's one clock and its one transport, on every container that has
 * a time axis.
 *
 * There is a single cursor `t`, in recording seconds, and one play loop
 * (App.tsx). Every view answers to it: the waveform, topomaps, ICA traces and
 * the source brain read `t` directly; Epochs, Evoked and TFR read it through
 * `epochAt`, which says which trial the cursor is in and at what latency. So
 * "centralising the timeline" is not a second player per container, it is the
 * same player changing what a step means:
 *
 *   recording containers   ◀ ▶ page the window, play sweeps the recording
 *   trial containers       ◀ ▶ step one trial, play runs through the trials
 *                          and skips the gaps between them
 *
 * The overview strip stays underneath on both, so you always see where in the
 * recording the trial you are looking at came from.
 *
 * `context` names what the viewport is showing and what it derives from: the
 * second half of "are we looking at the same data?".
 */
const CONTEXT: Record<Page, (n: number) => string> = {
  signal: (n) => `Raw · ${n} channels`,
  channels: (n) => `Raw · ${n} channels and their annotations`,
  ica: () => "ICA · components of Raw",
  source: () => "Source · inverse of Raw",
  epochs: () => "Epochs · trials cut from Raw",
  evoked: () => "Evoked · average of Epochs",
  tfr: () => "Time-frequency · power over Epochs",
  pipeline: () => "Pipeline · provenance of Raw",
};

const WINDOWS = [2, 5, 10, 20, 30, 60];
const btn = "rounded-xs border border-seam p-0.5 transition-colors hover:border-seam-bright hover:text-fg disabled:opacity-40";

export function TimeBar({ page, trials = false }: { page: Page; trials?: boolean }) {
  const session = useStore((s) => s.session);
  const playing = useStore((s) => s.playing);
  const setPlaying = useStore((s) => s.setPlaying);
  const pageWindow = useStore((s) => s.pageWindow);
  const seekTo = useStore((s) => s.seekTo);
  const t = useStore((s) => s.t);
  const speed = useStore((s) => s.speed);
  const windowStart = useStore((s) => s.windowStart);
  const windowDuration = useStore((s) => s.windowDuration);
  const setWindow = useStore((s) => s.setWindow);
  const setSpeed = useStore((s) => s.setSpeed);
  const maximized = useStore((s) => s.maximized);
  const setMaximized = useStore((s) => s.setMaximized);
  const clock = useStore((s) => s.epochsClock);
  if (!session) return null;

  const byTrial = trials && !!clock?.onsets.length;
  const hit = byTrial ? epochAt(clock, t) : null;
  const step = (dir: -1 | 1) => {
    if (!byTrial) return pageWindow(dir);
    const j = trialFrom(clock, t, dir);
    if (j !== null) seekTo(trialEvent(clock!, j));
  };
  const unit = byTrial ? "trial" : "window";

  return (
    <div className="shrink-0 border-t border-seam bg-bg">
      <div className="flex items-center gap-2 px-2 py-1.5 text-xs text-fg-dim">
        <button className={btn} title={`Previous ${unit}  (←)`} aria-label={`Previous ${unit}`} onClick={() => step(-1)}>
          <ChevronsLeft size={12} />
        </button>
        <button
          className={btn}
          title={playing ? "Pause  (space)" : byTrial ? "Play through the trials  (space)" : "Play  (space)"}
          aria-label={playing ? "Pause" : "Play"}
          onClick={() => setPlaying(!playing)}
        >
          {playing ? <Pause size={12} /> : <Play size={12} />}
        </button>
        <button className={btn} title={`Next ${unit}  (→)`} aria-label={`Next ${unit}`} onClick={() => step(1)}>
          <ChevronsRight size={12} />
        </button>

        <span className="mono shrink-0 tabular-nums text-fg-faint">
          {fmtTime(t)} / {fmtTime(session.duration_seconds)}
        </span>

        {/* on trial containers, the same cursor read on the epoch clock */}
        {byTrial && (
          <span className="mono shrink-0 tabular-nums" aria-live="polite">
            {hit
              ? <span className="text-accent">trial {hit.index + 1}/{clock!.onsets.length} · {hit.latency >= 0 ? "+" : "−"}{Math.abs(hit.latency * 1000).toFixed(0)} ms</span>
              : <span className="text-fg-faint">between trials</span>}
          </span>
        )}

        <Segmented
          size="xs"
          value={String(speed)}
          onChange={(v) => setSpeed(Number(v))}
          options={[{ value: "1", label: "1×" }, { value: "2", label: "2×" }, { value: "4", label: "4×" }]}
        />

        {!byTrial && (
          <label className="flex items-center gap-1 max-[700px]:hidden" title="Seconds of recording on screen  ([ and ])">
            <span className="sr-only">Window length</span>
            <select
              value={WINDOWS.includes(Math.round(windowDuration)) ? Math.round(windowDuration) : ""}
              onChange={(e) => setWindow(windowStart, Number(e.target.value))}
              className="mono h-5 rounded-xs border border-seam bg-bg px-1 text-2xs text-fg-dim outline-none hover:text-fg focus:border-accent/60"
            >
              {!WINDOWS.includes(Math.round(windowDuration)) && <option value="">{windowDuration.toFixed(1)}s</option>}
              {WINDOWS.map((d) => <option key={d} value={d}>{d}s window</option>)}
            </select>
          </label>
        )}
        {page === "signal" && (
          <button
            className={btn}
            title={maximized ? "Restore panes  (esc)" : "Maximize the waveform"}
            aria-label={maximized ? "Restore panes" : "Maximize the waveform"}
            aria-pressed={!!maximized}
            onClick={() => setMaximized(maximized ? null : "waveform")}
          >
            {maximized ? <Minimize2 size={12} /> : <Maximize2 size={12} />}
          </button>
        )}

        {/* what the viewport above is, and what it derives from */}
        <span className="mono ml-auto truncate text-2xs text-fg-faint">
          {CONTEXT[page](session.n_channels)}
        </span>
      </div>
      <div className="h-[42px] border-t border-seam">
        <OgStrip />
      </div>
    </div>
  );
}

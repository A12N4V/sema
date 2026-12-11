import { useState } from "react";
import { clsx } from "clsx";
import { Check, ChevronDown, ChevronRight } from "lucide-react";
import { useStore } from "../../store/store";
import { navigate, sessionPath, type Page } from "../../lib/router";
import type { LedgerEntry } from "../../api/client";

/**
 * The preprocessing checklist, between the ribbon and the data.
 *
 * Most EEG analyses go through the same cleaning steps before anything is
 * averaged, and most mistakes are a step skipped or done out of order (ICA on
 * an unfiltered recording, epochs before bad channels). The ribbon lists every
 * operation; this strip shows the usual path through them and where this
 * session is on it. It is read from the ledger, not kept separately, so it can't
 * disagree with what was actually done, and it follows branch switches.
 *
 *   to do   → opens that operation's form
 *   done    → opens Before/after on the step that did it, so every check mark
 *             can be inspected, on the same player as everything else
 */
interface Step {
  id: string;
  label: string;
  hint: string;
  optional?: boolean;
  ops: string[];            // ledger ops that count as doing this step
  open: { op: string } | { page: Page };
  signal?: boolean;         // changes the signal, so Before/after can show it
}

const STEPS: Step[] = [
  { id: "montage", label: "Montage", hint: "sensor positions, needed for topomaps, ICA labels and source", ops: ["set_montage"], open: { op: "set_montage" } },
  { id: "filter", label: "Filter", hint: "band-pass, e.g. 1–40 Hz; ICA wants ≥1 Hz", ops: ["filter"], open: { op: "filter" }, signal: true },
  { id: "notch", label: "Line noise", hint: "notch at 50 or 60 Hz", optional: true, ops: ["notch"], open: { op: "notch" }, signal: true },
  { id: "bads", label: "Bad channels", hint: "find and mark (or interpolate) broken channels", ops: ["detect_bad_channels", "set_bads", "interpolate_bads", "drop_channels"], open: { op: "detect_bad_channels" }, signal: true },
  { id: "ref", label: "Re-reference", hint: "average or a chosen reference", optional: true, ops: ["set_reference"], open: { op: "set_reference" }, signal: true },
  { id: "ica", label: "ICA", hint: "remove eye and heart components", optional: true, ops: ["apply_ica"], open: { page: "ica" }, signal: true },
  { id: "epochs", label: "Epochs", hint: "cut trials around events: analysis starts here", ops: ["make_epochs"], open: { page: "epochs" } },
];

const KEY = "sema:prepOpen";

export function PrepStepper({ page }: { page: Page }) {
  const session = useStore((s) => s.session);
  const history = useStore((s) => s.history);
  const capabilities = useStore((s) => s.capabilities);
  const openOp = useStore((s) => s.openOp);
  const requestCompare = useStore((s) => s.requestCompare);
  const [open, setOpen] = useState(() => {
    try { return localStorage.getItem(KEY) !== "0"; } catch { return true; }
  });
  if (!session) return null;

  const onPath = history.filter((e) => e.on_path);
  const last = (ops: string[]): LedgerEntry | undefined => {
    for (let i = onPath.length - 1; i >= 0; i--) if (ops.includes(onPath[i].op)) return onPath[i];
    return undefined;
  };
  const rows = STEPS.map((st) => {
    const entry = last(st.ops);
    const done = !!entry
      || (st.id === "montage" && session.has_montage)
      || (st.id === "epochs" && capabilities.includes("epochs"));
    return { st, entry, done };
  });
  const next = rows.find((r) => !r.done && !r.st.optional);
  const nDone = rows.filter((r) => r.done).length;

  const toggle = () => {
    setOpen(!open);
    try { localStorage.setItem(KEY, open ? "0" : "1"); } catch { /* ignore */ }
  };
  const go = (p: Page) => navigate(sessionPath(session.session_id, p));
  const act = (r: (typeof rows)[number]) => {
    if (r.done && r.entry && r.st.signal) {
      requestCompare(r.entry.seq);
      if (page !== "signal") go("signal");
      return;
    }
    if ("page" in r.st.open) go(r.st.open.page);
    else openOp(r.st.open.op);
  };

  return (
    <nav aria-label="Preprocessing steps" className="flex h-7 shrink-0 items-center gap-1 overflow-x-auto border-b border-seam bg-bg px-2 text-xs">
      <button
        onClick={toggle}
        aria-expanded={open}
        className="flex shrink-0 items-center gap-1 rounded-xs px-1 text-fg-dim hover:text-fg"
        title={open ? "Hide the preprocessing steps" : "Show the preprocessing steps"}
      >
        {open ? <ChevronDown size={12} /> : <ChevronRight size={12} />}
        <span className="font-medium">Prep</span>
        <span className="mono tabular-nums text-fg-faint">{nDone}/{rows.length}</span>
      </button>
      {open && rows.map((r, i) => {
        const isNext = r === next;
        return (
          <div key={r.st.id} className="flex shrink-0 items-center">
            {i > 0 && <span aria-hidden className={clsx("mx-0.5 h-px w-3", r.done ? "bg-accent/60" : "bg-seam")} />}
            <button
              onClick={() => act(r)}
              title={
                r.done && r.entry ? `${r.entry.label}${r.st.signal ? " · click to see what it changed" : ""}`
                : r.done ? `${r.st.label}: done`
                : `${r.st.label}: ${r.st.hint}${r.st.optional ? " (optional)" : ""}`
              }
              className={clsx(
                "flex items-center gap-1 rounded-full border px-2 py-px transition-colors",
                r.done && "border-accent/40 text-accent hover:bg-accent/10",
                !r.done && isNext && "border-accent text-fg hover:bg-accent/10",
                !r.done && !isNext && "border-seam text-fg-dim hover:text-fg",
              )}
            >
              {r.done
                ? <Check size={11} aria-hidden />
                : <span aria-hidden className={clsx("h-1.5 w-1.5 rounded-full", isNext ? "bg-accent" : "border border-fg-faint")} />}
              <span className={clsx(r.st.optional && !r.done && "italic")}>{r.st.label}</span>
              <span className="sr-only">{r.done ? "(done)" : isNext ? "(next)" : r.st.optional ? "(optional)" : ""}</span>
            </button>
          </div>
        );
      })}
      {open && !next && <span className="ml-2 shrink-0 text-fg-faint">ready for analysis: Evoked, TFR, Source</span>}
    </nav>
  );
}

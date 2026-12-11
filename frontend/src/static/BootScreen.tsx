import { useEffect, useState } from "react";
import { bootStatic, type Progress } from "./boot";

/**
 * Static build: starts the in-browser backend. The app renders as soon as the
 * service worker routes requests; Python (~20–60 s on a first visit, cached
 * after) loads behind it, shown by a small pill. EEG calls wait for it.
 */
export function BootScreen({ children }: { children: React.ReactNode }) {
  const [p, setP] = useState<Progress>({ stage: "Starting", pct: 0 });
  const [routed, setRouted] = useState(false);
  const [py, setPy] = useState<"loading" | "ready" | "error">("loading");
  const [err, setErr] = useState("");
  useEffect(() => {
    const fail = (e: Error) => { setErr(e.message); setPy("error"); };
    const { controlled, python } = bootStatic(setP);
    controlled.then(() => setRouted(true), fail);
    python.then(() => setPy("ready"), fail);
  }, []);
  if (!routed)
    return (
      <main className="grid h-dvh place-items-center bg-bg px-4 text-fg">
        <p className="text-sm text-fg-dim" role="status">{py === "error" ? `Could not start: ${err}` : "Starting Sema…"}</p>
      </main>
    );
  return (
    <>
      {children}
      {py !== "ready" && (
        <div role="status" aria-live="polite"
             className="fixed bottom-10 left-1/2 z-50 w-[min(22rem,calc(100vw-2rem))] -translate-x-1/2 rounded-md border border-seam bg-panel px-3 py-2 text-xs text-fg shadow-lg">
          {py === "error" ? (
            <span className="text-alert">Python could not start in this browser: {err}</span>
          ) : (
            <>
              <div className="flex justify-between gap-2"><span>Python in your browser · {p.stage}…</span><span className="text-fg-faint">{p.pct}%</span></div>
              <div className="mt-1.5 h-0.5 overflow-hidden rounded-full bg-panel-2" aria-hidden>
                <div className="h-full bg-accent transition-[width] duration-500" style={{ width: `${p.pct}%` }} />
              </div>
              <p className="mt-1.5 text-fg-faint">EEG runs on MNE-Python via WebAssembly; nothing leaves your machine.</p>
            </>
          )}
        </div>
      )}
    </>
  );
}

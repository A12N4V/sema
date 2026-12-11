// Static build (GitHub Pages): start the in-browser backend before the app.
// sw.js catches every request under <base>api/ and posts it here; the Pyodide
// worker answers it. Resolves once both are in place.

export const STATIC = import.meta.env.VITE_STATIC === "1";

export type Progress = { stage: string; pct: number };

/**
 * Resolves `controlled` once the service worker routes requests (the app can
 * render: omics reads the snapshot, /api calls wait in the worker's queue),
 * and `python` once MNE is importable.
 */
export function bootStatic(onProgress: (p: Progress) => void): { controlled: Promise<void>; python: Promise<void> } {
  if (!("serviceWorker" in navigator)) {
    const no = Promise.reject(new Error("this browser has no service workers, which the static demo needs"));
    return { controlled: no, python: no };
  }
  const base = import.meta.env.BASE_URL;

  const worker = new Worker(new URL("./py.worker.ts", import.meta.url), { type: "module" });
  const pending = new Map<number, MessagePort>();
  let seq = 0;
  const ready = new Promise<void>((resolve, reject) => {
    worker.onmessage = (e) => {
      const m = e.data;
      if (m.type === "progress") onProgress(m);
      else if (m.type === "ready") resolve();
      else if (m.type === "error") reject(new Error(m.message));
      else if (m.type === "response") {
        const port = pending.get(m.id);
        pending.delete(m.id);
        port?.postMessage({ status: m.status, headers: m.headers, body: m.body }, [m.body]);
      }
    };
  });
  worker.postMessage({ type: "boot", appZip: `${base}py/app.zip` });

  navigator.serviceWorker.addEventListener("message", (e) => {
    if (e.data?.type !== "sema-request") return;
    const id = ++seq;
    pending.set(id, e.ports[0]);
    const { method, path, headers, body } = e.data;
    worker.postMessage({ type: "request", id, method, path, headers, body }, body ? [body] : []);
  });

  const controlled = navigator.serviceWorker.register(`${base}sw.js`, { scope: base }).then(() =>
    navigator.serviceWorker.controller
      ? undefined
      : new Promise<void>((r) => navigator.serviceWorker.addEventListener("controllerchange", () => r(), { once: true })),
  );
  return { controlled, python: ready };
}

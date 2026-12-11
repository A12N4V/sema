/// <reference lib="webworker" />
// Runs the Sema FastAPI app inside Pyodide (static build only). The page posts
// each /api request here; backend/app/browser.py turns it into one ASGI call.

const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
// Prebuilt Pyodide wheels, then pure-Python ones from PyPI. fastapi/starlette are
// pinned below the versions that need a newer typing-extensions than Pyodide ships.
const BUILTIN = ["micropip", "numpy", "scipy", "scikit-learn", "matplotlib", "pydantic", "pandas", "h5py"];
const PYPI = ["mne==1.8.0", "fastapi==0.115.12", "starlette==0.46.2", "python-multipart", "pooch", "h5io", "python-picard"];

type PyResult = { toJs(): [number, [string, string][], Uint8Array]; destroy(): void };
type Handle = (m: string, p: string, h: [string, string][], b: Uint8Array | null) => Promise<PyResult>;
type Req = { id: number; method: string; path: string; headers: [string, string][]; body: ArrayBuffer | null };
interface FS {
  mkdirTree(p: string): void;
  mount(type: unknown, opts: object, at: string): void;
  syncfs(populate: boolean, cb: (err: unknown) => void): void;
  filesystems: { IDBFS: unknown };
}
interface Py {
  FS: FS;
  loadPackage(p: string[], o?: object): Promise<void>;
  runPythonAsync(src: string): Promise<unknown>;
  unpackArchive(buf: ArrayBuffer, fmt: string, o?: { extractDir?: string }): void;
  globals: { get(name: string): { handle: Handle } };
}

const DATA = "/home/pyodide/.sema";
let fs: Py | null = null;
const sync = (py: Py, populate: boolean) =>
  new Promise<void>((res) => py.FS.syncfs(populate, (e) => { if (e) console.warn("sema: IndexedDB sync failed", e); res(); }));
// write back after anything that may have changed a session: at most every 2 s
// (a throttle, not a debounce: figure prefetch POSTs arrive back to back)
let saveTimer: ReturnType<typeof setTimeout> | undefined;
const scheduleSave = () => {
  saveTimer ??= setTimeout(() => { saveTimer = undefined; if (fs) void sync(fs, false); }, 2000);
};

const say = (stage: string, pct: number) => postMessage({ type: "progress", stage, pct });

async function boot(appZip: string) {
  say("Loading Python runtime", 5);
  const { loadPyodide } = await import(/* @vite-ignore */ `${PYODIDE}pyodide.mjs`);
  const py: Py = await loadPyodide({ indexURL: PYODIDE });
  // Sessions live in SEMA_DATA_DIR; keep it in IndexedDB so a reload or a
  // shared deep link (/s/<id>) finds them again.
  py.FS.mkdirTree(DATA);
  py.FS.mount(py.FS.filesystems.IDBFS, {}, DATA);
  await sync(py, true);
  fs = py;
  say("Loading numpy, scipy, scikit-learn, matplotlib", 20);
  await py.loadPackage(BUILTIN, { messageCallback: () => {} });
  say("Installing MNE-Python and FastAPI", 60);
  await py.runPythonAsync(`import micropip\nawait micropip.install(${JSON.stringify(PYPI)})`);
  say("Loading Sema", 85);
  py.unpackArchive(await (await fetch(appZip)).arrayBuffer(), "zip", { extractDir: "/home/pyodide/src" });
  await py.runPythonAsync(`import sys\nsys.path.insert(0, "/home/pyodide/src")\nimport app.browser as B`);
  say("Ready", 100);
  return py.globals.get("B").handle;
}

let ready: ReturnType<typeof boot> | null = null;
// One request at a time: the app is single-threaded and shares session state.
let queue: Promise<unknown> = Promise.resolve();

self.onmessage = (e: MessageEvent) => {
  const m = e.data;
  if (m.type === "boot") {
    ready = boot(m.appZip);
    ready.then(() => postMessage({ type: "ready" }), (err) => postMessage({ type: "error", message: String(err?.message ?? err) }));
    return;
  }
  if (m.type !== "request" || !ready) return;
  const r = m as Req & { type: string };
  queue = queue.then(async () => {
    try {
      const handle = await ready!;
      const res = await handle(r.method, r.path, r.headers, r.body ? new Uint8Array(r.body) : null);
      const [status, headers, body] = res.toJs();
      res.destroy();
      const buf = body.slice().buffer;
      postMessage({ type: "response", id: r.id, status, headers, body: buf }, { transfer: [buf] });
      if (r.method !== "GET" && r.method !== "HEAD") scheduleSave();
    } catch (err) {
      const body = new TextEncoder().encode(JSON.stringify({ detail: `In-browser Python error: ${String((err as Error)?.message ?? err).slice(-600)}` })).buffer;
      postMessage({ type: "response", id: r.id, status: 500, headers: [["content-type", "application/json"]], body }, { transfer: [body] });
    }
  });
};

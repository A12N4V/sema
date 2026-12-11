// Static build only (GitHub Pages). There is no server, so this worker answers
// the app's HTTP requests itself:
//   <base>api/...        -> relayed to the page, which runs the FastAPI app in
//                           Pyodide (src/static/) and replies on a port
//   <base>omics/api/...  -> read-only snapshot recorded by scripts/snapshot_omics.py
// Everything else falls through to the network. Going through a service worker
// (rather than patching fetch) means <img src> and <a href download> work too.

const BASE = new URL("./", self.location).pathname; // e.g. /sema/
const API = BASE + "api/";
const OMICS = BASE + "omics/api/";
const SNAP = BASE + "snapshot/";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith(API)) e.respondWith(relay(e));
  else if (url.pathname.startsWith(OMICS)) e.respondWith(snapshot(e.request, url));
});

const json = (status, body) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });

// – EEG: the page owns the Pyodide worker; hand it the request –
async function relay(e) {
  const client =
    (e.clientId && (await self.clients.get(e.clientId))) ||
    (await self.clients.matchAll({ type: "window" }))[0];
  if (!client) return json(503, { detail: "Sema is not open in a tab." });
  const req = e.request;
  const url = new URL(req.url);
  const body = ["GET", "HEAD"].includes(req.method) ? null : await req.arrayBuffer();
  const { port1, port2 } = new MessageChannel();
  const reply = new Promise((resolve) => (port1.onmessage = (m) => resolve(m.data)));
  client.postMessage(
    {
      type: "sema-request",
      method: req.method,
      path: "/" + url.pathname.slice(BASE.length) + url.search,
      headers: [...req.headers],
      body,
    },
    [port2, ...(body ? [body] : [])],
  );
  const r = await reply;
  return new Response(r.status === 204 || r.status === 304 ? null : r.body, {
    status: r.status,
    headers: r.headers,
  });
}

// – omics: recorded GETs; anything else needs a local install –
let index;
async function snapshot(req, url) {
  if (req.method !== "GET")
    return json(501, {
      detail: "This is the static demo: omics runs are a read-only snapshot. Install Sema locally to run workflows.",
    });
  index ??= fetch(SNAP + "index.json").then((r) => (r.ok ? r.json() : {})).catch(() => ({}));
  const ix = await index;
  const path = "/" + url.pathname.slice(OMICS.length) + url.search;
  const hit = ix[path] ?? ix[decodeURIComponent(path)];
  if (hit) {
    const r = await fetch(SNAP + hit.f);
    return new Response(r.body, { status: r.status, headers: { "content-type": hit.t } });
  }
  // the log is polled with a growing offset; the snapshot holds it from 0
  const m = path.match(/\/log\?offset=(\d+)/);
  if (m) return json(200, { text: "", offset: Number(m[1]) });
  return json(404, { detail: "Not in the static snapshot (install Sema locally for live queries)." });
}

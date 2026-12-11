"""Run the Sema API inside the browser (Pyodide).

The static build (GitHub Pages) has no server: a Web Worker loads Pyodide,
imports this module and hands it each request the UI would have sent over
HTTP. Pyodide has no threads, so the job pool and background savers run
inline; a long job therefore finishes before its 202 returns, and the
client's first poll already sees it done.
"""
from __future__ import annotations

import concurrent.futures
import os
import threading

os.environ.setdefault("SEMA_DATA_DIR", "/home/pyodide/.sema")
os.environ.setdefault("MPLBACKEND", "Agg")  # no DOM in a worker


def _inline_start(self: threading.Thread) -> None:
    self.run()


class _InlineExecutor(concurrent.futures.Executor):
    def __init__(self, *a, **k) -> None:  # noqa: D401 - same signature as the pool
        pass

    def submit(self, fn, /, *args, **kwargs):
        f: concurrent.futures.Future = concurrent.futures.Future()
        try:
            f.set_result(fn(*args, **kwargs))
        except BaseException as e:  # noqa: BLE001 - delivered through the future
            f.set_exception(e)
        return f


threading.Thread.start = _inline_start  # type: ignore[method-assign]
concurrent.futures.ThreadPoolExecutor = _InlineExecutor  # type: ignore[misc,assignment]


async def _direct(func, *args, **kwargs):
    return func(*args, **kwargs)


async def _direct_anyio(func, *args, abandon_on_cancel=False, cancellable=None, limiter=None):
    return func(*args)


import anyio.to_thread  # noqa: E402  (FileResponse reads files through it)

anyio.to_thread.run_sync = _direct_anyio  # type: ignore[assignment]

import starlette.concurrency  # noqa: E402
import fastapi.concurrency  # noqa: E402
import fastapi.routing  # noqa: E402
import fastapi.dependencies.utils  # noqa: E402

for _m in (starlette.concurrency, fastapi.concurrency, fastapi.routing, fastapi.dependencies.utils):
    if hasattr(_m, "run_in_threadpool"):
        _m.run_in_threadpool = _direct  # type: ignore[attr-defined]

from app.main import app  # noqa: E402


async def handle(method: str, path: str, headers: list[list[str]], body: bytes | None):
    """One HTTP exchange against the ASGI app; returns (status, headers, body)."""
    raw_path, _, query = path.partition("?")
    scope = {
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": method.upper(), "scheme": "http", "path": raw_path,
        "raw_path": raw_path.encode(), "query_string": query.encode(),
        "root_path": "", "server": ("browser", 80), "client": ("browser", 0),
        "headers": [(k.lower().encode("latin-1"), v.encode("latin-1")) for k, v in headers],
    }
    sent = False

    async def receive():
        nonlocal sent
        if sent:
            return {"type": "http.disconnect"}
        sent = True
        return {"type": "http.request", "body": bytes(body or b""), "more_body": False}

    out = {"status": 500, "headers": [], "body": bytearray()}

    async def send(msg):
        if msg["type"] == "http.response.start":
            out["status"] = msg["status"]
            out["headers"] = [[k.decode("latin-1"), v.decode("latin-1")] for k, v in msg.get("headers", [])]
        elif msg["type"] == "http.response.body":
            out["body"] += msg.get("body", b"")

    await app(scope, receive, send)
    return out["status"], out["headers"], bytes(out["body"])

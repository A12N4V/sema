"""Record a read-only snapshot of finished omics runs for the static build.

The GitHub Pages build has no server, and Plethos/Karyon need scanpy, numba
and pydeseq2, which do not run in the browser. Instead, this script asks a
running Sema (``./dev.sh``) for every GET the omics UI makes on one finished
run per workflow and writes the answers under ``frontend/public/snapshot/``.
The service worker (``frontend/public/sw.js``) serves them back.

    python scripts/snapshot_omics.py                    # newest done run per workflow
    python scripts/snapshot_omics.py --run <id> --run <id> --max-mb 4
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "public" / "snapshot"
# Logs and tables carry absolute paths; don't publish the recorder's home dir.
SCRUB = [(str(ROOT).encode(), b"sema"), (str(Path.home()).encode(), b"~")]


def _sub(b: bytes) -> bytes:
    for a, r in SCRUB:
        b = b.replace(a, r)
    return b


def scrub(body: bytes) -> bytes:
    """Replace local paths in text, and in the text members of a zip."""
    if body[:2] != b"PK":
        return body if body[:4] == b"\x89PNG" else _sub(body)
    src, out = zipfile.ZipFile(io.BytesIO(body)), io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for info in src.infolist():
            z.writestr(info, _sub(src.read(info)))
    return out.getvalue()


def key(path: str) -> str:
    return hashlib.sha1(path.encode()).hexdigest()[:16]


class Recorder:
    def __init__(self, origin: str, max_bytes: int) -> None:
        self.origin, self.max_bytes = origin.rstrip("/"), max_bytes
        self.index: dict[str, dict] = {}
        self.total = 0

    def get(self, path: str, *, keep: bool = True) -> bytes | None:
        url = f"{self.origin}/omics/api{path}"
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                ctype = r.headers.get("content-type", "application/octet-stream")
                length = int(r.headers.get("content-length") or 0)
                if length > self.max_bytes:
                    print(f"  skip {path} ({length / 1e6:.1f} MB)")
                    return None
                body = r.read()
        except Exception as e:  # noqa: BLE001 - a missing figure is not fatal
            print(f"  fail {path}: {e}")
            return None
        if len(body) > self.max_bytes:
            print(f"  skip {path} ({len(body) / 1e6:.1f} MB)")
            return None
        if keep:
            body = scrub(body)
            k = key(path)
            (OUT / k).write_bytes(body)
            self.index[path] = {"f": k, "t": ctype}
            self.total += len(body)
        return body

    def json(self, path: str):
        b = self.get(path)
        return json.loads(b) if b else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--origin", default="http://localhost:8123")
    ap.add_argument("--run", action="append", default=[], help="run id (default: newest done run per workflow)")
    ap.add_argument("--max-mb", type=float, default=3.0, help="skip any single file larger than this")
    a = ap.parse_args()

    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    rec = Recorder(a.origin, int(a.max_mb * 1e6))

    with urllib.request.urlopen(f"{a.origin}/omics/api/runs") as r:
        runs = json.load(r)
    if a.run:
        runs = [r for r in runs if r["id"] in a.run]
    else:
        picked: dict[str, dict] = {}
        for r in runs:  # newest first
            if r["status"] == "done" and r["workflow"] not in picked:
                picked[r["workflow"]] = r
        runs = list(picked.values())
    if not runs:
        raise SystemExit("no finished runs: run a demo workflow in ./dev.sh first")

    # /runs lists only what the snapshot holds
    (OUT / key("/runs")).write_text(json.dumps(runs))
    rec.index["/runs"] = {"f": key("/runs"), "t": "application/json"}

    rec.json("/capabilities")
    for wf in rec.json("/workflows") or []:
        for st in wf["stages"]:
            rec.get(f"/workflows/{wf['id']}/stages/{st['id']}/source")
            for eng in st.get("engines", []):
                rec.get(f"/workflows/{wf['id']}/stages/{st['id']}/source?engine={eng}")
        rec.json(f"/inputs/{wf['id']}")
        rec.json(f"/inputs/{wf['id']}/design?source=demo")

    for run in runs:
        rid = run["id"]
        print(f"run {rid} ({run['workflow']})")
        rec.json(f"/runs/{rid}")
        rec.json(f"/runs/{rid}/log?offset=0")
        for noun in rec.json(f"/runs/{rid}/figures") or []:
            for fig in noun["figures"]:
                base = f"/runs/{rid}/figures/{noun['id']}/{fig['id']}"
                rec.get(base)
                for v in fig.get("variants") or []:
                    rec.get(f"{base}?{urllib.parse.urlencode({'variant': v})}")
            for p in [*noun["static"], *(t["path"] for t in noun["tables"]), *(d["path"] for d in noun["downloads"])]:
                rec.get(f"/runs/{rid}/file/{'/'.join(urllib.parse.quote(s) for s in p.split('/'))}")
        rec.get(f"/runs/{rid}/export")

    (OUT / "index.json").write_text(json.dumps(rec.index, separators=(",", ":")))
    print(f"{len(rec.index)} responses, {rec.total / 1e6:.1f} MB -> {OUT}")


if __name__ == "__main__":
    main()

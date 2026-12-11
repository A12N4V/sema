#!/usr/bin/env bash
# Build the serverless version of Sema (GitHub Pages or any static host).
# EEG runs on MNE-Python inside the browser (Pyodide); omics shows the
# snapshot in frontend/public/snapshot/ (make it with scripts/snapshot_omics.py).
#
#   scripts/build_static.sh            # base /sema/; Pages uses /sema/app/ via scripts/build_site.sh
#   SEMA_BASE=/ scripts/build_static.sh
set -euo pipefail
cd "$(dirname "$0")/.."
BASE="${SEMA_BASE:-/sema/}"

# backend source for the worker: app/ minus omics (scanpy et al. don't run in WASM)
mkdir -p frontend/public/py
rm -f frontend/public/py/app.zip
(cd backend && python3 - <<'PY'
import pathlib, zipfile
with zipfile.ZipFile("../frontend/public/py/app.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(pathlib.Path("app").rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.parts[1:2] != ("omics",) and p.suffix in {".py", ".json", ".yaml", ".txt"}:
            z.write(p)
PY
)
[ -f frontend/public/snapshot/index.json ] || echo "note: no omics snapshot; the omics workbenches will be empty" >&2

cd frontend
SEMA_BASE="$BASE" VITE_STATIC=1 VITE_API_ORIGIN="${BASE%/}" npx vite build
cp dist/index.html dist/404.html   # Pages has no SPA fallback
echo "built frontend/dist for base $BASE ($(du -sh dist | cut -f1))"

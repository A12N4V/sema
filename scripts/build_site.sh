#!/usr/bin/env bash
# Build the GitHub Pages site: documentation at /sema/, the in-browser app at /sema/app/.
#
#   pip install mkdocs-material
#   scripts/build_site.sh            # -> site/
#   SKIP_APP=1 scripts/build_site.sh # docs only (fast)
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="${SEMA_ROOT:-/sema/}"          # where the site is served
APP="${ROOT}app/"

rm -rf site
mkdocs build -q -d site

if [ -z "${SKIP_APP:-}" ]; then
  SEMA_BASE="$APP" scripts/build_static.sh
  cp -R frontend/dist site/app
  # Pages has one 404.html for the whole site. Deep links into the app
  # (/sema/app/s/<id>/...) land there, so it is the app's shell; anything else
  # goes back to the docs home.
  python3 - "$ROOT" "$APP" <<'PY'
import sys
root, app = sys.argv[1:3]
html = open("site/app/index.html").read()
guard = f'<script>if(!location.pathname.startsWith("{app}"))location.replace("{root}")</script>'
open("site/404.html", "w").write(html.replace("<head>", "<head>" + guard, 1))
PY
fi
echo "built site/ ($(du -sh site | cut -f1)): docs at $ROOT, app at $APP"

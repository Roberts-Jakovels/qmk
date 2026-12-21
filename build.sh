#!/usr/bin/env bash
# Compile rj1, then regenerate the layout page from the same keymap.c.
set -euo pipefail
cd "$(dirname "$0")"
qmk config user.overlay_dir="$PWD" >/dev/null
qmk compile -kb keebio/iris/rev2 -km rj1
python3 tools/layout_viz.py >/dev/null
url="file://$PWD/layout.html"
printf 'Layout: \e]8;;%s\e\\%s\e]8;;\e\\\n' "$url" "$url"

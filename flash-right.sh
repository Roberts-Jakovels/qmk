#!/usr/bin/env bash
# Compile rj1 and flash the right half. Plug in the right half, then tap reset when prompted.
set -euo pipefail
cd "$(dirname "$0")"
qmk config user.overlay_dir="$PWD" >/dev/null
qmk flash -kb keebio/iris/rev2 -km rj1 -bl avrdude-split-right

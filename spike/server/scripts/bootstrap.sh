#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../../.." && pwd)
WORK="$ROOT/temp/udpipe-1-spike"
MODEL="finnish-tdt-ud-2.5-191206.udpipe"
URL="https://lindat.mff.cuni.cz/repository/xmlui/bitstream/handle/11234/1-3131/$MODEL"
SHA="4593b24e7f2b807ae7d795ef1c72b11e461a5f6a9bf5eb20a3ac79849e132b0a"
mkdir -p "$WORK/models"
python3 -m venv "$WORK/venv"
"$WORK/venv/bin/python" -m pip install -r "$ROOT/spike/server/requirements.txt"
if [ ! -f "$WORK/models/$MODEL" ]; then
  curl --fail --location --silent --show-error "$URL" --output "$WORK/models/$MODEL"
fi
printf '%s  %s\n' "$SHA" "$WORK/models/$MODEL" | sha256sum --check
printf 'Run: UDPIPE_MODEL_PATH=%s %s -m udpipe_spike.server\n' "$WORK/models/$MODEL" "$WORK/venv/bin/python"

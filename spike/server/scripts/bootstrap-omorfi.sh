#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../../.." && pwd)
WORK="$ROOT/temp/udpipe-1-spike"
ARCHIVE="$WORK/models/omorfi/omorfi-hfst-models-0.9.12.tar.xz"
URL="https://github.com/flammie/omorfi/releases/download/v0.9.12/omorfi-hfst-models-0.9.12.tar.xz"
SHA="3125fbc1ba996a645ab64338aa935d400bc25acd5c1a926fd4fe5ee4ef0b1ecf"
mkdir -p "$WORK/models/omorfi"
if [ ! -x "$WORK/venv/bin/python" ]; then
  printf 'Run sh spike/server/scripts/bootstrap.sh first.\n' >&2
  exit 1
fi
"$WORK/venv/bin/python" -m pip install -r "$ROOT/spike/server/requirements-omorfi.txt"
if [ ! -f "$ARCHIVE" ]; then
  curl --fail --location --silent --show-error "$URL" --output "$ARCHIVE"
fi
printf '%s  %s\n' "$SHA" "$ARCHIVE" | sha256sum --check
tar -xJf "$ARCHIVE" -C "$WORK/models/omorfi"
printf 'Omorfi model: %s/models/omorfi/omorfi.analyse.hfst\n' "$WORK"

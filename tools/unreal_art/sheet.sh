#!/usr/bin/env bash
# usage: sheet.sh <framedir> <start> <step> <cols>x<rows> <out.png> [w] [h]
set -u
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
DIR="$1"; START="$2"; STEP="$3"; TILE="$4"; OUT="$5"; W="${6:-560}"; H="${7:-315}"
EXT=png; ls "$DIR"/*.jpg >/dev/null 2>&1 && EXT=jpg
"$SEAPLANE_FFMPEG" -y -hide_banner -loglevel error -start_number "$START" \
  -i "$DIR/f.%04d.$EXT" \
  -vf "select='not(mod(n\,$STEP))',scale=$W:$H,tile=$TILE" -frames:v 1 "$OUT"
echo "$OUT"

#!/bin/bash
# Full rebuild in the right order, with the calibrated grade.
#   scripts/39_rebuild.sh          - materials + lighting only (fast, ~10 s)
#   scripts/39_rebuild.sh --geo    - field, mesh, cameras, plants, shoreline too (~4 min)
set -e
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
M=blender/Island_Master.blend
GRADE="--sun 11.0 --world 1.15 --elev 52 --azim 55 --exposure -0.40 --view Standard --cloud-cover 0.62 --cloud-strength 1.25"
if [ "$1" = "--geo" ]; then
  # NOT piped into grep: a pipeline takes grep's exit code, so a field build
  # that raised was reported as success and the mesh silently stayed stale.
  python3 scripts/03_macro_blockout.py final > /tmp/field.log 2>&1 || { tail -30 /tmp/field.log; exit 1; }
  grep -E "marching|->" /tmp/field.log || true
  $B -b --python scripts/00_bootstrap.py -- final 2>&1 | grep -E "SAVED|Error"
  $B -b $M --python scripts/19_cameras.py -- --save 2>&1 | grep -E "CAMERAS_DONE|Error"
fi
$B -b $M --python scripts/07_materials.py -- --apply --save 2>&1 | grep -E "MATERIALS_DONE|Error"
if [ "$1" = "--geo" ]; then
  $B -b $M --python scripts/08_vegetation.py -- --samples 900000 --save 2>&1 | grep -E "total instances|Error"
  $B -b $M --python scripts/16_shoreline.py -- --save 2>&1 | grep -E "shoreline rocks|Error"
fi
$B -b $M --python scripts/12_lighting.py -- $GRADE --save 2>&1 | grep -E "WATER|LIGHTING_DONE|Error"
echo REBUILD_DONE

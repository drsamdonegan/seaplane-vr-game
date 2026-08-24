#!/bin/bash
# Rebuild the scene from the current .npz and render the REF_03 hero frame.
#   scripts/hero.sh <tag> [--clay] [--geo]
# --geo also re-runs the field build (slow); omit it when only shaders changed.
set -e
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
M=blender/Island_Master.blend
TAG=$1; shift
CLAY=""; GEO=""
for a in "$@"; do
  [ "$a" = "--clay" ] && CLAY="--clay"
  [ "$a" = "--geo" ] && GEO="1"
done
[ -n "$GEO" ] && python3 scripts/03_macro_blockout.py final 2>&1 | grep -E "marching|->"
$B -b --python scripts/00_bootstrap.py -- final 2>&1 | grep -E "SAVED|Error"
$B -b $M --python scripts/19_cameras.py -- --save 2>&1 | grep -E "CAMERAS_DONE|Error"
$B -b $M --python scripts/07_materials.py -- --apply --save 2>&1 | grep -E "MATERIALS_DONE|Error"
$B -b $M --python scripts/08_vegetation.py -- --samples 900000 --save 2>&1 | grep -E "total instances|VEGETATION_DONE|Error"
$B -b $M --python scripts/16_shoreline.py -- --save 2>&1 | grep -E "shoreline rocks|SHORELINE_DONE|Error"
$B -b $M --python scripts/12_lighting.py -- --sun 7.0 --world 1.70 --elev 52 --azim -40 \
   --exposure -0.05 --view Standard --cloud-cover 0.40 --cloud-strength 1.6 --save 2>&1 | grep -E "LIGHTING_DONE|Error"
$B -b $M --python scripts/21_cliff_iter.py -- --out renders/iterations/$TAG --samples 48 $CLAY 2>&1 | grep -E "CLIFF_ITER_DONE|Error"

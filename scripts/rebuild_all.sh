#!/bin/bash
# Full deterministic rebuild.
# Order matters: lighting/water runs LAST because it owns MAT_Water_Preview and the
# depth-graded water surface, which an earlier materials pass would overwrite.
set -e
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
M=blender/Island_Master.blend
Q=${1:-working}
echo "=== geometry ($Q) ==="
python3 scripts/03_macro_blockout.py "$Q" | grep -E "marching|->"
echo "=== scene ==="
$B -b --python scripts/00_bootstrap.py -- "$Q" 2>&1 | grep -E "island:|seabed:|SAVED"
echo "=== materials ==="
$B -b $M --python scripts/07_materials.py -- --apply --save 2>&1 | grep -E "applied|MATERIALS_DONE"
echo "=== vegetation ==="
$B -b $M --python scripts/08_vegetation.py -- --samples 900000 --save --export 2>&1 | grep -E "total instances|VEGETATION_DONE"
echo "=== shoreline rocks ==="
$B -b $M --python scripts/16_shoreline.py -- --save --export 2>&1 | grep -E "shoreline rocks|SHORELINE_DONE"
echo "=== lighting + water ==="
$B -b $M --python scripts/12_lighting.py -- "${@:2}" --save 2>&1 | grep -E "WATER|LIGHTING"
echo "=== dimensions ==="
python3 scripts/06_dimensions.py | grep -E "Island width|Island depth|Highest"

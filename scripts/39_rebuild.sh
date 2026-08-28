#!/bin/bash
# Full rebuild in the right order, with the calibrated grade.
#   scripts/39_rebuild.sh          - materials + lighting only (fast, ~10 s)
#   scripts/39_rebuild.sh --assemble - rebuild both .blend files from existing NPZs
#   scripts/39_rebuild.sh --geo    - regenerate fields, then assemble both .blend files
set -e
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
M=blender/Island_Master.blend
GRADE="--sun 11.0 --world 1.15 --elev 52 --azim 290 --exposure -0.40 --view Standard --cloud-cover 0.50 --cloud-strength 1.25"

# Capture each stage before filtering its output. Piping Blender through grep hides
# Blender's exit status, which can leave a stale master file looking like a successful
# rebuild. Every stage now has to exit cleanly and print its explicit success marker.
ISLAND_REBUILD_LOG_DIR="${TMPDIR:-/tmp}/seaplane_island_rebuild"
mkdir -p "$ISLAND_REBUILD_LOG_DIR"

run_stage() {
  island_stage="$1"
  island_success_pattern="$2"
  shift 2
  island_log="$ISLAND_REBUILD_LOG_DIR/${island_stage}.log"
  if ! "$@" >"$island_log" 2>&1; then
    echo "REBUILD_FAILED: $island_stage"
    tail -50 "$island_log"
    return 1
  fi
  if ! grep -E "$island_success_pattern" "$island_log"; then
    echo "REBUILD_FAILED: $island_stage did not emit its success marker"
    tail -50 "$island_log"
    return 1
  fi
}

ASSEMBLE=0
if [ "$1" = "--geo" ] || [ "$1" = "--assemble" ]; then
  ASSEMBLE=1
fi

if [ "$1" = "--geo" ]; then
  run_stage field "^FIELD_BUILD_DONE final" python3 scripts/03_macro_blockout.py final
fi
if [ "$ASSEMBLE" = "1" ]; then
  run_stage bootstrap "^BOOTSTRAP_DONE final" "$B" -b --python-exit-code 1 --python scripts/00_bootstrap.py -- final
  run_stage cameras "CAMERAS_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/19_cameras.py -- --save
fi
run_stage materials "MATERIALS_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/07_materials.py -- --apply --save
if [ "$ASSEMBLE" = "1" ]; then
  run_stage vegetation "VEGETATION_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/08_vegetation.py -- --samples 900000 --save
  run_stage shoreline "SHORELINE_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/16_shoreline.py -- --save
  run_stage lagoon_props "LAGOON_PROPS_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/17_lagoon_props.py -- --save
fi
run_stage lighting "LIGHTING_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/12_lighting.py -- $GRADE --save
if [ "$ASSEMBLE" = "1" ]; then
  run_stage split_variants "VARIANTS_SPLIT_DONE" "$B" -b "$M" --python-exit-code 1 --python scripts/20_split_camera_variants.py
  run_stage vegetation_t3 "VEGETATION_DONE" "$B" -b blender/Island_T3.blend --python-exit-code 1 --python scripts/08_vegetation.py -- --samples 900000 --variant t3 --save
  # vegetation_t3 rebuilds 08_VEGETATION_SOURCE, which also owns the source
  # meshes referenced by GN_ShoreRocks.  Recreate the shoreline after that clear
  # so the T3 file never saves dangling Object Info targets.
  run_stage shoreline_t3 "SHORELINE_DONE" "$B" -b blender/Island_T3.blend --python-exit-code 1 --python scripts/16_shoreline.py -- --variant t3 --save
  run_stage lighting_t3 "LIGHTING_DONE" "$B" -b blender/Island_T3.blend --python-exit-code 1 --python scripts/12_lighting.py -- $GRADE --variant t3 --save
elif [ -f blender/Island_T3.blend ]; then
  # Shader-only iterations must update the disk-backed T3 variant too.
  run_stage materials_t3 "MATERIALS_DONE" "$B" -b blender/Island_T3.blend --python-exit-code 1 --python scripts/07_materials.py -- --apply --variant t3 --save
  run_stage lighting_t3 "LIGHTING_DONE" "$B" -b blender/Island_T3.blend --python-exit-code 1 --python scripts/12_lighting.py -- $GRADE --variant t3 --save
fi
echo REBUILD_DONE

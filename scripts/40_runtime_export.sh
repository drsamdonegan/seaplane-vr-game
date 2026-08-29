#!/bin/bash
# Build one authoritative base-world artifact bundle for Unreal.
#
# Usage:
#   scripts/40_runtime_export.sh            # assemble from current final NPZs
#   scripts/40_runtime_export.sh --geo      # regenerate final NPZs first
#   scripts/40_runtime_export.sh --no-usd   # omit optional USD cross-check
#   scripts/40_runtime_export.sh --validate-only artifacts/island/<build-id>
set -euo pipefail

cd "$(dirname "$0")/.."

BLENDER_BIN="${SEAPLANE_BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
PYTHON_BIN="${SEAPLANE_PYTHON_BIN:-python3}"
QUALITY=final
QUERY_RATIO=0.10
VEHICLE_RATIO=0.015
REBUILD_GEO=0
NO_USD=0
VALIDATE_ONLY=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --geo) REBUILD_GEO=1 ;;
    --no-usd) NO_USD=1 ;;
    --query-decimate)
      shift
      QUERY_RATIO="${1:?--query-decimate requires a value}"
      ;;
    --vehicle-decimate)
      shift
      VEHICLE_RATIO="${1:?--vehicle-decimate requires a value}"
      ;;
    --validate-only)
      shift
      VALIDATE_ONLY="${1:?--validate-only requires an artifact directory}"
      ;;
    -h|--help)
      sed -n '2,10p' "$0"
      exit 0
      ;;
    *)
      echo "RUNTIME_EXPORT_ERROR: unknown argument: $1" >&2
      exit 2
      ;;
  esac
  shift
done

# Windows commonly exposes a non-functional Microsoft Store `python3` alias.
# Validate the requested interpreter up front and fall back to `python` when it
# is a real Python executable, so long exports never fail after doing work.
if ! "$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' \
    >/dev/null 2>&1; then
  if python -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' \
      >/dev/null 2>&1; then
    PYTHON_BIN=python
  else
    echo "RUNTIME_EXPORT_ERROR: Python 3.10+ not found; set SEAPLANE_PYTHON_BIN" >&2
    exit 1
  fi
fi

if [ -n "$VALIDATE_ONLY" ]; then
  "$PYTHON_BIN" scripts/validate_runtime_bundle.py "$VALIDATE_ONLY"
  exit $?
fi

if [ ! -x "$BLENDER_BIN" ]; then
  echo "RUNTIME_EXPORT_ERROR: Blender executable not found: $BLENDER_BIN" >&2
  exit 1
fi
if [ ! -f assets/source/Seaplane_Source.glb ]; then
  echo "RUNTIME_EXPORT_ERROR: assets/source/Seaplane_Source.glb is missing" >&2
  exit 1
fi

# The ID is owned by canonical scripts/NPZ/assets, not Blender's generated master
# container (which rewrites save metadata on an equivalent assembly).
BUILD_ID="$("$PYTHON_BIN" scripts/runtime_bundle.py build-id \
  --quality "$QUALITY" --query-ratio "$QUERY_RATIO" --vehicle-ratio "$VEHICLE_RATIO")"
ARTIFACT_DIR="artifacts/island/$BUILD_ID"
if [ -e "$ARTIFACT_DIR" ]; then
  if "$PYTHON_BIN" scripts/validate_runtime_bundle.py "$ARTIFACT_DIR" >/dev/null 2>&1; then
    echo "RUNTIME_EXPORT_ALREADY_VALID $BUILD_ID"
    exit 0
  fi
  echo "RUNTIME_EXPORT_ERROR: refusing to overwrite incomplete artifact: $ARTIFACT_DIR" >&2
  exit 1
fi

RUNTIME_LOG_DIR="$(mktemp -d "${TMPDIR:-/tmp}/seaplane_runtime_export.XXXXXX")"
trap 'echo "Runtime stage logs: $RUNTIME_LOG_DIR"' EXIT

run_stage() {
  runtime_stage="$1"
  runtime_success_pattern="$2"
  shift 2
  runtime_log="$RUNTIME_LOG_DIR/${runtime_stage}.log"
  if ! "$@" >"$runtime_log" 2>&1; then
    echo "RUNTIME_EXPORT_FAILED: $runtime_stage" >&2
    tail -80 "$runtime_log" >&2
    return 1
  fi
  if ! grep -E "$runtime_success_pattern" "$runtime_log"; then
    echo "RUNTIME_EXPORT_FAILED: $runtime_stage did not emit its success marker" >&2
    tail -80 "$runtime_log" >&2
    return 1
  fi
}

if [ "$REBUILD_GEO" = "1" ]; then
  run_stage field '^FIELD_BUILD_DONE final' "$PYTHON_BIN" scripts/03_macro_blockout.py final
fi

run_stage bootstrap '^BOOTSTRAP_DONE final base-only' \
  "$BLENDER_BIN" -b --python-exit-code 1 --python scripts/00_bootstrap.py -- final --base-only
run_stage cameras 'CAMERAS_DONE' \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/19_cameras.py -- --save
run_stage materials 'MATERIALS_DONE' \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/07_materials.py -- --apply --save
run_stage vegetation 'VEGETATION_DONE' \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/08_vegetation.py -- --samples 900000 --runtime --export --save
run_stage shoreline '^SHORELINE_DONE' \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/16_shoreline.py -- --export --save
run_stage lagoon_props '^LAGOON_PROPS_DONE' \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/17_lagoon_props.py -- --save
run_stage lighting '^LIGHTING_DONE' \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/12_lighting.py -- --sun 11.0 --world 1.15 --elev 52 --azim 290 \
  --exposure -0.40 --view Standard --cloud-cover 0.50 --cloud-strength 1.25 --save

mkdir -p "$ARTIFACT_DIR/logs"
cp "$RUNTIME_LOG_DIR"/*.log "$ARTIFACT_DIR/logs/"

EXPORT_ARGS=(
  --quality "$QUALITY"
  --build-id "$BUILD_ID"
  --artifact-dir "$ARTIFACT_DIR"
  --query-decimate "$QUERY_RATIO"
  --vehicle-decimate "$VEHICLE_RATIO"
)
if [ "$NO_USD" = "1" ]; then
  EXPORT_ARGS+=(--no-usd)
fi

run_stage unreal_export "^RUNTIME_EXPORT_DONE $BUILD_ID" \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/10_unreal_export.py -- "${EXPORT_ARGS[@]}"
cp "$RUNTIME_LOG_DIR/unreal_export.log" "$ARTIFACT_DIR/logs/"

run_stage runtime_views "^RUNTIME_VIEWS_DONE $BUILD_ID 6" \
  "$BLENDER_BIN" -b blender/Island_Master.blend --python-exit-code 1 \
  --python scripts/41_runtime_views.py -- --artifact-dir "$ARTIFACT_DIR" \
  --build-id "$BUILD_ID" --scale 0.22 --samples 16
cp "$RUNTIME_LOG_DIR/runtime_views.log" "$ARTIFACT_DIR/logs/"
run_stage contact_sheet "^RUNTIME_CONTACT_SHEET_DONE $BUILD_ID" \
  "$PYTHON_BIN" scripts/42_runtime_contact_sheet.py --artifact-dir "$ARTIFACT_DIR" \
  --build-id "$BUILD_ID"
cp "$RUNTIME_LOG_DIR/contact_sheet.log" "$ARTIFACT_DIR/logs/"

run_stage quality "^QUALITY_DONE $BUILD_ID" \
  "$BLENDER_BIN" -b blender/Island_Export.blend --python-exit-code 1 \
  --python scripts/15_quality.py -- --quality "$QUALITY" --build-id "$BUILD_ID" \
  --output-dir "$ARTIFACT_DIR"
cp "$RUNTIME_LOG_DIR/quality.log" "$ARTIFACT_DIR/logs/"

run_stage finalize "^BUNDLE_FINALIZED $BUILD_ID" \
  "$PYTHON_BIN" scripts/runtime_bundle.py finalize --artifact-dir "$ARTIFACT_DIR"
cp "$RUNTIME_LOG_DIR/finalize.log" "$ARTIFACT_DIR/logs/"

# Finalization hashed the pre-finalize logs; refresh once with all logs present.
run_stage refinalize "^BUNDLE_FINALIZED $BUILD_ID" \
  "$PYTHON_BIN" scripts/runtime_bundle.py finalize --artifact-dir "$ARTIFACT_DIR"
run_stage validate "^RUNTIME_BUNDLE_VALID $BUILD_ID" \
  "$PYTHON_BIN" scripts/validate_runtime_bundle.py "$ARTIFACT_DIR"

echo "RUNTIME_BUNDLE_DONE $BUILD_ID $ARTIFACT_DIR"

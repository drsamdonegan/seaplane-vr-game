#!/usr/bin/env bash
# Shared config for the Unreal art-matching harness.
#
# MSYS rewrites /Game/... into C:/Program Files/Git/Game/... -- these two exports stop that.
# Everything handed to Unreal or ffmpeg must be a WINDOWS path (C:/...), never an MSYS
# path (/c/...), because those are native Windows binaries.
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL='*'

_win() { cygpath -m "$1" 2>/dev/null || echo "$1"; }

export SEAPLANE_UE="${SEAPLANE_UE:-C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe}"
export SEAPLANE_PROJ="${SEAPLANE_PROJ:-C:/Users/User/Desktop/seaplane-vr-game/unreal/SeaplaneVR/SeaplaneVR.uproject}"

_here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SEAPLANE_ART_DIR="${SEAPLANE_ART_DIR:-$(_win "$_here")}"
export SEAPLANE_OUT="${SEAPLANE_OUT:-$SEAPLANE_ART_DIR/out}"
export SEAPLANE_REPO="${SEAPLANE_REPO:-$(_win "$(cd "$_here/../.." && pwd)")}"
mkdir -p "$SEAPLANE_OUT"

# ffmpeg: any static build works. imageio-ffmpeg ships one:
#   python -m pip install --target <dir> imageio-ffmpeg
if [ -z "${SEAPLANE_FFMPEG:-}" ]; then
  for _c in \
    "$SEAPLANE_ART_DIR/bin/ffmpeg.exe" \
    "$(command -v ffmpeg 2>/dev/null)" \
    $(ls -1 "$HOME"/AppData/Local/Temp/claude/*/*/scratchpad/pylibs/imageio_ffmpeg/binaries/ffmpeg-*.exe 2>/dev/null | head -1) \
    $(python -c "import imageio_ffmpeg,sys;sys.stdout.write(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null)
  do
    [ -n "$_c" ] && [ -x "$_c" ] && export SEAPLANE_FFMPEG="$(_win "$_c")" && break
  done
fi

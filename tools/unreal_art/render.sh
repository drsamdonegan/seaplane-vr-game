#!/usr/bin/env bash
# usage: render.sh <SequenceName> <outdir> <resX> <resY> [fps] [PNG|JPG]
# Renders through the real game renderer (-game), so output matches what the
# headset would show: forward shading, MSAA, Nanite/Lumen off, D3D11/SM5.
set -u
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
SEQ="$1"; OUT="$2"; RX="$3"; RY="$4"; FPS="${5:-30}"; FMT="${6:-PNG}"
WOUT=$(cygpath -w "$OUT" 2>/dev/null || echo "$OUT")
rm -rf "$OUT"; mkdir -p "$OUT"
"$SEAPLANE_UE" "$SEAPLANE_PROJ" /Game/SeaplaneVR/Maps/L_Island -game \
  -MovieSceneCaptureType=/Script/MovieSceneCapture.AutomatedLevelSequenceCapture \
  -LevelSequence="/Game/SeaplaneVR/Cinematics/$SEQ.$SEQ" \
  -MovieFolder="$WOUT" -MovieName=f -MovieFormat="$FMT" -MovieFrameRate="$FPS" \
  -MovieQuality=100 -MovieCinematicMode=yes -MovieWarmUpFrames=90 \
  -NoLoadingScreen -NoScreenMessages -NoTextureStreaming -Unattended \
  -ResX="$RX" -ResY="$RY" -ForceRes -windowed -NoVSync -nosplash -nopause -stdout \
  > "$SEAPLANE_OUT/capture.log" 2>&1
echo "exit=$? frames=$(ls "$OUT" | wc -l)"

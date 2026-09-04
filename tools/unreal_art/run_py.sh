#!/usr/bin/env bash
# usage: run_py.sh <script.py>          -- run a python script inside the editor
# The editor resolves -ExecutePythonScript relative to its own binary directory,
# so the path is absolutised here.
set -u
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
SCRIPT="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
SCRIPT="$(cygpath -w "$SCRIPT" 2>/dev/null || echo "$SCRIPT")"
"$SEAPLANE_UE" "$SEAPLANE_PROJ" -ExecutePythonScript="$SCRIPT" \
  -unattended -nosplash -nopause -stdout > "$SEAPLANE_OUT/editor.log" 2>&1
echo "exit=$?"
grep -aE "LogPython: Error" "$SEAPLANE_OUT/editor.log" | head -8

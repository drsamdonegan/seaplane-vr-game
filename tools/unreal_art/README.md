# Unreal art-matching harness

Tooling used to drive `L_Island` toward the target art in `references/art_target/`.
The goal prompt and all the hard-won engine gotchas live in `docs/ART_MATCH_GOAL.md` —
read that first.

Quick start:

```bash
source tools/unreal_art/env.sh          # paths + MSYS path-mangling guards (required)
bash tools/unreal_art/render.sh LS_Compare "$SEAPLANE_OUT/cmp" 960 540
python tools/unreal_art/cmp_stats.py "$SEAPLANE_OUT" references/art_target
```

Override `SEAPLANE_UE`, `SEAPLANE_PROJ` or `SEAPLANE_ART_DIR` if your paths differ.
Rendering goes through the real game renderer (`-game`), so output reflects the
project's actual VR settings rather than an offline path.

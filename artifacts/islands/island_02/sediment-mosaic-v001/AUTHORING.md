# Sediment mosaic / AAA-37

This destination-only material pass builds over verified c3efb8eb WeatheredStones01.
The source remains weathered-stones-v001/DriftwoodCove_WeatheredStones01.blend;
separate TwigContinuity tree derivatives remain authoritative. No Blender edits/imports.

Through serial official Unreal MCP, native-pilot.py inspects the saved593actor world
and the two Pattern03 parents. prepare.py copies parents and instances, changes one
world-space sediment-weight custom node per parent, verifies all other graph fields,
compiles and explicitly saves. config.json is the retained Sediment03 source of truth.
Do not rerun make-config.py over it: that script records only the initial Sediment01.
Sediment01 and02 configs/proofs and packages are retained unassigned trials.

Sediment03 mixes broad deposits with smaller fragmented gravel patterns. Existing
sand, gravel albedo and normals all use the same weight. Original depth/slope fade,
dry surfaces, steep rock, deep seabed and all instance parameters remain unchanged.
The only scene change is three terrain material overrides (two shared instances).

Dispatch prefix ART_ROCK_PATCH_SEDIMENT_MOSAIC1_; internal selection key Pattern03
means the NEW mapping in prepared3.json, NOT the original Pattern03 materials.
INSPECT -> PREPARE3 -> SELECT_PATTERN3 -> VIEW_SHORE/BEACH/BROAD -> SCOPE_PROOF.
Only after visual improvement: SAVE -> CLOSE -> confirm owner exited -> fresh editor
LOAD_SAVED -> CLOSE -> confirm owner exited -> build/review/select verified package.
Never overlap Unreal calls. Helpers are loaded from bytes; no new UFUNCTION or C++.

motion.py/capture-motion.py record a finite native camera move, restoring scene/camera
and settings. Sparse viewed samples are not whole-sequence or player/stereo approval.
prepare-delivery.py is one-shot creation of controls/baseline; do not rerun over outputs.
prepare-runtime.py/capture-runtime.ps1 collect actual packaged camera and600-frame CSVs.
verify-cook.py explicitly binds both copied parents as well as scene dependencies.
reverify-package.py verifies complete current source/cook/archive before select-build.py.
Retain the prior working archive. Restore only owned generated build logs from backups.

Open visual issues: jagged rock-base sediment join visible at very low close range,
some dark isolated stones, arch reflection band, fine foliage/LOD artifacts and prior
close-foliage mono GPU cost above11.11ms. This pass is progress, not full AAA approval.

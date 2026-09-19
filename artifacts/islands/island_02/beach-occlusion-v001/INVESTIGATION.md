# AAA41 beach grounding investigation

Previous AAA40 classified retained art PROGRESS; NI-AAA remains ACTIVE.
Starting HEAD109ef9034d0a61f7666126e0ed58cfb80c371df9. Current production is BeachStones01
over TreeBreeze02/Sediment03/WeatheredStones01. Map91eea404...;
master shore-contact-v002/DriftwoodCove_BeachStones01.blend SHA2669dafe... .
Read its saved-manifest for full hashes and18current tree derivatives.
Current launchers: new-island-beach-stones-2/archive/Windows.

System C: was full on resume.31completed new-island build receipt directories(217files)
were copied to D:/SeaplaneVR-Authoring/new-island/build-receipts, hashed before removal
of the identical owned originals, then original paths recreated as junctions and hashed
again. No directory contained child directories; all native build receipts showed PASS,
and no GPU owner was active. Exact source/target/file records: receipt-relocation.json.
76.9MB freed; no asset, source, archive or existing receipt content changed.

Sole live editor25388, controlaaa41-beach-occlusion-native-1. Fresh INSPECT pending.
Host route ART_ROCK_PATCH_BEACH_OCCLUSION1_. Asset mutations not started.
Renderer config uses forward shading and explicitly disables ambient occlusion.
Current beach pebble material has scanned triplanar colour/normal, roughness.86,
specular.22; no explicit AO output in its authoring recipe. Need native evidence.
Compare fresh beach/overhead/back-to-water views and inspect current material graphs.
Potential next approach: source-derived local contact occlusion for the beach only,
using actual stone geometry/positions; preserve accepted cliff geometry AND materials,
current trees/wind, water/depth, home and navigation. This is not yet authored or accepted.
GrassCoverage01 already corrected alpha fringes/coverage and split283beachclumps;
do not repeat its tiny mask-gain controls. Original and compact reference photo6 viewed.

Fresh editor25388 matched all593actors and inspected10groups/6materials. Current grass
and pebble materials have no AO output; contact blend likewise, sand has preexisting
material AO but no real stone-contact map. Fresh overhead/back/contact frames actually
viewed in aaa41-original-*-1. Editor closed and actual exit verified.
Blender19988 inspected current master;4dry prototypes/1855poses exact. Temporary beach
receiver extracts5890triangles/3390vertices from actual source within local[-46,206]..
[44,252]m. OPTIX RTX3070 available. First bake setup stopped BEFORE any render because
5m downward validation ray hit an unrelated cliff lip above stone00046(ground2.263m,
lip3.127m). Read-only diagnosis found exactly one discrepancy and no terrain modifiers.
Corrected validation starts just above each stone's actual highest vertex, measuring
the receiving sand beneath it. Same0.2mm tolerance and all1855checks remain; no geometry
changed. bake_from_contact reloads verified master to discard only this owned partial
bake scene. Next inspect the resulting actual AO bake before native material assignment.

## Rejected OptiX result / CUDA retry history
Contact-origin validation now matches all1855receiver heights exactly(0error).
OptiX returned a nominal successful bake and saved BeachContactOcclusion01.blend/PNG,
but the native stdout reports OPTIX_ERROR_INTERNAL_COMPILER_ERROR, missing
optix.ptx.copysign.f32. Its mostly binary black/white atlas is INVALID. No native import.
The original claimed manifest is preserved as rejected-optix-manifest.json, explicitly
marked REJECTED_OPTIX_KERNEL_FAILURE. Current source-manifest is NO_VALID_BAKE_YET until
the next bake proves success. Do not use01 even though the earlier MCP receipt says BAKED.
Blender19988 remains sole owner. bake_cuda is running via source-client.py, shellsession4146.
It reopens verified BeachStones01, creates the same exact receiver/stones, and uses CUDA
for independent02assets. Added FINISHED plus graded-pixel/level checks reject failed images.
Poll this same live process/session; inspect stdout and actual texture before any import.
Current production master/map/package and all seven unrelated edits remain unchanged.

## CUDA02 successful; native preview next
The above active-bake notes are historical. CUDA02 finished successfully: 1855 receiver
heights exact, 64919 intermediate pixels/245 levels, mean AO .9950935. Actual atlas viewed;
small local contact bands agree with the stones, clear walking route remains white.
source-manifest.json now owns valid BeachContactOcclusion02.blend (f8923274...) and
T_BeachContactOcclusion02.png (27f2414a...). Blender19988 clean-closed, actual exit verified.
This isolated bake scene is supplementary; BeachStones01 remains the full master.
Fresh native control aaa41-beach-occlusion-native-2 starts next for guarded preview.

Native18228 inspected current593actors exactly. PREPARE1 stopped before mutation because
N.sha needs Path, corrected. PREPARE2 imported/saved the valid02texture but stopped at
TextureSample input name Coordinates (actual native pin is UVs). Inspected partial graph
in aaa41-prepare-diag-1, removed only that new unassigned material via MCP, kept texture.
PREPARE3 uses UVs and is synchronously compiling in official MCP call (cell11394).
No assignment/map change yet. Do not overlap or retry an active operation.
check-source.py passed:199protectedfiles, fullmaster/18tree derivatives exact; all1855
stone centres are occluded at correctly oriented UVs, mean.01897 vs wrongflip.97950.

PREPARE3 is rejected: passive read of native ShaderCompileWorker output (432bytes,
worker-observation.bin) proves X4510 maximum ps_5_0 sampler register index16 exceeded.
Repeated failed permutations kept the game-thread MCP call busy >17minutes. First
sand parent uses10asset samplers; contact parent already uses shared-wrap samplers.
No material/map assignment; only02texture was saved. Abort only owned18228editor and
its6944worker after verifying unchanged production map/process provenance; fresh retry
will use shared-wrap sampling in the copied sand graph and explicit saturated UVs.
Original materials and their texture settings remain protected. Do not repeat sampler
exhaustion or infer compile success from a nominal tool return.
Five completed successful runtime receipt directories additionally relocated to D:
with all hashes and original paths exact; runtime-receipt-relocation.json. C146.5MBfree.

## Valid preview / current8032
Fresh8032 inspected593actors and original texture settings. PREPARE4 compiles both sand
parents with zero errors; existing sand wrap/default textures now share wrap sampler
in the COPY, AO uses shared-clamp. Contact parent already had shared-wrap. Original
graphs/parameters/outputs exact except appended base-color factor and declared sampler
routing. Assignment scope initially omitted override_materials from expected observer;
fixed it and reconciled exact three overrides, no extra world change.
Actual candidate-contact2/beach1 viewed: contact subtle, bright stone undersides still
weak. Added one copied dry-stone material: .65..1 ground-facing diffuse factor, upper
faces unchanged. This is artistic hemisphere shading, not another physical AO bake.
All four1855stone groups use it; final scope7overrides only across593actors.
Grounded contact/back/overhead/beach1 images viewed, restrained grounding improvement;
wide pale beach preserved. No structural join/water artifact fix or finalAAA claim.
Current8032 UNSAVED preview, timing aaa41-grounded-abab-1 active/then motion review.
Full source stillBeachStones01 plus supplementaryCUDA02 bake; current packageAAA40.

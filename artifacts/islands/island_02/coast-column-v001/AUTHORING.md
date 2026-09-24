# Integrated measured coast — AAA72

**AAA72 — integrated coastal working scene saved; playable remains AAA66.**
Previous c3407601 was PROGRESS. Exact shelf03 geometry reused; no Blender or cliff edit.
A1024-square bathymetry map combines native-verified shelf03 triangles with the
production bed atlas:113,412raw pixels change.47,446lagoon-core and13,300central-passage
pixels remain exact in raw AND filtered depth. This is data preservation, not gameplay.
AtlasShelf03 only replaces the texture and leaves the visible band. ColumnShelf03 also
uses actual vertical column depth outside the lagoon instead of a6-18m artificial
transition to45m. It reduces the broad cyan band but loses rock visibility at oblique
angles. RayColumn03 keeps nearer scene-hit depth: more visible rock, but exposes a
large angular underwater skirt. None establishes final coast/refraction acceptance.
ColumnShelf03 is saved as a PROVISIONAL integrated working revision with shelf03 and
shelf shadows enabled, not accepted as a final visual solution. Its tradeoff remains open.
Working map: /Game/SeaplaneVR/Islands/Island02/CoastColumn_V1Trial/L_Island02CoastIntegration01
SHA c458463c14b23cfd60d5670134e7aaf4f7d4692188fe643b1d0b28cb1a20ef6c;595actors.
Original594actors match except the declared water binding; one shelf actor is added.
Actual close inspection locates the bright patch on the shelf near local[66.45,56.20,-3.05]m.
Native complex trace hits it at world[242687.841,312508.630,-305.005]cm; its normal faces
the sun (dot.536), and the1000m sun ray is unobstructed. Enabling shelf shadows leaves
the patch. This supports a naturally lit cap; do not blindly resculpt it to hide the light.
Collision rays are not a complete shadow-map or shader-radiance proof.
15stills viewed, including1transient missing-water frame and its warmed replacement.
59native approach frames retained; only005/029/056viewed. Lagoon remains turquoise.
ABAB600frames each, identical visible03/shadows: ClearShelf04/ColumnShelf03 twice.
GPU medians10.707/10.718/10.869/10.572ms;p9511.262/12.124/11.973/10.953ms.
No consistent cost increase established at that mono camera; no VR90/speedup claim.
All3new water materials compile without reported errors. Existing Unreal
CustomDepthWorldUnits debug shader fails during screenshots; log retained. Motion
client session-cleanup202 follows successful restore; subsequent native calls succeeded.
Native7848 saved/reopened the working world;12600 fresh-verified the full595actor scene
and8packages (3material pairs,texture,map). Production restored, both owners closed.
487unique protected files/506pin rows,31external files and2launch selectors exact.
Both launchers remainAAA66 new-island-canopy-1;18.5m/82board jetty preserved.
**Next:** use this saved working scene for the next integrated beach/canopy art review
against references at walking/waterline height. Keep the coast's oblique clarity/skirt
issue NI-V56-BED-01 open and compare ColumnShelf03 with retained ClearShelf04 before
any production promotion. Do not spend another turn repeating full-water darkening or
blind bright-patch resculpting. Improve the full environment, then resolve the remaining
coast tradeoff in that context, verify actual arrival/taxi/escape and package the result.
Read coast-column-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-column/README.md).
NI-V56-CANOPY-01 and full trees/beach/water art remain OPEN. NI-AAA ACTIVE; PROGRESS.

## Reproduction and limits

Official serial Unreal MCP performed imports, shader changes, captures and SaveAs.
Host numerical rasterization follows the existing depth-data pipeline; no asset/scene
mutations used host Unreal or Blender. No source geometry, C++ or Blueprints changed.
The combined atlas is the minimum of old measured depth and rasterized actual shelf03,
filtered with the existing0.75pixel kernel and square-root8-bit depth encoding.
Preservation tests cover a60m core circle and24m centre passage, not every lagoon pixel.
Texture dimensions, addressing, compression, gamma and streaming match the inherited
depth texture. Full recorded material graphs prove only declared texture/code changes.

INSPECT starts from clean production. APPLY reuses03; SELECT_ColumnShelf03 plus
SHELF_SHADOW_ON reconstructs the working candidate. VERIFY_STUDY loads the saved map,
compares its complete recorded world, then restores production. It is intentionally
not an editing opener. Future working-scene edits should use an explicit new helper
that inspects that saved map and produces a versioned successor, preserving rollback.
SAVE_STUDY is one-shot; do not rerun prepare.py or PREPARE/REFINE over saved artifacts.
Source03/source02, all previous materials and the production world are protected.

The bright cap was initially a suspected defect. Close images plus source/light rays
change the next action: preserve the actual cap unless integrated review gives a clear
art reason to alter it. The actual sun path supports illumination, not exhaustive
rendering diagnosis. Cast-shadow true affects only the added shelf and does not fix
the oblique water boundary. RayColumn03 is not the working material because the lower
skirt dominates; ColumnShelf03 is provisional because oblique clarity is reduced.

59moving frames do not imply59frames inspected. Only005/029/056were reviewed.
The measured ABAB changes only water with the same shelf/shadows. It does not measure
the shelf's marginal shadow cost or packaged/headset performance. No new played
arrival, seaplane clearance, collision route, physical headset or final user approval.
No current playable package/launcher change. Accepted cliffs and half-length rickety
jetty remain exact. Complete trees/beach/water integration is still required.

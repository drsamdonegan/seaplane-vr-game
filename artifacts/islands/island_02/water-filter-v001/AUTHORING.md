# CrestWaves — local lagoon ripple refinement

AAA-27, 2026-09-19, parent f39400ec86ba46d676760f2ff10cf126b4d01792.
NI-D09 accepts the cliffs and asks for beautiful trees, beach and water. NI-AAA stays ACTIVE.

The retained change is confined to Custom14's destination wavelet block in a copy of
M_WaterLookIntegration01. Six crossing, smoothly warped wave packets replace four
isotropic noise-gradient layers. Wavelengths are 190,137,91,64,43,29cm; each retains
the existing derivative filter and spatial packet modulation. This is a shading-normal
change; physical water height, WPO, depth, buoyancy, foam and collision do not change.
The existing 240–320m destination fade and the complete home-water formula remain.

Native assets: WaterFilter_V1Trial/M_CrestWaves and MI_CrestWaves. Only MI_CrestWaves
is bound to GEN_Sea. The other nine material/instance pairs are unassigned controls.
No C++, Blueprint, Blender geometry, canopy, beach, accepted cliff or lighting edits.
No new reflection capture: the original TextureObject still references Reflection08.

## Review and rejected trials

Later compact reference6 and current saved bowl/canopy views were reviewed. Same-camera
bowl, arch and shelf captures plus samples3/21/40 from two moving editor sequences were
inspected. The retained wave packets break long straight reflection strokes into more
curved crossing crests. This is a modest surface improvement, not final AAA water.
The distant smooth arch band remains. Original41 and candidate42 native motion frames
are retained at their actual sample times; this is sparse monoscopic editor-camera
evidence, not played arrival, full-rate flicker or headset acceptance.

Reflection-only and no-manual-reflection controls each still show a boundary beneath
the arch. Roughness-squared/footprint cube filtering softens highlights but does not
remove it. ColumnNormals02 changes ripple/shore depth inputs; ColumnOptics caps the
optical ray; StableOptics also uses atlas column depth and reroutes volume/opacity
fields. StableNoManual confirms a boundary persists without manual cube reflection.
NoManual still retains the original lit material and its masked built-in specular
contribution; it is not an optics-only control. These are not proof of one root cause. Reject them rather than changing shared optics
without a visible win. WaterContrast's reduced local emission provides insufficient
benefit; WaveDetail's smaller two-packet trial is superseded by CrestWaves.
Do not repeat these controls as new work without a distinct hypothesis.

The first ColumnNormals construction failed on an unsupported Python struct keyword.
Its unassigned partial asset was removed through MCP. ColumnNormals02 uses explicit
CustomInput property assignment and compiled successfully. All ten completed parents
returned empty material compile-error arrays. No claim of a warning-free engine log.

## Preservation and validation

Serial official Unreal MCP via ART_ROCK_PATCH_WATER_FILTER1_* authors all assets.
native-pilot.py and prepared graph receipts reproduce every trial. scope-proof.py
checks all593 observed actors and instances, allowing only the sea material binding;
the normalized material graph differs only in Custom14's local code block. Texture
objects, normal-space transform and all scalar/vector/texture instance values are
explicitly compared. The graph observer is not claimed to enumerate every UObject field.

Original-home-1 had incomplete texture streaming and is excluded from the home result.
Settled original-home-2 and crestwaves-home-1 show matching aircraft/tree appearance.
Water phases differ. No claim of animated-water pixel identity.

Fixed-camera native ABAB: 600frames each, GPU medians11.7404/11.6843/11.68005/11.70995ms.
Paired total changes -.05610/+.02990ms give no consistent large increase in this view.
Last-phase named GPU subpass counters include zeros and must not be read as zero cost.
No90Hz stereo acceptance is implied. Callbacks restored camera, preview and settings.

Save PID17712; fresh editor3400 verifies persistence, then closes. Map5d4f6410...,
BuiltData148e438f... unchanged. See saved-manifest.json for complete hashes. Master
ReefShelf01 source f3b42177... and separate CrownLOD source70cb1024... remain unchanged.

Package attempt1 was refused before launch because the editor was still exiting.
Its failed receipt is preserved. Attempt2 owns the actual new archive. Do not select
it before package-reverified.json, native cook dependencies, packaged camera/startup
and metrics receipts pass. Both launchers retain ReefShelf01 until that point.

Next art focus after delivery: canopy leaf-card lighting/edge noise in current aerial
and waterline views, then an integrated close beach/jetty/camp review. Preserve the
accepted cliffs and the full flight/taxi route. The arch reflection remains OPEN;
small ripple or colour changes are not its resolution.

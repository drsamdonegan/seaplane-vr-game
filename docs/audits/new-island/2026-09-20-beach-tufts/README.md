# BeachTufts02 — AAA43 retained art progress

The 283 existing beach tufts have fuller low growth, retaining the original tallest
blades and the open beach composition. Each scanned clump gains two shorter rotated
copies: 118 degrees / XY .82 / height .86 and 239 degrees / XY .72 / height .70.
The original vertices, UVs and height range remain exact. All four whole-blade LODs
are retained for five variants; triangle counts triple. LOD0 counts are
2,142 / 5,280 / 3,645 / 7,467 / 4,992. Authored normals use inverse-transpose transforms.

Only five beach mesh bindings change across 593 actors. All instance poses, materials,
collision and all other observed world fields remain exact, including delivered Guns.
The 4,606 upper-island grass placements, 1,162 plants/current wind, 1,855 dry stones,
599 submerged stones, beach contact AO, accepted cliffs AND materials, jetty/home,
physical water/depth and navigation are preserved. No C++ or Blueprint edits this pass.
205 protected files and all 31 unrelated combat/earlier dirty files match their baselines.

## Source authority and native persistence

Supplementary prototype source: beach-tufts-v002/BeachTufts02.blend,
SHA256 747b3c14e1c66e60952df0a6b257a00fed815c744f7697daad784057a6d54bc3.
It derives from the existing CC0-1.0 PolyHaven grass_medium_02 scan and ShoreGrass.blend,
SHA256 f8f5fdae1bf61327df60c1c6abc451d23393c91fa16f540c401e0d350938e9b5.
Provenance: artifacts/environment/polyhaven-source/grass_medium_02/provenance.json.
Blender MCP 20628 authored, exported, saved/reopened and closed this source.
The full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA256 2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192; all 18 TwigContinuity tree derivatives remain exact.
Do not overwrite current trees or BeachTufts02 with the older master prototypes.

Unreal MCP 11688 saved; fresh editor 2064 reopened and verified the 593-actor scene,
all five packages and all 20 LOD position/triangle/UV/normal buffers. Maximum position
error 0.000001907 cm; maximum normal difference approximately 0.374 degrees.
31,635 original/added root vertices lie beneath the retained source sand surface;
maximum original gap -0.0148872 m, added gap -0.0170849 m. Roots/collision were not moved.
Saved map SHA256 1d597849a8f1335d3b0940024bf112eef1bc512dce5f855671bd4bc678b32970.
BuiltData SHA256 148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589, unchanged.
Native namespace: /Game/SeaplaneVR/Islands/Island02/BeachTufts_V2Trial.

## Actual review and playable delivery

Close, mid, broad and fresh-editor views inspected. 44 native motion frames captured;
only frames 3, 23 and 40 were actually viewed. Fine seedhead aliasing remains, and the
mid-distance beach is intentionally sparse. This is a modest working improvement,
not final AAA vegetation approval or a claim that all captured frames were reviewed.

Corrected native close ABAB test: four 600-frame phases, GPU medians
7.3125 / 7.11815 / 7.12235 / 7.07460 ms. No measurable increase in these desktop samples;
no claimed speedup. RHI draw/primitive counters were unchanged; that does not establish
a reduction in actual geometry workload. No physical stereo/90 Hz acceptance is claimed.

Current playable archive: D:/SeaplaneVR-Builds/new-island-beach-tufts-1/archive/Windows.
Both existing launchers select it. It includes the previously delivered aerial combat
code/assets; the prior aerial-combat-1 archive remains intact. Combat code is unrelated
uncommitted work and is not included in this art commit. Its 3 combat / 17 Journey tests
remain the separate combat task's evidence; this art pass did not rerun or claim them.
The package built successfully and passed complete source/cook/archive verification
both before and after packaged review. Package receipt SHA256 f287004ab46c9529cefff513a56e4f322d7be29ef5b47305997d858e11c059d1.
Three packaged 1600x900 mono camera PNGs actually inspected, with 600 verified frames
per view: contact_close 3.8308 ms; grass_mid 4.1103 ms; bowl_waterline 8.8628 ms. These stationary diagnostic timings do not establish played or
headset performance. Normal initial player/aircraft/gangway contract passes. Rival
startup reports 24 visual parts and airborne=true; no firing/AI encounter claim here.
All art editor, Blender, runtime and package owners are closed; MCP listeners released.
Only the two generated FileOpenOrder logs were restored to their immediate prebuild
combat-current bytes. No combat source/config/assets were restored to older versions.
239 raw entries and 15 unique actually viewed images retained.

## Rejected attempts and recovery

AAA42's FrozenOriginal, ManualOnly, OpaqueFull, NoSurfaceFog, VarianceRays and
RippleEnergy materials are saved but unassigned. Their real images did not justify
a production water change. The bright arch-shaped reflection includes the manual
cube term; that does not prove all horizontal artifacts share one cause. Keep the
legitimate sky-aperture reflection. See the separate water-radiance audit.

BeachTufts01 widened blades by 1.85 horizontally and preserved heights/UVs/topology,
but increased splay without convincing fullness; rejected and restored. Its earlier
polynomial transform guard found two folded variant-B triangles before source mutation
or saving. All failed/rejected receipts remain; five native 01 meshes stay unassigned.

The first broad ABAB timing run captured four phases, then restoration failed because
SetStaticMesh returns false on a no-op assignment. That run remains FAIL and its timings
are excluded. Explicit MCP recovery restored the exact candidate and performance settings.
The corrected helper checks the current mesh and records original settings. UE5.8 has
no r.GPUStatsEnabled CVar; the helper uses r.GPUCsvStatsEnabled and restored startup value 0.
The subsequent close ABAB passed and restored settings/world cleanly.

The host preservation check initially compared two Unreal Color repr allocation
addresses across editor processes. The corrected comparison ignores only those
addresses in light_color, requires the full RGBA tuples to match exactly, and still
compares every other world field. The two observed repr differences are retained.

## Continue NI-AAA

Start a fresh integrated reference comparison across whole-island aerial, entrance,
waterline, beach and foliage, then choose the largest visible trees/beach/water gap.
Do not repeat rejected water variants or continue polishing grass by default.
Open issues: fine grass-edge aliasing, arch-water reflection appearance, close foliage
cost and coherent reference resemblance in actual play. Preserve accepted cliffs,
current tree geometry/wind, beach grounding, water depth, navigation and delivered combat.
User/played integrated review and specific final VR performance evidence remain open.
The full NI-AAA goal is unfinished. User resumed work after the combat owner released;
the goal API still holds historical blocked status and has no resume operation. Do not
replace the objective or mark it complete on this local revision.
Scoped commit proof: gates/mcp/aaa43-beach-tufts-checkpoint/checkpoint-head-verified.json.

![Beach tufts at player distance](runtime-beach-tufts-review-1-contact_close.png)

![Packaged lagoon](runtime-beach-tufts-review-1-bowl_waterline.png)

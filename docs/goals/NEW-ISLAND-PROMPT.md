# Resume the new island AAA environment

Say: **Continue the new island AAA goal from GAME-STATE.**

Current work: **AAA-42 water-radiance controls prepared, NOT EXECUTED**. Combat task
01a0bbe0-c163-7303-a9e5-5366389fe04c owns the shared Unreal editor/build workflow;
editor18380 now closed; task still preparing shared build after disk-full writes. Do not borrow/close its
editor or race a build. Read water-radiance-v001/AUTHORING.md and GAME-STATE first.
After it releases ownership, reconcile its current HEAD/map changes and launch the
prepared aaa42-water-radiance-native-1; fresh inspection run aaa42-inspect-2. The
native helper requires its own editor PID. No new visual or package result yet.
Third consecutive shared-project dependency; goal marked BLOCKED, not complete.
Resume once the combat task releases the checkout/editor/build. Do not wait on the dead editor PID.

Current delivered checkpoint: **AAA-41 BeachContactAO01**, over BeachStones01,
TreeBreeze02, Sediment03 and the accepted compact island.
Read GAME-STATE and artifacts/islands/island_02/beach-occlusion-v001/AUTHORING.md.
Seven destination material overrides improve dry-stone grounding. Full master remains
BeachStones01; CUDA02 contact-bake scene is supplementary. Current trees, accepted
cliffs AND materials, jetty, water, collision and home exact. Saved/reopened/packaged.
Both launchers select new-island-beach-occlusion-1. AAA41 owners closed at delivery;
the separate combat task subsequently opened its own editor as recorded above.

Next: prioritize the arch-water reflection artifact after reading AAA13/AAA35 failure
history. Use a different diagnosis/correction; do not repeat rejected depth/mip/normal/
specular/fog controls. Thin beachgrass and close foliage cost remain open.
Preserve current complete trees/wind, beach grounding and navigation. No further stone
subdivision/contact bake or repeated foliage/wind setup. NI-AAA remains ACTIVE.

```text
Continue NI-AAA in docs/goals/NEW-ISLAND-AAA-GOAL.md, resuming the single NEW-ISLAND
block at the top of docs/goals/GAME-STATE.md. Read CLAUDE.md and applicable AGENTS.md.

The user accepted the new island and floating barrel jetty as intact on2026-09-13.
The new priority is a cohesive AAA game-quality environment that mirrors all seven
exact images in docs/reference/new-island-2026-09-13/ as closely as possible.
References are NOT TO SCALE: match the limestone forms, wooded rim, clear turquoise
lagoon, intimate beach, weathered jetty and daylight atmosphere, using dimensions
that support the existing aircraft and navigable lagoon.

NI-D08: make the island smaller, the lagoon cosy and enclosed, and its sea entrance
a naturally formed navigable rock arch. The six later references in
docs/reference/new-island-compact-arch-2026-09-13/ govern these relationships. Land offshore
and taxi beneath a real rock roof. Finish this compact landform before placing canopy
authored for the former large island; retain aircraft/jetty size, depth and turning room.

Latest NI-D09 (2026-09-18): the user says the cliffs look great and asks to make the trees,
beach and water beautiful too. Preserve the accepted cliff geometry AND material. Resume
the current saved map in GAME-STATE; do not restart cliff work or the completed bulky-tree
replacement. Use the latest map/source in GAME-STATE. Tree replacement, root integration and the
coastal-ground dressing and restrained camp/weathered jetty are saved working passes.
CoveIntegration01 adds the fuller wooded rim and warm local beach/lagoon light. Its exact
584-actor scene became the production Journey map; current ReefShelf01 has593 actors. Earlier ShoreFinish01 source corrects two
stray rock-material beach faces without changing geometry or normals. ShoreFinish03
material refines wet sand and removes the scalloped beach-slope band. It retains the
BeachProfile02 submerged shelf/depth atlas, WaterPolish02 logic, all plants and accepted
cliffs. Read shore-finish-v001/AUTHORING.md and saved-manifest.json. Blender source:
DriftwoodCove_ShoreFinish01.blend. The preceding ShoreFinish package was verified
after fresh reopen, full source/cook/archive verification and five packaged camera
pairs/CSVs. Previous sources/builds remain. No final visual/headset/played approval.

AAA-13 tested and rejected broad-ripple and filtered-variance roughness materials; no
production art change retained. Additional refraction/capture controls did not resolve
the flat arch band. Its cause remains unproven; do not describe the black lit control as
capture-only isolation. The original584-actor scene,1,162plants, water/capture/light values,
source/map/BuiltData and launcher selections were verified intact in fresh editor23640.
Both editors closed. Read water-reflection-v001/AUTHORING.md and restoration.json.

AAA-14 retained LeafPolish01: three island-specific mask textures preserve mip coverage
at .6665; ten copied materials and38leaf bindings across all21groups/1,162plants.
Original tree geometry, colours/normals, LODs/shadows, roots, cliff, shore, water and lights
remain exact. Read leaf-polish-v001/AUTHORING.md and saved-manifest.json. Previous map
bc3fa4f3..., BuiltData148e438f...; source still ShoreFinish01. Fresh editor17916 verifies
all584actors, extra fields, assets and leaf graphs. At that checkpoint both launchers selected new-island-leaf-polish-2 after full source/cook/archive,
four packaged views/CSVs and normal startup verification; prior ShoreFinish archive remains. Close/overhead/beach views and40-frame
baseline/candidate native camera sequences retained. Filtering improves coverage, not
final foliage quality. The .333 control thinned small plants and is rejected.

AAA-15 retains CrownLOD01 for the remaining31-tree Crown_A group. Near258676-triangle
geometry/render attributes are exact; far LODs10122/8347/8347 use the existing source-derived
bough method. All1,162placement hashes/root data and accepted world features are exact.
Read crown-lod-v001/AUTHORING.md and saved-manifest.json. Current map1b549b61...,
tree source70cb1024..., masterShoreFinish01 still90f27c6c..., BuiltData148e438f....
Save14496/fresh21984 verified. Both launchers select new-island-crown-lod-1 after full
source/cook/archive, three packaged views/CSVs and initial startup checks. Prior archive
retained. Editor ABAB paired GPU savings.5213/.6879ms; no headset90Hz/played acceptance.
Two40-frame native motion sequences retained. Preview refresh roundoff and first profiler
cleanup error were discarded; final exact transform hashes and second cleanup passed.

**Current AAA-27 / CrestWaves, from verified f39400ec.**
Previous AAA-26 turn classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-crest-waves/README.md).

Six smoothly warped crossing wave packets29–190cm replace the destination's four
noise-gradient layers in Custom14. Curved reflection crests reduce long straight strokes
in reviewed bowl/moving views. This is a modest ripple refinement, not an arch-band fix.
Only one sea material binding changes. All593 actors/placements otherwise exact:
1,162plants,4,889grass clumps,1,855pebbles,124submerged stones, accepted cliff/beach,
jetty/camp, home, physical water and controls remain. No C++/BP/geometry changes.

H=artifacts/islands/island_02/water-filter-v001; native WaterFilter_V1Trial.
M_CrestWaves/MI_CrestWaves are retained; nine other material pairs remain unassigned.
Single local code change, instance values, texture-object pointers and normal transform
verified. Reflection08 and BuiltData148e438f... unchanged; no new cube capture.
ReefShelf01 source f3b42177... and CrownLOD70cb1024... remain authoritative.
Save17712/fresh3400 verified and closed. Map SHA 5d4f641098234b23624e22a8f6a564f894a67df5d7e8bc3c2ec1a435bdd48ba2.

Reflection/mip/depth/emission trials did not resolve the arch strip and are rejected.
NoManual retains lit fallback specular; it does not prove a solely optical-depth cause.
One failed partial CustomInput construction was removed; completed parents compiled.
Read AUTHORING.md, visual-review.json and scope-proof.json. Do not repeat the rejected
controls without a distinct hypothesis. First home baseline was under-streamed;
settled original-home-2 and crestwaves-home-1 inspected. No animated pixel identity claim.

42candidate/41original moving native frames retained;3/21/40 inspected each. Lossless
candidate animation13.239s. Fixed-camera4x600 ABAB GPU medians11.7404/11.6843/11.68005/
11.70995ms; no consistent large total increase. Last-phase named subpass counters contain
zeros; not usable as0ms evidence. No full-rate, flown arrival or headset90Hz claim.

Both launchers select **D:/SeaplaneVR-Builds/new-island-crest-waves-2/archive/Windows**;
prior ReefShelf01 archive preserved. Full source/cook/archive recheck, normal packaged
startup and both launcher dry runs pass. Packaged bowl/arch/shelf inspected;600-frame
GPU medians8.71065/9.17350/5.53885ms at1600x900 D3D11/SM5 RTX3070 mono. Not comparative
runtime/headset evidence. Package attempt1 refused prelaunch during editor exit;
attempt2 passed. Evidence366 raw entries,110 images,
28 actually inspected.66 protected file hashes and7unrelated edits exact.
No GPU owners/listeners remain. Scoped checkpoint receipt:
gates/mcp/aaa27-crest-waves-checkpoint/checkpoint-head-verified.json.

**Next art action:** inspect the current canopy from aerial, rim and waterline cameras
against original4/5/7 and later1/4. Address remaining leaf-card lighting/edge noise in a
bounded destination-only revision; preserve placements, roots and the accepted tree
silhouettes. Then integrated close beach/jetty/camp review. Keep the arch reflection
defect OPEN; do not substitute repeated ripple/colour tweaks for its eventual resolution.
Retain the accepted compact landform, cliff material, route and current delivered build.

**Previous AAA-26 / ReefShelf01, from verified 4cedcc40.**
Previous AAA-25 turn classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-reef-shelf/README.md).

124 partly buried limestone stones add visible detail beneath peripheral shallows.
Four new HISM groups reuse four168-triangle meshes; dedicated cool M_ReefStone01
replaces the rejected bright beach material on these groups. Existing589 actors exact,
593 now. All1,162 plants,4,889 grass clumps,1,855 beach pebbles, cliff, beach, jetty,
camp, home, physical water/depth and controls retained. Reflection08 remains unchanged;
no above-water subjects added, so no new reflection capture was needed.

Blender24476 saved/reopened ReefShelf01, SHA f3b42177d2a6aa40c965cae978ef3e64729201fc6a3b54f589255308747ff065.
All7,910 original source object observations exact. Separate CrownLOD source unchanged.
Highest stone vertex-0.6877m, maximum exposed height0.2775m;38m central strip and
expanded34x31m turning ellipse clear. New stones are non-colliding peripheral dressing.
Read reef-shelf-v001/AUTHORING.md and source/native-placement proofs.
Map SHA 430f879d874ef2b815b032fb2e68e11733f32121108db8675cec990bf79136be; save21952/fresh24236 verified and closed.
BuiltData148e438f... unchanged; new material saved, shaders compiled, no C++/BP changes.
Matched close, broad, bowl views and3/21/40 of42 moving frames inspected. Lossless
13.407s animation retains native pixels/timings. Sparse rounded shelf remains a working
pass; reflection band and foliage card edges remain OPEN. No user/final AAA approval.

Both launchers select **D:\SeaplaneVR-Builds\new-island-reef-shelf-1\archive\Windows**, prior LookIntegration archive preserved.
Full source/cook/archive verification and normal packaged startup pass. Three camera
pairs/600-frame CSVs: reef_close 5.4630ms, reef_broad 8.0420ms, bowl_waterline 8.6539ms.1600x900 D3D11/SM5 RTX3070 mono;
no comparative timing, played arrival or90Hz headset claim.
64 prior asset/config/source hashes and seven unrelated edits exact.
All GPU owners/listeners closed. Evidence:175 raw entries,54 images,
14 actually inspected. Full goal stays ACTIVE.

**Previous AAA-25 / LookIntegration01, from verified 4afd340c.**
Previous goal turn AAA-24 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-look-integration/README.md).

Ten copied leaf materials use pigment multipliers[.70,.87,1.10], reducing the brassy
cast across39 leaf slots/21 groups/1,162 plants. Original.46 transmission, near/far
relative values, AO, normals, alpha, roughness, LODs and all placements retained.
Local water absorption length19m->32m, initial opacity.075->.045; fades to original
response from240m to320m around the destination. The existing sand shelf reads more
gently through water. No new seabed detail, physical depth or ripple changes.
Static cube08 refreshed for actual canopy;1024px/face, no live capture remains.
589 actors exact except declared material bindings. All beach grass,1,855 pebbles,
accepted cliff geometry/material, sand contact, camp/jetty, home and controls preserved.
Read look-integration-v001/AUTHORING.md, scope-proof.json and visual-review.json.

Rejected reflection ellipse105m->190m (flat arch band remains), and.16 transmission
(darkens foliage without solving cast). Trial assets retained unassigned. The ten
Response01 copies contain retained pigment with original transmission, not that trial.
Graph observer omits TextureObject pointers; first scope check caught this; dedicated
live pointer comparison added. Scope2 and fresh verification pass, no scene repair.
Initial home capture had incomplete texture residency; settled retained capture inspected.
Do not claim animated-water pixel identity or final canopy/reflection quality.

Source beach-grass-v001/DriftwoodCove_BeachGrass01.blend unchanged, SHA a492731461a0c40343563a5bdf8b3dbd8ee412a4f188572b3115b0678846e80d.
Separate authoritative CrownLOD source70cb1024... remains; no geometry source fork needed.
Map SHA efba3a480df9d23c0cb9071ea10d4c711e188d37a9ebd350531d446281d34a79; saved by24204, fresh verified by16376.
BuiltData148e438f... unchanged; all18 new packages verified. Native shaders compiled;
no C++ or Blueprint changes.42 actual moving waterline frames retained;3/21/40 inspected,
lossless13.293s animation pixels/timings verified. This is editor camera motion, not flying.

Former AAA-25 launcher selection: **D:\SeaplaneVR-Builds\new-island-look-integration-1\archive\Windows**, previous GrassCoverage archive preserved.
Full current source/cook/archive verification and normal packaged startup pass.
Three packaged camera pairs/600-frame CSVs: canopy_detail 10.3296ms, shelf_detail 6.3908ms, bowl_waterline 8.6200ms.
1600x900 D3D11/SM5 RTX3070 mono; no comparative timing or90Hz headset claim.
45 focused prior asset/config/source hashes and seven unrelated edits exact.
All GPU owners/listeners closed. Evidence:241 raw entries,69 images,
27 actually inspected. Whole goal/user acceptance remains open.

**Previous AAA-24 / GrassCoverage01, from verified d03813ba.**
Previous goal turn AAA-23 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](docs/audits/new-island/2026-09-19-grass-coverage/README.md).

283 beach clumps have cleaner leaf colour and more continuous mask coverage. Versioned
material divides base RGB by floored raw alpha, preserves alpha mip coverage at red .64,
and adds 1.65 mask gain. Matched original/edge/coverage/soft stills inspected; soft retained.
Fine narrow-tip aliasing remains; this is a working improvement, not final AAA approval.
Five beach-only HISM groups were split from original groups; 589 actors now. All 4,606
canopy grass transforms exact as a multiset, 1,162 canopy plants and 1,855 pebbles retained.
All 283 beach transforms, original meshes/UVs/LODs, accepted cliffs/contact mask, camp,
jetty, physical water, controls and home observations preserved. No new collision.
Read grass-coverage-v001/AUTHORING.md and split-proof.json. Old beach indices are obsolete;
use the new five components and recorded source-name mapping in future placement tools.

Unchanged source beach-grass-v001/DriftwoodCove_BeachGrass01.blend, SHA a492731461a0c40343563a5bdf8b3dbd8ee412a4f188572b3115b0678846e80d.
Map SHA 9bd3348106c13c6d3856614455ecbd4f57ff4505f24ce8e20f6b31bb5e60f70b; saved by 8796, fresh-verified by 24432.
BuiltData 148e438f... unchanged. Static reflection07 is 1024px/face; no live capture remains.
Only cube pointer changes in copied water graph; all MI parameters exact. Source material
graph and original grass assets retained. Two comparison materials remain unassigned.
Fresh check first caught five new editor-only billboards renamed _6 to _1; inspected their
complete inert primitive properties and allowed only their names. Every runtime field
retained; no scene repair. Saturate pin preparation failure also recovered explicitly.

Four 600-frame material ABAB captures, 331 draws each: GPU +.3983/+.16385ms noisy;
basepass +.0225/-.0062ms. Both phases use the split groups, so this is not a measurement
of grouping overhead. 43 actual motion frames exported losslessly; 3/21/40 inspected.
No shader/C++/Blueprint implementation changes beyond the versioned material graphs.

Former AAA-24 launcher selection: **D:\SeaplaneVR-Builds\new-island-grass-coverage-1\archive\Windows**; previous BeachGrass archive retained.
Full source/cook/archive checks pass after runtime review. Package receipt SHA
18743414c00ba7709a314977f3549f437f63e1cdc58e9a1b4859fa34315b3c28. Three packaged camera pairs/600-frame CSVs plus normal startup
pass. GPU medians: contact_close 3.8103ms, pebble_close 3.5656ms, beach_to_water 10.7013ms.1600x900 D3D11/SM5 RTX3070 mono; no played arrival/stereo acceptance.
37 focused asset/config/source hashes and seven unrelated edits exact.
All owners/listeners closed. Evidence: 207 raw entries, 59 images,
15 actually inspected. Final environment/user acceptance stays open.

**Previous AAA-23 / BeachGrass01, from verified ca81a725.**
Previous goal turn AAA-22 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](docs/audits/new-island/2026-09-19-beach-grass/README.md).

283 beach clumps now use .55/.55/.40 of their previously tripled scale: approximately
12–65cm high, with roots25mm below current sand. Existing X/Y, headings, variants and
all mesh/material data retained; all4,606 canopy grass and7,627 other source poses exact.
Source beach-grass-v001/DriftwoodCove_BeachGrass01.blend, SHA a492731461a0c40343563a5bdf8b3dbd8ee412a4f188572b3115b0678846e80d.
All584 native actors,1,162 canopy plants,1,855 pebbles, accepted cliffs/contact mask,
camp, jetty, water physics, controls and home observations retained. Only283 grass scale/Z
fields and a cube-only water material binding change. No new grass actors or collision.

Map SHA d3643f519082f80302afe415cca65095eb2aaa7cfcc78dc643d704ab1ed0b542; saved by15344, fresh-verified by24600.
BuiltData148e438f... unchanged. Reflection06 is1024px/face; no live capture remains.
Read beach-grass-v001/AUTHORING.md and receipts. Four candidate stills and3 of43 actual
motion frames inspected; lossless animation preserves pixels/timings. Proportions improved;
fine segmented blade edges and weak intermediate-distance coverage remain OPEN.
Source diffuse/alpha images inspected: black diffuse padding is present, but its causal
contribution is only a hypothesis until a controlled native comparison.

Four600-frame ABAB captures:318draws unchanged; GPU-.155/-.762ms noisy, basepass+.021/+.076ms.
First run stopped before capture on over-strict transform digests. Read-only recovery
measured floating point decomposition errors; run2 permits <1e-12 only on283 owned
transforms (actual maximum1.56e-15), positions/all other fields exact. No performance gain
or headset-budget claim. Source saved/reopened; no C++/Blueprint changes.

Former AAA-23 launcher selection: **D:\SeaplaneVR-Builds\new-island-beach-grass-1\archive\Windows**; previous BeachFoot build retained.
Full source/cook/archive checks pass after runtime review. Package receipt SHA
2391646742136b556bad3d2f83a3c71f39bba1922a575fcb5e3a801e8bb971d7. Three packaged camera pairs/600-frame CSVs and normal startup
pass. GPU medians: contact_close 3.8492ms, pebble_close 3.5768ms, beach_to_water 10.7223ms.1600x900 D3D11/SM5 RTX3070 mono; no played arrival/stereo acceptance.
32 focused original asset/config/source hashes and seven unrelated edits exact.
All owners/listeners closed. Evidence:191 raw entries,54 images,
11 actually inspected. Final whole-environment/user acceptance remains open.

**Previous AAA-22 / BeachFoot02, from verified 1a7d66aa.**
NI-AAA ACTIVE; PROGRESS: softened beach-to-cliff contact and refreshed lagoon reflection.
[Native and packaged review](docs/audits/new-island/2026-09-19-beach-foot/README.md).

BEACH-FOOT-01 resolved in inspected views: first 1,356 steep dry-sand faces were reassigned
to limestone; then these and 1,342 adjacent sand faces moved into a feathered contact section.
A 1.25 m surface-distance RED mask blends original sand/limestone output, preserving white GBA.
Source SHA f36117a100c74fbffff72f744cafa1fa42ffb70fd7434d53a127b670629d6932. All 7,909 other objects and terrain positions/topology/
normals/UVs exact. Every native triangle corner position/normal/UV matches the prior native
terrain after section reassignment. All 4,891,176 render vertex colors agree within 1/255
packing; G/B/A exact. 37 paired static contact/beach/berth/route probes exact.

Only one terrain mesh/fifth material slot and one cube-water binding change in the 584-actor
world. All 1,162 canopy instances, 1,855 pebbles, accepted cliffs, camp, jetty, controls and
home observations preserved. Original material graphs are exact. Contact copies 169 rock
and 156 sand nodes, with shared-wrap sampling on copied TextureSample nodes to fit SM5;
that sampler/filter change is explicit. Graph links/properties, texture pointers and MI
parameters verified. 11 samplers, 2,862 pixel instructions. Four alternating 600-frame editor
captures: GPU +.28215/+.219ms, basepass +.3532/+.3169ms; draws316 to320. No VR budget claim.

Map SHA c40b6543082a08ae17f71c6068aa1c98bbd50ae03ea0d1c8e619792c0739ae14; saved by13756, fresh-verified by24756.
BuiltData148e438f... unchanged. Read beach-foot-v001/transition-v002/AUTHORING.md and receipts.
Five revision2 stills and motion3/20/39 of41 frames inspected; lossless animation verified.
Static reflection05 is1024px per face; cube pointer is the only water graph change, no live capture.
Resolved shader preparation and inherited-null override expectation issues are documented;
original assets/world preserved. New trial assets moved byte-exact to D with project junction.

Former AAA-22 launcher selection: **D:\SeaplaneVR-Builds\new-island-beach-foot-1\archive\Windows**; prior BeachScatter archive retained.
Full source/cook/archive checks pass after runtime review. Package receipt SHA
faa26c44153a89d85b64093b7a84764c8067e1d8bfa32c7bfd7149ccc2aae66a. Three packaged camera pairs and 600-frame CSVs plus normal
explorer/aircraft/lowered-ramp startup pass. GPU medians: contact_close 3.7816ms, pebble_close 3.6147ms, beach_to_water 10.7198ms.
1600x900 D3D11/SM5 RTX3070 mono only; no played arrival or headset acceptance.
349 prior protected files exact; only map and two selectors changed.
Seven unrelated edits exact. All authoring/game owners/listeners closed. Evidence retains
313 raw entries and 57 images; 19 actually inspected.
No C++/Blueprint changes. Final user/environment/playable/headset acceptance remains open.

**Previous AAA-21 / BeachScatter01, from verified f8c55c42.**
NI-AAA ACTIVE; PROGRESS: graded, size-varied limestone pebbles and refreshed lagoon reflection.
[Native and packaged review](docs/audits/new-island/2026-09-19-beach-scatter/README.md).

393 isolated grey pebbles replaced by 1,855 source-authored placements on the current
ShoreFinish sand. Four original meshes reused; all four HISM groups remain NoCollision.
Warm/chalk/grey scanned stone grain, material03, is retained. Trial01 was too white;
02 too cool; both unassigned. The central 14 m walking strip and 6 m camp radius remain clear.
Each stone intersects the actual sand surface. The other 6,055 source objects and terrain
mesh/UV/normal/pose signatures are exact. Fresh Blender 15276 verifies every pebble
pose; maximum scale roundtrip error 1.13e-7. Source SHA 49d1bc07826a5efceec8efdb3533ed35173f89105d635710bf9dbd72f3458e13.

Map SHA c1040de0b26006a6a8bb6b97f00790bd78791a7692773c809e45ef9113cc1bcb; saved by 4988, fresh-verified by 23056.
BuiltData 148e438f... unchanged. Full world comparison permits only four pebble groups'
poses/counts/materials and one water material binding. All 584 actors and 1,162 canopy
instances, accepted cliffs, grading, grass, camp, jetty and home observations preserved.
Read beach-scatter-v001/AUTHORING.md, scope-proof.json and source-reopened.json.
Expected pose-digest omission in first APPLY was repaired from verified poses without
mutating the scene. No broader normalization. HISM profiler roundtrip precision checked.

Offline 1024px-per-face reflection04 includes the current beach; copied water graph/parameters
are exact except the explicit cube pointer. No live capture actor or global renderer change.
Ten native stills and samples 3/13/23/33/41 from 43 moving-camera frames were inspected.
Lossless motion pixels/timings verified; sparse mono evidence, not full-rate gameplay.
ABAB run2 records original 393 and candidate 1855 counts/materials/poses per phase,
four 600-frame captures and 304 draws. Basepass median increases .023/.025ms; whole GPU
totals are noisy and do not establish a speed improvement. Run1's bindings=0 metadata
bug is superseded by run2. No stereo 90Hz claim. Engine debug-view fallback is pre-existing.

Former AAA-21 launcher selection: **D:\SeaplaneVR-Builds\new-island-beach-scatter-1\archive\Windows**; prior JettyFinish archive retained.
Full source/cook/archive verification passes after runtime review. Package receipt SHA
c8c8d2b23c1adf2c67e84c97dfbdc0c5b52bb1f78de894e602d4b020983a0e25. Three packaged camera pairs, three 600-frame CSVs and normal
explorer/aircraft/lowered-ramp startup pass. GPU medians: pebble_close 3.4632ms, beach_detail 6.0426ms, beach_to_water 10.6547ms.
1600x900 D3D11/SM5 RTX3070 mono; no played arrival or headset acceptance.
340 prior protected files exact; only map and two selectors changed.
Seven unrelated edits exact. All authoring/game owners/listeners closed. Evidence retains
253 raw entries and 59 images; 21 images actually inspected.
No C++/Blueprint changes. Final user/environment/playable/headset acceptance remains open.

**Previous AAA-20 / JettyFinish01, from verified 56c14197.**
NI-AAA ACTIVE; PROGRESS: curved barrel, rope and fender surfaces now shade smoothly.
[Native and packaged review](docs/audits/new-island/2026-09-19-jetty-finish/README.md).

The current floating jetty uses one new mesh in JettyFinish_V1Trial. Its 53,832 triangles
have identical positions and UVs to the original. Source positions, indices, UVs, roles
and object transforms are exact. Flat wood normals and planar end caps are retained;
imported curved normals match source within 0.31 degrees of packing precision. All six
material graphs and overrides are unchanged. Only the FloatingDeck mesh binding differs
in the 584-actor world observation; all 1,162 canopy instances and other recorded state
are preserved. Source: DriftwoodCove_JettyFinish.blend, SHA 764324acfa31ddee5ce3cb53745c26a45152023b6963fde1edb0832b2130c29c.

Map SHA b7d537a03a097ba331dbeff92d091891ae7b2df8c25c71872801e0925cad8662; saved by PID 3120, fresh-verified by PID
14028. BuiltData 148e438f... unchanged. Read jetty-finish-v001/AUTHORING.md,
saved-manifest.json, import-analysis.json and contact-resolution.json. Sixteen static
contacts and jetty pose/motion properties are preserved. Same-session original/candidate
physical probes match exactly. The initial None physical-material getter later resolved
to Engine DefaultPhysicalMaterial; only that proven alias is canonicalized, including
its serialized hit field. Save attempt 2 stopped before save because SetStaticMesh did
not dirty the map; explicit modification of the owned actor/component fixed this.

Six native stills and samples 3 / 24 / 43 from 46 moving-camera frames were inspected.
Camera/world restoration passed. The lossless animation retains original pixels and
timings. This is sparse mono evidence, not full-rate motion or physical bobbing proof.
Existing LeafShade foliage, beach and static lagoon reflection remain; no new cube bake.

Former AAA-20 launcher selection: **D:\SeaplaneVR-Builds\new-island-jetty-finish-1\archive\Windows**; the previous LeafShade archive is preserved.
Full source, cook and archive verification passes after the runtime review. Package SHA:
13de240769c5cd63623eda0ab8ee740932f2adb193c0449e9b2c9190582efb9b. Three packaged camera pairs with 600-frame CSVs and normal
explorer / aircraft / lowered-ramp startup pass. GPU medians: jetty_close 4.5916ms, jetty_deck 4.6822ms, beach_to_water 10.6281ms.
Measured at 1600 × 900, D3D11/SM5, RTX 3070, mono only; no headset claim.
337 prior protected files exact; three declared changes are the map and
two launcher selectors. Seven unrelated edits preserved. All authoring/game owners and
listeners closed. Evidence retains 214 raw entries, 58
native/package images, of which 15 were actually inspected. No C++ or Blueprint changes.
Played arrival, full-rate motion, headset and final user visual acceptance remain open.

**Previous AAA-19 / LeafShade01 revision 02, from verified 26570859.**
NI-AAA ACTIVE; PROGRESS: source-derived foliage shading and refreshed lagoon reflection.
[Native and packaged review](docs/audits/new-island/2026-09-19-leaf-shade/README.md).

Four mature-tree far-bough materials use one linear 2048px source AO atlas, scaling base
and subsurface colour by 0.35 + 0.65 * AO. Eighteen slots changed. The nine original nodes
per material, alpha / 0.6665 mip coverage, normals, roughness, near geometry, small plants,
all 21 groups / 1,162 instances and roots are exact. The final source radius of 0.075 is
below the original 0.09 atlas gap. The first 0.12-radius bake and first build are intermediate
evidence. Five backface-normal trials remain UNASSIGNED and rejected. Original source
geometry, UVs and normals verified; final AO source and recipe are in source-ao-02.

The local 1024px × 6 lagoon reflection was refreshed from the corrected foliage.
Current cube is LeafShade_V1Trial/T_LagoonReflection03, water MI_WaterLeafShade01.
Copied water graph and parameters are exact; only the cube reference differs. The generic
graph reader omits TextureObject texture pointers, so the scope proof reads that pointer
explicitly. Map SHA: 1904d1f1a8f4b62a222ca8add45a84a26cb35fe0d2b7dfe0851032c7ad058825. Save PID 448 and fresh editor PID
6840 verified. BuiltData 148e438f... exact. All 584 actors and protected light,
beach and root fields verified. Read leaf-shade-v001/AUTHORING.md, saved-manifest.json
and scope-proof.json. Original ShoreFinish / CrownLOD geometry and accepted cliffs
retained; rollback preserved.

Initial source AO: 600-frame ABAB paired GPU deltas of -0.01135 / +0.00495ms at 824 draws;
no meaningful added cost measured. The correction changes texture samples only,
preserving the shader graph. Motion and stills are diagnostic mono evidence; see the
manifest for the exact inspected samples.

Former AAA-19 launcher selection: **D:\SeaplaneVR-Builds\new-island-leaf-shade-2\archive\Windows**; previous WaterBake archive retained.
Full source, cook and archive reverified; package SHA: 4a5731fe474277dea773e69b59d44938e040c2c02ca40c8ab976f20d6ab833c1.
Four packaged camera pairs with 600-frame CSVs and normal explorer / plane / lowered-ramp
startup pass. GPU medians: canopy_detail 10.2452ms, lagoon_overhead 9.8652ms, beach_to_water 10.6880ms, water_detail 9.1464ms. This is 1600 × 900 D3D11/SM5 on RTX 3070, mono only.
320 protected files exact. Three declared changes: map and two launcher
selectors. Seven unrelated edits exact. All owners and listeners closed. 494
raw evidence entries and 31 inspected native/package images retained. No C++, Blueprint,
control or collision changes. Played flight/taxi, headset 90Hz, final user visual review
and whole-goal acceptance remain open.

**Previous AAA-18 / WaterBake01, from verified39d21ab1.**
NI-AAA ACTIVE; PROGRESS, local water reflection retained and playable archive delivered.
[Native and packaged water review](docs/audits/new-island/2026-09-19-water-bake/README.md).
One offline HDR cubemap (six1024px faces) of the current destination, with sea hidden, supplies
warm cliff/foliage reflections through a water-only local mask and approximate parallax.
No per-frame capture or global clip-plane override; capture actor removed before save.
110 old water nodes' enumerated fields and six outputs exact; only specular/emissive
wrapped by5new nodes. Scalar/vector/texture values, depth/refraction/normals/foam remain.
One GEN_Sea material binding changed;584actors/1,162plants and all root/light/beach extras
verified. Accepted cliffs and ShoreFinish/CrownLOD sources exact. BuiltData148e438f... exact.
Mapa447734bbef468992cacd903a331ac0ae4dc6e7b76113c03f7017e23102e2c2a, save23960/fresh21716 verified.
Read water-bake-v001/AUTHORING.md, scope-proof.json and saved-manifest.json.
At AAA-18, WaterBake_V1Trial/M_WaterBake01, MI_WaterBake01 and T_LagoonReflection01 were current;
RT_LagoonBake01 is an unassigned authoring target. Previous map rollback retained.
Native paired600-frame GPU changes-.08095/+.03320ms,885draws throughout: no meaningful
added cost measured at that camera. This is editor mono evidence, not90Hz/stereo proof.
Settled home cliff/beach/aircraft static regions differ about.11–.12RGB levels; visually
consistent. Initial camera-jump detail differs and is not a valid isolated comparison.
Motion retains45baseline/41candidate native frames, about3fps; only6named samples
visually inspected, no obvious parallax jump in those samples. Not full-rate flicker proof.
Former AAA-18 launcher selection: **D:/SeaplaneVR-Builds/new-island-water-bake-1/archive/Windows**.
Package SHA763d122fe844e36a51336efae2e5d43693ddf1b4187ffde2c695696006970285; full source/cook/archive reverified.
Four packaged camera pairs/600-frame CSVs and normal explorer/plane/lowered-ramp startup
pass. GPU medians: water_detail 9.1776ms, arch_passage 9.3583ms, beach_to_water 10.6957ms, lagoon_overhead 9.9103ms. Mono1600x900 D3D11/SM5 RTX3070 only.
316protected files exact;3declared changes are map+2archive selectors.
Seven unrelated edits byte-exact; prior CrownLOD archive retained. All owners and8000/9876
listeners closed. 302raw evidence entries and25viewed native/package images
retained with hashes; sampled motion exports preserve all original RGB pixels/timings.
Limitations: static environment reflection misses moving actors; approximate parallax;
smooth distant arch strip partly persists. Re-bake after substantial tree/light changes.
No C++/Blueprint/control/collision changes; no new played flight/taxi/headset/final acceptance.

**Previous AAA-17 / bounded planar reflection, from verifiede601f392.**
NI-AAA ACTIVE; PROGRESS, no production art change retained.
[Native reflection/cost review](docs/audits/new-island/2026-09-19-water-planar/README.md).
Horizontal local planar reflection improves warm rippled limestone reflections but only
partly improves the smooth arch strip. Rejected for cost: paired600-frame editor GPU
deltas+5.014/+4.928ms at50%,+4.502/+4.457ms at25%; draws886–887→1204.
Clip-plane-only comparison across separate editors adds roughly.8ms, weaker evidence.
Launch-only Engine override used in15008; DefaultEngine.ini and renderer defaults exact.
Two saved WaterPlanar_V1Trial materials remain UNASSIGNED. Preview actor/map discarded.
Initial HiddenActors property rejection and tilted Rotator setup recovered; invalid
abab50 timing is failure evidence only. Use named Rotator arguments and hide_component.
Settled candidate/baseline/candidate home comparisons look consistent; initial camera-jump
frames differ in texture detail and cannot isolate a reflection effect. Read the home
comparison limitations before attributing home differences to captures, includingAAA-16.
Fresh7556 verifies original584actors/1,162plants/root/light/beach-HISM extra fields,
water graph, map1b549b61..., BuiltData148e438f..., clip0; restored image viewed, clean close.
All317protected files exact, including7unrelated edits/config/source/two selectors.
Editors24640/15008/7556 closed; final owners and8000/9876listeners empty.
Controlsaaa17-water-planar-baseline-1/native-1/reopen-1;128raw evidence entries,14viewed
native images, complete CSVs/logs archived with hashes. Read water-planar-v001/AUTHORING.md,
restoration.json and home-comparison.json. Existing CustomDepthWorldUnits shader fallback
persists; trial material compile returned empty errors. No new motion/played/stereo proof.
No C++/Blueprint/geometry/controls/collision/build/launcher changes. Public playable archive
remains new-island-crown-lod-1. Do not repeat this live planar pilot or promote its materials.

**Previous AAA-16 / water-field attribution, from verifiedde2c8214.**
NI-AAA ACTIVE; PROGRESS, no production art change retained.
[Native water diagnostic review](docs/audits/new-island/2026-09-19-water-fields/README.md).
Actual final-normal/effective-and-raw-depth fields rendered through unlit diagnostic
materials. Normal detail fades near the horizon; depth differs under the opening.
Positive show-flag controls establish capture/sky compositing contributes the arch patch;
the complete flat-band cause remains unresolved. No-parallax material does not fix it.
Temporarily Stationary Sun + native Build Reflection Captures + restored Movable Sun
brightens limestone reflections, but leaves the strip and changes home shading in a
direct fresh before/rebuild comparison. Two unsaved builds discarded. Initial home
comparison used globally disabled reflections and could not prove recapture regression;
that attribution was corrected before the direct fresh comparison. Do not repeat it.
Eight saved WaterFields_V1Trial diagnostic packages remain UNASSIGNED. All308protected
files exact, including seven unrelated edits, map1b549b61..., BuiltData148e438f...,
original materials/source and both launcher selections. All584actors/1,162plants/root
data/light-beach-HISM extras/original water graph and flags pass final fresh editor11584.
Editors17588/7696 discarded trials;11584 closed cleanly, final owners/listeners empty.
Controlsaaa16-water-fields-native-1/reopen-1/reopen-2; executed helpers, all viewed native
captures and logs archived with entry hashes. Read water-fields-v001/AUTHORING.md and
restoration.json. The pre-existing CustomDepthWorldUnits debug shader fallback remains;
all four diagnostic material compiles returned empty error arrays.
No source/C++/Blueprint/control/collision/build/launcher changes. Public playable build
remains new-island-crown-lod-1; no new performance/motion/played/stereo evidence this turn.

AAA-28 adds CanopyVolume01 over CrestWaves:10copied leaf materials provide a smooth
instance-local crown interior pigment/transmission gradient.39leaf bindings across
21groups/1,162plants; geometry/alpha/normals/placements retained. Reflection09 refreshes
the cached water environment; no live capture remains. Map0c8f6b31..., BuiltData148e438f...,
masterReefShelf01/treeCrownLOD unchanged. Read canopy-volume-v001/AUTHORING.md and
GAME-STATE for current package/owner status. Matched stills and3/22/42of44motion frames
reviewed per variant. Fine card noise remains; this is modest crown depth, not final AAA.
ABAB600frames in dense mono editor view adds approximately0.32msGPU/1.5%,839draws unchanged.
First failed unassigned material was removed after inspecting the correct VS interpolator
input; final ten materials compile. Do not repeat the preparation pin-name failure.

AAA-29 retains ShorePattern03: irregular pale fine-sand pockets interrupt the uniform
submerged gravel shelf, with matching smooth normals. Three material slots onactor380
change; all593actors/placements/geometry and accepted cliff/dry shore/water stay exact.
Pattern01's green legacy absorption and Pattern02's dull sand are rejected/unassigned.
Read shore-pattern-v001/AUTHORING.md and saved-manifest.json. Map69db2bfa...;
ReefShelf01f3b42177... and CrownLOD70cb1024... remain the authoritative Blender sources.
42native motion frames per variant, samples3/21/40inspected;13.271s lossless animation.
Fixed-camera600frameABAB GPU8.18025/8.22375/8.22820/8.21480ms, similar in this mono
beach view, not headset performance. No above-water changes; Reflection09 unchanged.

AAA-30 retains ReefClusters01:599 fractured submerged limestone pieces in20clusters replace
124 rounded proxies. Blender master5a7d46a7... preserves7,910other sourceobjects; runtime tree
sourceCrownLOD70cb1024... remains authoritative. Four new572-triangle meshes, exact native
source positions/topology; only4existingHISM mesh/populations change. Map23f95e35...;
BuiltData/Reflection09,trees/cliffs/shore/jetty/home/controls exact. Save8540/fresh11376 verified.
Read reef-clusters-v001/AUTHORING.md, visual-review.json, scope-proof.json and GAME-STATE for
delivery/owner status. Native motion40before/42candidate frames; three named samples each
inspected, not full-rate gameplay. Allactualverticesoutside19m-halfroute/turnellipse; highest
-.682304m. Noncolliding visual dressing. First293-stone unsavedattempt discarded. Unexpected
Interchange asset name recovered by geometry proof then rename; no source geometry failure.

**Exact next action:** complete pending AAA-30 delivery in GAME-STATE, then inspect current
foliage from aerial/rim/waterline views against references4/5/7 and later1/4. Address the
remaining leaf-card lighting/edge noise with a distinct source/material hypothesis and
matched native/moving evidence; retain accepted silhouettes/roots/placements. Read AAA30
next-foliage-review.json: inspect card normals/tangents and per-LOD twig continuity before
testing a copied prototype. The cause is unproven. Do not restart
bulk tree replacement. Bright stone tops and the horizontal shelf transition still need
integration, and the arch water band remains open. Avoid repeated rejected water controls
or tiny pigment cycles. Preserve approved cliffs, compact arch, taxi depth, open central
water, home and controls. Final acceptance still requires ordinary takeoff, approximately
one-minute flight, offshore landing, arch taxi and jetty arrival in the current package,
suitable headset timing and user visual review.

Follow AAA-01..AAA-08 from the saved current stage. Do not restart construction or
make unfinished historical flight-test repetitions a prerequisite for art. Preserve
the accepted home island, normal controls, continuous world, approximately one-minute
spacing, landing/taxi access and floating jetty behaviour. Keep historical test
records honest and run focused regressions when art affects gameplay.

Inspect source/native state and process ownership first. Use Blender MCP and serial
Unreal MCP with scripts/game; keep versioned island_02 assets/source, rollback,
unrelated dirty work and the prior working package intact. Never run retired Unity
builders. Fix large forms before surface polish. Judge fresh real Unreal images and
moving approach/taxi footage against the references, then optimize, save, reopen,
package, play and present the result for user review and refinement.

Update GAME-STATE in place after every meaningful step and before compaction:
stage, exact next action, owner/process, source/config/map/package revisions,
evidence, visual defects, attempts and user decisions. Resume that saved next action;
do not reset progress or confuse structural acceptance with final AAA approval.
A plan, import or single attractive still does not complete the goal. Do not invent
headset performance or require repeated old device checks before independent art work.
```

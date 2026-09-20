# Resume NI-AAA
Read CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the single top NEW-ISLAND block in GAME-STATE.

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

**AAA71 — fractured submerged limestone authored and fresh-verified; not yet delivered.**
Previous e3b6d750 was PROGRESS. CoastShelf03 replaces the smooth shelf02 relief with
irregular connected blocks, deep joints and pockets. Same46,800vertices/92,160triangles,
XY/topology and inner/outer boundary as02;42,147heights changed, maximum raise1.546m,
lower14.276m. Highest point-1.6m; sampled centre entrance vertices stay-46m.
Accepted above-water terrain source remains exact. This is source/vertical-ray scope,
not a full aircraft-volume or played-route clearance pass.
Blender22840 saved/reopened03 source08baf64b…; native4752 exact imported positions,
normal error.377424deg/UV1.91e-6;72complex traces max error.004834cm.
Existing LagoonShore01 limestone and retained ClearShelf04 water are used unchanged.
Actual west/coast views and3sampled motion frames show substantially better broken
rock sections through turquoise water. Aerial lagoon intact. East retains a strong
continuous teal band. Oblique entrance still has a bright shelf patch and abrupt edge.
Water-hidden entrance keeps the bright patch; hiding shelf03 then removes it.
Thus the patch exists on the new shelf's lit surface; water is not necessary for it.
This does NOT identify the exact lighting/material cause or explain the oblique boundary.
8stills viewed,50native motion frames retained/005,025,047viewed. Capture client
reported session-cleanup202 after successful motion restoration; subsequent MCP worked.
ABAB600frames each compares original water+shelf hidden against03+ClearShelf04:
GPU medians10.491/10.622/10.506/10.608ms; p9512.381/12.514/12.367/12.466ms.
About.1ms median candidate overhead at this one mono camera,2additional draw calls.
First baseline includes a760.868ms frame/743.537ms GPU outlier; raw rows retained.
No VR90, whole-scene or gameplay performance acceptance.
Unreal logs retain the existing D3D11 CustomDepthWorldUnits debug-material compile
error during screenshots. No new shader was authored. Fresh MCP session discovery
recovered stale-session messages; logs and failure locations are retained.
2new packages (mesh and unused FBX material) saved/fresh-verified by23872, exact hashes.
Original594actor world/map restored.482unique protected files/501pin rows,31external
files and2selectors exact. Both native owners and Blender closed. Both launchers remain
AAA66 new-island-canopy-1. Jetty18.5m/82uneven split boards remains delivered.
**Next:** keep03 as the working shelf. At the retained oblique entrance camera, locate
the bright patch on the actual mesh; refine its exposed cap/depth and local shading
only after that inspection. Separately diagnose the abrupt entrance water transition
with03 and current ClearShelf04, preserving the transparent rock read elsewhere.
Do not repeat the earlier whole-water darkening controls or rebuild the accepted cliffs.
Then integrate/review the coast with the lagoon, beach and canopy; save/fresh/package
when coherent. Current trial is unassigned, no production map save or new package.
Read coast-fracture-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-fracture/README.md).
NI-V56-BED-01/NI-V56-CANOPY-01 and full NI-AAA remain OPEN/ACTIVE. PROGRESS, no blocker.

**AAA70 — shallower coastal rock shelf authored; trials remain unassigned.**
Previous890b1c15 was PROGRESS. Wider west/east/oblique entrance review rejects
CoastExtinction02 alone as the final solution: the coast is cleaner but clear shallows
nearly disappear. Do not package that as reference completion. Source CoastShelf02
adds a real connected limestone bench starting at-1.6m, grading to-46m; variable
width20.54-55.46m,720radial profiles/64steps,92,160triangles. Accepted terrain untouched.
It underlaps2m; every sampled centre entrance vertex is-46m. These are limited
source/vertical-ray checks, not full aircraft-volume or played-route acceptance.
Blender15900 saved/reopened source31f315bf…; native13000 imported exact positions,
normal error.382573deg/UV1.91e-6.72collision probes max error.004132cm.
Shelf uses existing LagoonShore01 limestone material. ClearShelf03 changes exterior
vertical response to3-9m; ClearShelf04 to6-18m.04 retains more turquoise/rock visibility,
but the pale continuous bench, hard oblique boundary and bright entrance patch need
further work. Neither material/shelf combination passes final reference art review.
14stills viewed (2transient captures lack water, warmed replacements retained).
51native coast-motion frames retained; only005/025/048inspected. No performance,
aircraft/headset or complete temporal acceptance this turn; AAA69timings do not
measure this new92,160triangle mesh. Aerial lagoon remains intact in inspected view.
6packages saved/fresh-verified by14064 with exact hashes, including unused FBX-import
material. Original594actor world/map restored.473unique protected files/492pin rows,
31external files and2launch selectors exact. All3Unreal owners and Blender closed.
Both launchers remainAAA66 new-island-canopy-1; jetty18.5m/82boards preserved.
**Next:** sculpt CoastShelf02 into irregular connected fractured ledges and deeper
pockets so it no longer reads as a uniform pale collar. Keep all terrain above water
and entrance/jetty envelopes unchanged. Review with ClearShelf04; distinguish geometry
and material/partial-coverage effects at the bright entrance patch and oblique edge.
Do not add disconnected bright scattered rocks or hide the whole coast under dark water.
Then measure geometry+water cost, fresh-save and package only a coherent art revision.
Read coast-transition-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-transition/README.md).
NI-V56-BED-01 and NI-V56-CANOPY-01 OPEN. Full NI-AAA ACTIVE; PROGRESS, no blocker.

**AAA69 — exterior water candidate retained; production remains AAA66.**
VerticalOnly retains the coast boundary; RayOnly removes it but loses shallows.
This narrows the artifact to the vertical-depth contribution, not a complete physical
root-cause proof. CoastExtinction02 blends exterior vertical depth toward45m over
raw depths1.5-4.5m and confines the atlas correction to lagoon/entrance coverage.
It removes the broad coast boundary/cyan skirt and pale aerial fringe in inspected
views, preserving a narrow transparent rock lip and turquoise lagoon. Tradeoff:
less exterior underwater visibility; coherent rocky coast/seabed art remains OPEN.
Exactly3 Custom node codes differ from production (3,19,22); original production
bathymetry, geometry and other recorded graph fields/settings are preserved.
CoastExtinction01 used the inherited shelf fixture;02 is independent of that fixture.
Do NOT promote the unfinished57,600triangle shelf with this water-only change.
9stills viewed. Native coast baseline/candidate51/51frames, approach candidate59frames;
only3frames per sequence actually inspected. No full temporal/gameplay acceptance.
ABAB600frames/phase: GPU medians10.438/10.370/10.393/10.463ms; p95
10.741/10.775/10.838/11.296ms. Similar medians, last candidate tail slightly higher;
no VR90 or broad performance claim. First baseline CPU/frame outlier573.8ms retained.
8new packages compiled/saved and freshly verified by16344, hashes match14844.
Both native owners closed; original594actor world/map restored.465unique protected
files/484pin rows,31external files and2launch selectors exact. Jetty18.5m/82boards intact.
No production map save, new playable package, aircraft/headset test or AAA acceptance.
**Next:** review CoastExtinction02 at other outer-coast azimuths and the partial-coverage
entrance transition, explicitly judge lost shallows against references. If acceptable,
promote only this water binding through saved/fresh world verification and package
delivery; otherwise refine this candidate without repeating failed AAA68 controls.
Keep NI-V56-BED-01/NI-V56-CANOPY-01 and full trees/beach/water art review OPEN.
Read coast-depth-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-depth/README.md).
Full NI-AAA ACTIVE; this turn PROGRESS, no blocker. All owners released.

**AAA68 — coast optical diagnosis saved; no water trial promoted.**
Previous turn was PROGRESS: restored production and recorded diagnostic evidence.
Terminal04 (12-22m deep response), CoastColumn05 and StableColumn06 did not solve
the boundary; reject for delivery. Do not repeat them. ConstantDepth sets raw vertical
depth AND viewing-ray length to45m; the inspected coast image loses the boundary
but also loses clear shallows, so this is a diagnostic control, not a playable fix.
LitSolid and unlit Solid also remove the boundary. Separate output controls, raw/capped
depth, fog/shadow/SSR/AO/reflection-environment switches and FullyRough did not solve it.
The final colour/opacity/emission probes are locally smooth across some visible boundary
samples. Thus a simple single-output explanation is insufficient; do not claim root cause
fully proved. Clear shows dark tinted submerged geometry. One legacy ocean actor is
already hidden/non-rendering; there is no evidence of two active ocean layers.
26 actual coast stills retained; all20 new material/instance pairs saved and fresh-reloaded
by native13588 with40 exact package hashes and recorded graphs/parents. Extra FullyRough
property also verified. Graph introspection is not complete shader-semantic proof.
Native17612/25172/13588 closed, production594-actor world/map restored exactly. Console
diagnostics restored.425 unique protected files/444pin rows,31external files and2selectors
exact. Both launchers remainAAA66 new-island-canopy-1. Jetty remains18.5m/82boards.
No new geometry, production map save, package, moving/headset/performance or AAA acceptance.
**Next:** use ConstantDepth as a control and reintroduce vertical depth with ray fixed,
then ray length with vertical fixed. Inspect actual outputs at identical coast pixels and
normal/foam dependencies before another art candidate. Preserve lagoon/arch/home optics;
once coherent, review aerial/arch/inner and motion/performance before promotion.
Read coast-optics-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-optics/README.md).
NI-V56-BED-01 and NI-V56-CANOPY-01 remain OPEN. Full NI-AAA ACTIVE; PROGRESS, no blocker.

**AAA67 — connected outer coast shelf authored; optical trials NOT promoted.**
Previous turn411ecff3 was PROGRESS. Official Blender24208 inspected720 radial source
profiles at6depths; saved/reopened separate57,600triangle CoastShelf01, SHA
5e6f8ed777e279175bbdc9a0bfc96a0c8a81616c8a681bcacad8a63daa886817.
The surface underlaps the wall2m, slopes from-6m to-46m and drops away at the arch.
Accepted cliff mesh untouched. Native14756 positions exact; max normal error.38155deg,
UV1.91e-6;72complex vertical collision probes within.005272cm. No aircraft-volume proof.
Measured atlas adds101,861pixels from actual geometry. Geometry-only, atlas-only and
combined comparisons show the optical correction contributes to a hard projected edge.
Shelf01 exposes cliff-foot detail but adds a dark outer boundary/pale aerial fringe.
RayCoast02 reduces aerial fringe; warmed coast still has dark boundary. DeepClamp03's
45m exterior optical cap does not remove it. All3water trials and shelf remain UNASSIGNED.
Do not promote based on geometry/collision passes or repeat these as new trials.
11actual stills/106raw records retained. Initial before-aerial-1 produced no PNG;
restored-aerial-1 is the actual same-camera baseline. Await image completion before
another camera mutation. No moving/performance/play/AAA acceptance or new package.
Native14756 restored all594original actor records; fresh21952 verified production world,
all3saved material graphs/parents and9identical trial package hashes. All owners closed.
413unique protected files/432pinrows,31external files and2selectors exact. Production
map5a708f1c… and both AAA66 new-island-canopy-1 launchers unchanged. Jetty18.5m intact.
Read coast-shelf-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-shelf/README.md).
**Next:** use retained shelf at warmed coast camera to isolate refraction/transmission
versus color/emission, one output at a time, inspecting effective opacity/depth/refraction
before further tuning. Restore diagnostics; preserve lagoon/arch/home optics. Once the
boundary is solved, refine rocky shelf detail, review motion and measure performance,
then fresh/save/package before promotion. NI-V56-BED-01 and close foliage remain OPEN.
Full NI-AAA ACTIVE; PROGRESS from source/native evidence, no blocker.

Do not halve the jetty again or replay AAA66 delivery. Only official Blender MCP / serial Unreal MCP, one GPU owner. Preserve unrelated combat work. Continue actual art and diagnostic work; whole-goal played route/performance/user review requirements remain.

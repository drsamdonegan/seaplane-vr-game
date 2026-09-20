<!-- NEW-ISLAND-STATE: update this block in place; do not prepend duplicate checkpoints -->
# NEW-ISLAND — AAA environment queue

**20 September combat delivered:** twin forward guns on the stick trigger and an
airborne rival that patrols both islands and attacks on sight. The combat task passed
3 combat / 17 Journey tests, editor build, package integrity and startup checks;
controls/limits: [COMBAT](../COMBAT.md), evidence gates/combat/verification.json.
Its original aerial-combat-1 archive remains intact. The current AAA66 archive below
includes the same combat source/assets. Combat code is still unrelated uncommitted work,
preserved by exact hashes; the environment task has not claimed its implementation/tests.
Headset handling remains for physical playtest. All owners released.

Updated 2026-09-21. **User accepts the island and jetty as intact. Priority: NI-AAA; AAA66 playable; AAA70 shallower rock shelf retained unassigned, fractured seabed refinement next.**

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

**Delivered AAA66 — denser rooted woodland and improved distant foliage.**
175 rooted additions in six groups plus18MidHold01 mesh bindings now in production;
1,337plants/594actors. All1,162original plant transforms and other recorded actor values
exact. Root source03 and existing geometry/materials preserved. Scope proof normalizes
only transient Unreal struct addresses; no lighting changes. Saved12704/fresh25596
verified exact reviewed world and40trial package hashes. Map5a708f1c4dcf489d1563ee6ce19b29302ab48872d32b4949816de3c8bedb6491;
BuiltData148e438f… unchanged. AAA63 rollback map and previous archive retained.
412unique protected files/431pin rows/31external files exact.
Before/after approach62/59frames retained;4/9actually inspected. Distant dots improve,
but candidate056/057 STILL show brief near-crown dither, clearing058. Hard close leaf
edges also remain: NI-V56-CANOPY-01 OPEN; no all-frame or final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-1/archive/Windows**.
Package SHA29a6a8a54176145c4ba25c6815d31f56dda566ec91e52bd1c9ff6b334cf4d9f4; full current source/cook/archive, island dependencies,
normal player/aircraft/gangway and rival startup verified. Seven packaged views inspected;
600frames/view: home_water 12.6464ms; arch 10.282ms; inner 10.2523ms; jetty_shore 9.9753ms; aerial 13.6387ms; canopy_detail 12.3044ms; leaf_close 14.2541ms. These are1600x900mono D3D11 SM5 diagnostic cameras,
not flown/taxied/played/headset/90Hz proof. Against the previous package at identical
cameras, GPU medians rise +1.30145ms aerial, +1.1162ms arch, +.5289ms inner and
+.4183ms jetty; home differs -.0328ms. Sequential runs, not ABAB or isolated attribution.
This measured cost remains part of the open performance work; see timing-comparison.json.
327raw records/21actually viewed images retained. All owners released.
Read canopy-delivery-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-canopy-delivery/README.md).
**Next:** refine connected seabed shelf NI-V56-BED-01 and remaining close foliage
transition/leaf edges using current delivered views; preserve accepted cliffs,18.5m jetty,
entrance water, rooted placements and normal controls. Played arrival/turning/escape,
broader performance and user visual review remain required. NI-AAA ACTIVE; PROGRESS.

**AAA65 historical — foliage transition trial, now promoted by AAA66 above.**
MidHold01 holds the existing 9,891-triangle distant model on 18 copied mature meshes
([1,.3,0,0] screen thresholds); near model/0.3 transition unchanged. Only 18 bindings
across 748 mature trees change from AAA64 rooted trial; all other 594-actor fields,
1,337 plant poses/custom root data, original materials and global MSAA/dither settings exact.
All four LOD positions/indices/normals/UVs, sections, bounds/build/body flags match originals.
Global dither-off diagnosis restored; SmallEdge01 and FarHold01 failed to remove all sampled
mature crown dots and remain UNASSIGNED. Do not repeat these completed trials.
MidHold01's conspicuous dotted patches are absent in the 8 reviewed frames out of 66;
close canopy/leaf/inner-wall and fresh canopy views inspected. Hard close leaf edges remain;
near LOD0→1 moving review still required. Inner-wall shot has an unexplained thin dotted
sky diagonal, distinct from crown patches. No all-frame, headset or final AAA acceptance.
600-frame Original/Mid/Original/Mid GPU medians 14.3179/14.31485/14.2305/14.2381 ms at
exact AAA64 frame052 camera; no material median change there. Candidate max24.1209ms retained.
Mono editor D3D11 SM5 only; not packaged/stereo/90Hz proof.
Saved/reopened native18668: FoliageEdge_V1Trial/L_FoliageEdge01 SHA
f77c58acf605e501c97f824c4a671a0aa3a0702dcf0f51e4696cc9a9cb12d526.
Fresh2424 verified exact saved world, all40package hashes and18mesh policies. Both owners
restored production and closed; no owner/listener remains.371protected/31external files,
2selectors, AAA64 source03/rooted trial and all40newpackages hash-verified exact.
Read artifacts/islands/island_02/foliage-edge-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-foliage-edge/README.md).
**Next:** scoped playable delivery of rooted CanopyFill03 plus MidHold01; preserve AAA63
rollback, verify fresh saved production, package dependencies, moving close approach and
current-package performance. Continue connected seabed shelf structure afterwards. Played
arrival/turning/escape and user visual review remain open. NI-AAA active; PROGRESS, no blocker.
AAA54 jetty already delivered at18.5m with82uneven split boards; do not halve again.

**Historical AAA64 — rooted upper woodland; now included in AAA65 trial above.**
Added175 mature trees to6 existing HISM groups; all1162 original plants and594 actor
records exact except additions.144 new roots fitted; one failed candidate omitted.
104137 footprint samples,85822 changed samples checked inside terrain; no failures.
Source03 lowers only new tree116 by31cm to stay inside existing material WPO limits;
all4 LODs checked, maximum root+breeze129.000005cm. Shared meshes/materials unchanged.
Saved/reopened linked Blender source DriftwoodCove_CanopyFill03.blend SHA780ee20a27f733a51e39fe620b9f62bdbf21ebade6d2209a9ce3525d7dbfb7ea.
Native24700 saved L_CanopyFill02 SHA7cdece494a4350ef83d8141f838ab4e92959fbc5a4c4e437ecd415aca8801087;
fresh9320 verified exact world/poses/custom data and restored production. All owners
released.371 unique protected files/31 external files/2 launcher selectors exact.
Warmed native root close-up removes the exposed plates; upper-slope canopy is denser.
Initial/fresh root captures have unsettled bark textures; warmed24700 view is appearance
evidence. Two63-frame orbits retained; only010/032/052 from each visually inspected.
Rooted frame052 still shows dotted/dithered ledge foliage: NI-V56-CANOPY-01 stays OPEN.
Rooted600-frame ABAB GPU medians13.6842/14.53055/13.66885/14.5786ms, about+.9ms;
mono D3D11 SM5 editor, not packaged/stereo/90Hz acceptance. Raw176 trial remains rollback.
Source/control: artifacts/islands/island_02/canopy-fill-v001/AUTHORING.md;
[review/evidence](../audits/new-island/2026-09-21-canopy-fill/README.md).
**AAA64 former next, superseded by AAA65 above:** investigate frame052's dotted foliage at the actual camera/LOD, preserve rooted
175-tree trial, then scoped playable delivery and current-package comparisons/performance.
Do not re-run raw placement or halve the jetty. Connected seabed shelf structure,
played arrival/turning/escape, broader performance and user visual review remain open.
NI-AAA remains active. This turn made source/native/visual/timing progress; no blocker.

**Delivered AAA63 — smoother lagoon entrance water and actual submerged apron.**
Retained MouthBlend02 plus64,000triangle EntranceApron01 now in the playable map.594actors;
all prior593actor fields exact except the intended sea material binding.51complex apron
collision probes match source within.000177cm; not full swept-volume or played-taxi proof.
Native25128 saved; fresh8764 verified exact saved world, material graph/parents and mesh,
then closed. Mape469840206b183d2806cca98ea42c4356c5e139a02507e009c506754f0b8b54b; BuiltData148e438f… unchanged. AAA58 map rollback and
previous archive retained.369protected files and31external files exact, including combat.
Twelve Environment asset folders physically relocated to D, byte-exact, same logical paths.
Both launchers select **D:/SeaplaneVR-Builds/new-island-water-mouth-1/archive/Windows**.
Package SHA7fc5634fc81703dc4d61cb73be320cb1f81c3523a8fb9222693afa180d26ed5c; source/cook/archive, island dependencies, player/aircraft/
gangway and rival startup verified.8packaged1600x900mono views inspected;600frames/view:
home_water 12.6792ms; arch 9.1658ms; inner 9.7234ms; exit 8.237ms; mouth 7.7895ms; overhead 10.9481ms; jetty_shore 9.557ms; aerial 12.3372ms. These are diagnostic cameras, not flight/stereo/90Hz or final AAA acceptance.
88raw receipts and10actually inspected images retained;
all owners released. Read entrance-delivery-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-entrance-delivery/README.md).

**AAA63 former next action, now advanced by AAA64 above:** continue NI-V56-CANOPY-01 upper-slope coverage/dotted foliage edges and
NI-V56-BED-01 connected seabed structure (overhead shelf edge still present). Preserve
accepted cliffs, short rickety jetty and delivered entrance improvement. Final played
arrival/turning/escape, broader performance and user visual review remain open. NI-AAA active.

**Historical AAA62 checkpoint — superseded by delivered AAA63 above:** MouthBlend02 smooths the
exterior reflection ray-validity cutoff and removes view-angle depth fades. Retained for
scoped delivery with the actual AAA61 EntranceApron01. Four new parent/instance pairs
(eight packages) remain UNASSIGNED. Fresh8136 verified exact saved544 hashes, graphs and
parents.19static captures plus8of128motion frames inspected; warmed shore/home repeats
preserve observed depth/home appearance, sampled approach/exit transition is improved.
Initial shore1/home1 frames were unsettled and are superseded, not discarded.
600frame exit ABAB GPU medians14.3191/14.25895/14.30425/14.35035ms;905median draws.
No headset/90Hz/incremental-memory or speedup claim; baseline first phase had168.7ms outlier.
Both owners544/8136 restored exact593actor delivered scene and closed.361protected,
31external,2selectors preserved; production map/package still AAA58. Read
artifacts/islands/island_02/water-mouth-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-water-mouth/README.md).
**Next:** scoped map save of MouthBlend02 plus EntranceApron01, fresh reopen, cook/package,
packaged comparisons/performance and relevant route checks. Preserve AAA58 rollback.
Then wooded-rim coverage and connected seabed detail: overhead shelf edge remains in both
baseline and candidate. Whole-goal played/performance/user-review requirements remain open.
AAA54 jetty already delivered (18.5m,82split/uneven boards); do not shorten again.

**Historical AAA61 trial checkpoint — superseded by AAA62 above:** source/native-export comparison confirmed a real
floor boundary at the entrance (Y50–58m no source hit; Y60m/Z-11.0828m bed).
EntranceApron01 now provides a separate submerged grade to Z-46m. Saved/reopened Blender
source e8b63497be29fb6d48ed5fbb99f3dbf04c0ecdbc8bcfb74b685e2970020a55d4;
64,000 native triangles/UVs exact, maximum normal error .3733degrees. 51 complex collision
probes matched within .000177cm; sampled centre/±5m lanes minimum depth9.366m.
These are not complete aircraft swept-volume or played-taxi checks. Original cliffs intact.
Actual geometry-derived atlas updates76,011raw pixels. Original shader still shows exit
rectangle; Optics06 removes it but flattens aerial water. Grazing07 restores aerial depth
but leaves a faint rectangle. Latest **Grazing08** fades extra correction at view cosine
.30–.45, preserving the inspected aerial depth while smoothing the exit reflection edge.
However, moving exit frame15 STILL shows sharp horizontal mouth transition:
**NI-V60-TRANSITION-01 remains open despite continuous source/native bed and updated atlas.**
Next investigate shader/reflection/region blending on this trial; do not repeat floor-gap
diagnosis or promote the trial. Check moving approach/exit and downward/near-shore clarity.
Read bed-apron-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-bed-apron/README.md).
Source1/four water variants/11saved native packages. Fresh editor17552 verified parents,
graphs, mesh metadata/material/count and exact package hashes. Native19752/17552 restored
the593actor delivered world and closed. Blender852 crashed in libraries.write before
creating a target;18820 recovered via isolated Save As, saved/reopened/exported and closed.
350protected/31external/2selectors preserved; production map58157ad9…/BuiltData148e438f…
and AAA58 package remain current. No owner remains. Ten static views and4of71moving frames
actually inspected. No new performance/package/headset/user acceptance. NI-AAA ACTIVE.
AAA54 shorter, broken-board jetty remains delivered; do not halve it again.
Canonical goal and stages: [NEW-ISLAND-AAA-GOAL](NEW-ISLAND-AAA-GOAL.md).
Resume: [NEW-ISLAND-PROMPT](NEW-ISLAND-PROMPT.md).
Exact seven references: [archive](../reference/new-island-2026-09-13/README.md).
References are **NOT TO SCALE**. Match their appearance and visual relationships while
preserving the measured gameplay envelopes and approximately one-minute flight.

**User decision / NI-D07:** “I am satisfied the island and jetty are in tact.” The user
requests a NEW goal: make the new island and lagoon a AAA game-quality environment that
mirrors the reference images as much as possible. The construction phase is accepted
and superseded by this art goal. Do not resume the former flight-pilot/berth-test queue
before starting art. Unrun historical tests remain unrun; acceptance does not fabricate
passes or establish final visual quality. Use relevant checks for regressions/delivery.

**Latest user direction / NI-D08:** smaller island, cosy enclosed lagoon, and a naturally
formed rock arch as the navigable sea entrance. Six exact later images archived at
docs/reference/new-island-compact-arch-2026-09-13/. This supersedes the wide open horseshoe
and takes priority over canopy placement. Land offshore, taxi beneath the arch to the jetty.
Keep actual aircraft scale; jetty length is superseded by NI-D10 below. Native aircraft envelope is8.24m length x10.5m span
x3.68m height (native/island02-survey-1/aircraft.json), not inferred from reference pixels.

**Latest user direction / NI-D09, 2026-09-18:** “The cliffs look great, please move onto
making the trees, the beach and the water look beautiful too.” Preserve accepted cliffs.
This supersedes the next-action ordering below: progress trees, beach and water together,
then supporting jetty/camp. Cliff approval does not complete NI-AAA.

**Delivered AAA54 / NI-D10 — half-length rickety jetty; retained AAA53 surface work included.**
User requested much more haphazard/broken wooden boards and about half the length.
Nominal overall37m→18.5m; deck26→13m/link11→5.5m.82jagged split/uneven boards,
12full-size barrels,8fenders; same fixed world shore hinge. Anchor island-local[0,225,0].
[Review/evidence](../audits/new-island/2026-09-20-rickety-jetty/README.md).
Read jetty-shape-v002/AUTHORING.md. Source1/native1,30,736triangles/UVs exact;
source6cdd6166cd707cb97e63b621221bd9574bbafdbfdab4eb1d8602fd7ef897f8e8.
Native4844/fresh13644 verified and closed.64static contacts and13.0056s/64sample actual
PIE floating motion passed;4.99794cm bob range, shore endpoints synchronized.
264protected/31external exact; only jetty transforms/2mesh references changed fromAAA53.
AAA53 wood/barrel materials retained, including scanned roughness and corrected normal basis.
Map9e17b375e9a8bb47fac76df86b4db3fc4cbafb8c570a6a5d74cab9d15c27b583.
BuiltData148e438f... unchanged. Home/cliffs/trees/beach/water/combat preserved; noC++/BPchange.
At the AAA54 checkpoint, both launchers selected **D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows**.
Package SHAfc6357eadb67baf8082f660ac3de1e8b1cf886fd4ef69d0099a2d95a6b40a998; source/cook/archive/startup verified.
Packaged600frame mono views: jetty_overview 5.0903 ms; jetty_deck 4.7422 ms; jetty_shore 9.5161 ms.
554raw records /29actually viewed images retained, including AAA53 rejected material attempts.
No played character walk, seaplane berth, headset or final user/AAA approval. NI-AAA ACTIVE.
Scoped proof: gates/mcp/aaa54-jetty-shape-checkpoint/checkpoint-head-verified.json.

**Delivered AAA55 — camp canvas finish; NI-AAA remains active.**
Cloth02 removes the broad padded-looking bump and visible weave interference. Subtle
directional creases remain. Exactly one camp canvas binding changed across the 593-actor
world; geometry, collision, other materials, home island and combat are unchanged.
Cloth01 was rejected as too flat and remains unassigned. Source 0 / native 2 of 3.
The user's half-length rickety jetty from AAA54 is retained exactly.
[Review/evidence](../audits/new-island/2026-09-20-camp-cloth/README.md).
Read camp-finish-v001/AUTHORING.md. Six peg ground checks match source within 0.001106 cm;
129 tent hem points are buried 1.538–2.054 cm in the current beach. No seating edit needed.
48 moving native frames retained, three inspected. Same-camera 600-frame ABAB GPU medians
7.20155 / 7.2245 / 7.34325 / 7.1035 ms, 429 draws each; no overall speedup claim.
Native 19284 and fresh 21668 saved/reopened and closed. 266 protected / 31 external files exact.
Map 5be8b5fdfacf5684fd1e4b2f0036ac99f7408f81403c5a47bb60d21ddcf302fd; BuiltData 148e438f… unchanged.
At the AAA55 checkpoint, both launchers selected **D:/SeaplaneVR-Builds/new-island-camp-cloth-2/archive/Windows**.
Package SHA ab15dfb742a1df9cb211d5fb6b8e87c52774bdadad0b3e1d37e5fa2d0058ad2d; full source/cook/archive and startup verified.
Packaged 600-frame mono views: camp_close 4.8425 ms; cloth_detail 4.3827 ms; beach_to_water 11.0643 ms.
202 raw evidence records / 14 actually viewed images retained.
Raised seams, bedroll ends and overall tent silhouette remain simplified at close range.
This pass does not establish final AAA quality, played arrival or headset acceptance.
All owners released. Scoped commit proof: gates/mcp/aaa55-camp-finish-checkpoint/checkpoint-head-verified.json.

**AAA56 reviewed:** Integrated moving approach, lagoon arrival and full aerial orbit;
parent `127d3f900bfa9e57b8b6b8eda25df62ad40cf51d`. Prior turn PROGRESS (Cloth02 delivery);
this turn PROGRESS in visual diagnosis, no new art candidate. 194 native frames retained,
13 actually inspected; 405 raw records archived. Read arrival-review-v001/AUTHORING.md
and docs/audits/new-island/2026-09-20-arrival-review/README.md. All 593 actor records exact;
268 protected / 31 external files and both selectors byte-exact. Source 0 / native 0.
Owner 8896 restored camera/settings and closed; no remaining owner. AAA55 map/package
remain current. These editor camera paths do not establish played arrival or final approval.

**AAA57 prototype checkpoint:** PROGRESS; parent5ca179552984cebcafc90b1bf2423086cf00a52a.
NI-V56-WATER-01 traced to engine specular outside the interior reflection mask. Foam,
normal-depth and refraction controls did not fix it. Saved unassigned Exterior04Live adds
local exterior-cliff reflections and resolves03's proxy-boundary cutoff in inspected
approach samples. Five diagnostic comparators / four exterior revisions; source0. Do not
reset their history or claim delivery.22trial packages explicitly saved;115original graph
nodes/textures/parameters preserved by enumerated scope proof. Read water-band-v001/AUTHORING.md
and docs/audits/new-island/2026-09-20-water-band/README.md.259motion frames/32viewed images;
671raw records retained. Native24824/23968 restored original scene and closed; no owner.
268protected/31external and both launchers exact. AAA55 map/build remained authoritative at the AAA57 checkpoint; AAA58 below supersedes it.
C-space failure recovered with D-backed trial/historical asset storage, byte-exact at the
same logical paths; storage receipts retain recovery details. NI-V57-EXIT-01: rectangular
sky-reflection patch through arch is present in original and candidate exit views.

**Delivered AAA58 — exterior entrance reflections; NI-AAA active.**
Validated the existing Exterior04Live prototype without adding another art revision.
The frontal entrance now reflects cliffs instead of the pale engine-sky strip. The
sea material binding is the only change across593actors; all geometry/collision,
home island, accepted cliffs, shorter rickety jetty, foliage and combat are preserved.
Read water-delivery-v001/AUTHORING.md and [review](../audits/new-island/2026-09-20-water-delivery/README.md).
Native8984 and fresh21204 verified/saved/reopened and closed.268protected/31external exact.
Fresh home/arch/aerial/oblique/exit pairs and150motion frames reviewed in selected samples.
First candidate home frame was shader-not-ready; warmed repeats are the comparison.
600frame entrance ABAB GPU14.4766/14.39205/14.3964/14.5249ms;830median draws each.
Translucency0.2336/0.2457/0.2335/0.2468ms. Both materials resident; no incremental-memory,
speedup or90Hz/headset claim. Full shader history remains source0/controls5/exterior4.
Map58157ad960fdcead825f272b142d1b39846a27d980a5f27c23448c9664aaf3e5; BuiltData148e438f… unchanged.
Both launchers select **D:/SeaplaneVR-Builds/new-island-water-exterior-1/archive/Windows**.
Package SHA8f0c76398f1d8e9e8f63513291c48af19aee240118043def7b175d1b9f2f20b4; full source/cook/archive and startup verified.
Packaged600frame mono views: home_water 12.672ms; arch 9.0982ms; inner 9.7464ms; exit 8.2453ms.
424raw records/26actually viewed images retained; all owners released.
Ten older asset directories relocated byte-exact to D with editors closed; original
logical paths preserved by junctions. See storage-before/after receipts. No asset edits there.
NI-V57-EXIT-01 persists: rectangular sky reflection through arch, with a dark candidate
wedge outside opening. Side-coast shelf bands remain. No final water/AAA/user acceptance.
Scoped proof: gates/mcp/aaa58-water-delivery-checkpoint/checkpoint-head-verified.json.

**AAA59 diagnostic checkpoint — exit-water outline unresolved; NI-AAA active.**
Parent38c18a43960cf99d32a7e222206c802fbaaf0a24. Previous turn PROGRESS (AAA58 delivery).
This pass narrows diagnosis but has no acceptable art candidate: source0/art0/controls10.
Read water-exit-v001/AUTHORING.md and [review](../audits/new-island/2026-09-20-water-exit/README.md).
InteriorOff, Unprojected, ColumnOptics, EngineOff, RefractionOff, OpaqueOptics,
DepthConstant, ExteriorOff, RawDepthConstant and EmissionFlat all leave a hard outline.
Some change its colour or reflection content. None establishes the root cause or a fix.
20trial packages explicitly saved, compiled without errors and verified unassigned.
22native static captures,71baseline exit-motion frames;20images actually inspected
(14scene stills,5motion samples,1native cube thumbnail). 271raw records archived.
The outline expands as the camera nears the arch; later open-water samples lack it.
Initial near Original cliff textures were less resolved; compare gross outline only.
Per-pixel fog True, SSR False; unsupported fog property names recorded, not mutated.
Native15736 restored original scene/camera/settings and closed; all owners released.
All593actor records,290protected files,31external files and both launchers exact.
Map58157ad960fdcead825f272b142d1b39846a27d980a5f27c23448c9664aaf3e5;
BuiltData148e438f… unchanged. AAA58 playable build remains selected, including the
AAA54 half-length rickety jetty. No repackaging, played/headset/performance or art acceptance.
Scoped proof: gates/mcp/aaa59-water-exit-checkpoint/checkpoint-head-verified.json.

**AAA60 local-water prototype checkpoint — PROGRESS; NI-AAA active.**
Parent1f86a9e9b86450765e3790d770f6e12d0cf3865a. Previous goal turn PROGRESS: restored
the diagnostic preview and verified the delivered half-length jetty; no new jetty edit.
Source0 / diagnostic controls14 / art candidates6. Latest AtlasOptics06 is saved but
UNASSIGNED, not approved for delivery. Read water-exit-v002/AUTHORING.md and
[review](../audits/new-island/2026-09-21-water-optics/README.md).
Depth/opacity/emission probes expose the same outline as the hidden-water scene.
Consistent local bathymetric depth plus complete long-path extinction removes the
straight-sided exit panel in inspected prototype views. Neither change alone suffices.
05 limits correction to lagoon/passage and preserves exterior shore detail;06 lowers
excess body scattering. However, the lagoon still loses depth/clarity compared with
the original, and motion shows an abrupt mouth transition. Do not ship this tradeoff.
NI-V60-TRANSITION-01: retained atlas centre samples jump from11.60m at localY60m to
45m atY55m;45m is the uncovered fallback (coverage false atY50/55, true atY60/65),
NOT a new measurement of actual native geometry. Inspect source/native bed next.
NI-V60-CLARITY-01: recover the original bowl depth/shading while fixing the exit panel.
40trial packages compiled/saved; fresh editor18088 verified every graph and parent.
Owners20244/24268/18088 restored and closed.593actor records,310protected files,
31external files and2selectors exact. Production map58157ad9… andBuiltData148e438f…
unchanged; AAA58 playable package still selected, including AAA54 rickety jetty.
78static captures /202moving frames retained;52images actually inspected;
786raw records archived. Moving samples are editor cameras, not played trips.
No new performance, package, headset or user visual acceptance.
Scoped proof: gates/mcp/aaa60-water-optics-checkpoint/checkpoint-head-verified.json.

**Next after AAA61:** Use the saved EntranceApron01/Grazing08 trial to isolate the remaining
shader/reflection/region transition at the arch mouth. Source boundary investigation and
continuous seabed/atlas trial are complete; do not repeat them. Inspect Custom27 projection
and related masks with moving exit/approach, matched aerial and close downward shore views.
Preserve improved clarity, home water and accepted cliffs. Do not promote any trial until
the combined result is coherent, saved/reopened and measured; then package and review.
Continue canopy/seabed detail and integrated played/performance/user review. NI-AAA ACTIVE.

**Delivered AAA52 / CanopySurface01 saved, reopened and packaged.**
Retained close-foliage PROGRESS; NI-AAA ACTIVE, unfinished.
[Review/evidence](../audits/new-island/2026-09-20-canopy-surface/README.md).
Five copied near-leaf materials soften heavy scanned edge relief;18overrides/573trees.
All other593actor fields exact.1,162plants, geometry/LODs/roots, textures, mask coverage,
crown shading and wind retained. No new texture samples. Source0/native1of3.
249protected/31external hashes exact; master/18tree derivatives/grass unchanged.
Accepted cliffs, shoreline, beach/water/sky, jetty, home and combat preserved.
Read canopy-finish-v001/AUTHORING.md; no C++/BP or Blender asset changes.
Close/mid/canopy pairs, unlit/bowl/fresh and3samples each of2x39motion frames viewed.
Editor600frame ABAB GPU20.5506/20.59265/20.8021/21.06755ms; draws773/773/773/780.
No invariant cost/speedup/90Hz claim. Save23464/fresh7096 verified and closed.
Mapf10e006451de280c7124b4aabca7691744685ec504174fbc4bcc0ae261472d8a; BuiltData148e438f... unchanged.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-surface-1/archive/Windows**.
Package SHA60374825c96f8d588b8612375f49b4f1b40504bae03053338e8d3cdd93c139d9; source/cook/archive/startup verified.
Packaged600frame mono: pilot_close 10.6931 ms; canopy_detail 10.8257 ms; bowl_waterline 8.9753 ms.
No played flight/taxi/firing, headset or user final approval. All owners released.
274raw records /18viewed images retained.
Scoped proof: gates/mcp/aaa52-canopy-finish-checkpoint/checkpoint-head-verified.json.

**Delivered AAA51 / ShorelineForm01 saved, reopened and packaged.**
Retained local shoreline PROGRESS; NI-AAA ACTIVE, unfinished.
[Review/evidence](../audits/new-island/2026-09-20-shoreline-form/README.md).
Gentler beach bank:1136 vertices /2533 faces, -.168463/+ .467934 m; 693 stones reanchored.
Source SHA 58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5; full source saved/reopened/exported.
Only terrain mesh, dependent water material and measured stone Z shifts differ across
593 actors. All other fields exact except<=6.67e-16 changed-instance decomposition noise.
239 protected /31 external hashes exact. Accepted cliffs, trees/wind, grass, sky, jetty,
home, combat and central route/turning faces preserved. Source 1/native 1 of 3 trials.
Vertex height thresholds are not exact surface boundaries; read shoreline-form-v001/AUTHORING.
2,985,174 imported triangles exact; UVs/colors preserved. 45 paired protected collision
controls exact; 82 changed bank rays within 0.000937 cm of source. No new C++/BP work.
Close/profile/float pairs, beach/aerial/fresh plus 3 motion samples viewed. 42 frames retained.
Save 24884/fresh 23816 verified and closed. Map e65a4c147603b9ea5521c0c92f543134fdda2fc3db15637c4c98d68ff1e753ed.
BuiltData 148e438f... unchanged. At the AAA51 checkpoint, both launchers selected
**D:/SeaplaneVR-Builds/new-island-shoreline-form-1/archive/Windows**.
Package SHA fe9d5f111a4836458b3a959f3c25cc1bdc776f4cab5db29709c65d08d7a66b9f; full source/cook/archive and startup verified.
Packaged 600-frame mono timings: shore_close 9.8366 ms; shore_float 6.2023 ms; beach_to_water 11.1043 ms.
No speedup, full AAA, played arrival/firing or headset acceptance. All owners released.
267 raw records /17 viewed images retained.
Scoped proof: gates/mcp/aaa51-shoreline-form-checkpoint/checkpoint-head-verified.json.

**Delivered AAA50 / MineralBeach02 delivered over AAA48 and existing combat.**
Retained close-beach PROGRESS; NI-AAA ACTIVE, unfinished.
[Review/evidence](../audits/new-island/2026-09-20-beach-edge/README.md).
Rounded scanned grains embedded in dry sand replace coarse shell/crackle fragments.
Two terrain sand bindings only; all other 593 actor fields exact. Eight assets saved,
including rejected MineralBeach01 unassigned; source 0 / native 2 of 3 trials used.
231 protected / 31 external hashes exact. Accepted cliffs/materials, trees/wind,
wet-sand nodes, submerged sediment, water/sky, geometry and navigation preserved.
Master / 18 tree derivatives / BeachTufts02 exact. Read beach-edge-v001/AUTHORING.md.
Save 16756 / fresh 12612 verified and closed. Map 68b704f085a894c628303998f496e4669dfe36bcb1e13f5941af6d20a7671afd.
BuiltData 148e438f... unchanged. Native close/detail/beach/float pairs plus fresh close
viewed. 42 motion frames retained; 003/021/040 inspected. ABAB 600-frame GPU
13.74205/13.8271/13.7132/13.824 ms, 927 draws: +0.08505/+0.1108 ms paired increase.
Three packaged 600-frame mono views: shore_close 9.8657 ms; shore_float 6.2111 ms; beach_to_water 11.1043 ms.
At the AAA50 checkpoint, both launchers selected **D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows**.
Package SHA 63c6b94b447445bce93df95ba87bc09335972f1dfb945eda5983db77dc0cc438. Full source/cook/archive, beach/sky/water
dependencies and normal player/aircraft/gangway/rival startup verified. Prior archives
preserved. No final AAA, played arrival, firing or headset-performance acceptance.
All owners/listeners released. 211 raw records / 18 viewed images retained.
Scoped commit proof: gates/mcp/aaa50-beach-edge-checkpoint/checkpoint-head-verified.json.

**Historical next after AAA52 (superseded by NI-D10 above):** Progress the supporting jetty/camp finish from this delivered scene. Fresh float-height,
deck and camp views should identify the largest remaining close-detail gap in wood,
barrel paint, rope and ground contact. Read jetty-finish-v001/AUTHORING.md first: curved
barrel/rope normals are already corrected, so do not repeat that change. Inspect current
material slots, textures and density before a bounded copied material/source correction.
Keep jetty dimensions, barrels, walking/collision, motion and shore-link contracts exact.
Preserve accepted cliffs, current improved trees/wind/CanopySurface01, ShorelineForm01,
MineralBeach02, grass, sky, water level and route envelopes. Broad underwater sediment
variation and shaded crown/aliasing/shadow cost remain open. Do not repeat rejected
reflection refresh/global radiance/disconnected rocks or leaf-collapse/extraLOD/backface
normal flips. ReefBed02 remains parked at source2/3,native3/3. Integrated user/played/stereo
review is still open. NI-AAA stays ACTIVE.

**Previous AAA49 / reflection refresh rejected; AAA48 was retained.**
Investigative PROGRESS: matched-time evidence redirects work to shoreline integration.
[Review/evidence](../audits/new-island/2026-09-20-water-sky/README.md). NI-AAA ACTIVE.
One refresh of six 1024-pixel cube faces tested against Reflection10; same-time pair shows no useful
visible improvement. Original593actor fields restored;223protected/31external exact.
Eight compiled assets saved unassigned; no map/package/launcher changes. Unreal19884
closed and all owners/listeners released. Read water-sky-v001/AUTHORING.md.
TextureObject bindings now verified directly; common graph signature omits those fields.
53raw records/six viewed images retained. Source and AAA48 map/sky remain exact.
Proof: gates/mcp/aaa49-water-sky-checkpoint/checkpoint-head-verified.json.

**Delivered AAA48 / RegionalSky01 delivered over AAA45 and existing combat.**
Retained visual PROGRESS; NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-sky-composition/README.md).
Fuller photographic cumulus improves the lagoon/beach composition. Three new assets and
one SkyDome binding; all other593actor fields exact. Original sky branch remains at home
and low horizon; regional blend1.1–2.1km, photographed sun aligned to unchanged native sun.
220protected/31external exact. Accepted cliffs/materials, trees/beach/water, navigation and
combat preserved. Master/18tree derivatives/BeachTufts02 unchanged. No source geometry edits.
Save23504/fresh18968 verified/closed. Mape90f0b455fc1c156918356d2b2119aef36505b70a6c53548f2fc766d0653dd70; BuiltData148e438f... unchanged.
Read sky-composition-v001/AUTHORING.md. Three native pairs, whole-island/fresh bowl viewed;
84motion frames retained,000/028/056/083viewed. Native ABAB600frame GPU13.8925/14.2463/
14.0154/13.96525ms,1037draws each. No material measured regression; no stereo claim.
Four packaged600frame mono views: beach_to_water 11.2578 ms; bowl_waterline 8.9191 ms; offshore_approach 7.6748 ms; home_sky 14.9463 ms.
Both launchers select **D:/SeaplaneVR-Builds/new-island-sky-composition-1/archive/Windows**.
Package SHA31b0dadd3dca1ae11768e77f81325fa8b683e20361f31851c30f8980cb584b0f. Complete source/cook/archive, sky dependencies and normal
player/aircraft/gangway/rival startup verified. PriorAAA45/combat archives preserved.
All owners/listeners released. 283raw records/16viewed images retained.
Scoped commit proof: gates/mcp/aaa48-sky-composition-checkpoint/checkpoint-head-verified.json.

**Historical next after AAA48 (superseded above):** Compare the saved sky, water reflections and shoreline together at beach and float
height against compact references1/6. Inspect the actual water graph, normal and
reflection inputs before any new preview; diagnose the remaining uniform turquoise
surface and broad submerged slab shapes. Keep water level, transparency safety and home
appearance intact. Do not restart rejected rock scattering or global brightness tuning.
The ReefBed02 study remains parked at source2/3/native3/3. Fine foliage aliasing, close
canopy cost and reference-like seabed structure remain unresolved. Preserve accepted
cliffs/materials, current trees/wind, beach/jetty/camp, combat and navigable arch.
Normal-play/user visual review and final performance delivery remain.

**Rejected AAA47 / ReefBed02; AAA45 remains delivered.**
NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-reef-bed-02/README.md).
Twenty scanned ledges in three patches have better fractured shapes but read as isolated
bright decorations. Ambient fill 0.5 and 0.1, compared at identical poses, both rejected.
Source/native counters are 2/3 and 3/3; park this scatter/material study. All 593 original
actors and 599 shore stones restored; 219 protected / 31 external file hashes exact.
Original mesh, material and textures are exact. One saved unassigned trial material;
no map save, package or launcher change. Blender 23176 and Unreal 16260 closed; all
owners/listeners released. Rejected source b0c0a3ac... is NOT production. Normal discrepancy
diagnosed against original FBXs; all four native LODs pass unchanged precision thresholds.
Read reef-bed-v002/AUTHORING.md. Retained 76 raw entries and 11 viewed images.
Checkpoint proof: gates/mcp/aaa47-reef-bed-checkpoint/checkpoint-head-verified.json.

**Next:** Inspect the sky and lagoon together in restored beach/shelf and home views,
against compact references 1/6. Current SkyDome uses MI_Sky_Island; no cloud actor was
observed. Inspect its live parent, texture and UV coverage before any change. The historical
photographic-sky audit already records pale blue with little visible cloud detail; current
parameters still need inspection. Determine why this coverage remains featureless at the
new island. Preserve sun/exposure, approved cliff materials, home appearance and all current
beach/tree/water bindings. If supported, prepare an isolated sky preview, compare both
islands, measure cost and retain only an improvement. Do not reset the seabed counters,
repeat ambient tuning or revive global water brightness controls. Natural seabed integration
remains unresolved.

**Rejected AAA46 / ReefBed01; AAA45 remains delivered.**
Turn FAILURE after source/native1/3 seabed study. NI-AAA ACTIVE and unfinished.
[Diagnosis/evidence](../audits/new-island/2026-09-20-reef-bed/README.md).
278new pieces/18clusters passed source/native pose/route/depth checks but actual oblique
and close views show dark flattened discs and separated spot clusters. Rejected before
map save. Original599stones/all593actor fields restored exactly;216protected/31external
hashes exact. No native packages changed. Blender13960/Unreal14688 closed; all owners
and8000/9876listeners released. Production map29e95a86... and both launchers AAA45.
ReefBed01 is retained rejected source only, SHA9c2abc3d...; never promote it. Initial
lazy-matrix sidecar failure independently repaired without rewriting source. Read
reef-bed-v001/AUTHORING.md. 49raw records/5viewed images retained (one data plot).
Checkpoint proof: gates/mcp/aaa46-reef-bed-checkpoint/checkpoint-head-verified.json.

**Next:** same seabed study, source/native1/3 already used. Prepare a SMALL source-led
pilot of angular fractured bedrock and sand gaps, with separate native groups/material;
do not enlarge smoothed shore-pebble prototypes again. Inspect available source rocks
first. Current grain uses24cm projection and strong depth attenuation, no ambient fill;
diagnose on the small pilot before full distribution. Keep599shore stones exact and
use actual3000sample survey/vertex route19m/turn34x31m masks. Parent must be accepted
BeachStones01 master2669dafe..., not rejected ReefBed01. Preserve18tree derivatives,
BeachTufts02, accepted cliffs/materials, water, combat and navigation. Judge real pixels
before performance/save/reopen/package. Broader canopy/beach/water and final review remain.

**Delivered AAA45 / BedBounce01, over AAA44 and existing combat.**
Retained lagoon PROGRESS; NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-lagoon-volume/README.md).
Shaded sand more readable through water. Sea-hidden controls show broad dark shapes
follow actual lit seabed/direct shadows. Two duplicate ground parents gain textured
underwater ambient fill;3slots1/3/4 only. All original graph nodes/settings/parameters
exact. Dry emission zero. Water/cliff materials unchanged; full593actor scope exact.
212protected/31external exact, current trees/wind/grass/stones and all navigation retained.
Save15660/fresh5752 verified and closed. Map29e95a86cb6ca0404e192e08de6ce24ca6b10094850e40c2ed553a21b9245761; BuiltData148e438f... unchanged.
Master/18tree derivatives/BeachTufts02 unchanged; read lagoon-volume-v001/AUTHORING.md.
Four native pairs inspected;42motion frames retained,003/021/040viewed. ABAB600frames
GPU13.4845/13.12905/13.07335/13.03585ms,743draws; no measured increase/speedup claim.
Four packaged600frame mono views: interior_oblique 11.5466 ms; bowl_waterline 8.8791 ms; shelf_detail 6.8352 ms; home_water 12.715 ms.
Both launchers select **D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows**.
Package SHA2563256e898a56e00991f9ff8526dc11e0b2b9c8e86c71ebf4e7f981e389e182489. Complete source/cook/archive and initial player/
gangway/24-part rival startup verified. Prior44/combat archives intact. No played/VR claim.
All owners/listeners released. 209raw entries/20viewed images retained.
Scoped commit proof: gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-head-verified.json.

**Next:** compare broad underwater floor structure with the references. Inspect current
Blender floor/materials and route/depth masks before a source-led limestone/sand variation
pass outside taxi/turning envelopes. Do not repeat global brightness controls; direct
cliff shadows are legitimate. Then judge canopy/beach/water together. Preserve approved
cliffs/materials, current trees/wind, beach contact, entrance fix, combat and navigation.
Fine foliage aliasing, close foliage cost, normal-play/user review and final VR remain.

**Delivered AAA44 / ColumnExtinction02, over AAA43 art and existing combat.**
Retained water PROGRESS; NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-lagoon-readability/README.md).
Entrance foreground angular opacity boundary removed. Custom22 uses destination
bathymetry column depth; all other graph fields/settings/parameters and7Time edges exact.
One GEN_Sea material assignment; all other593actor fields exact including Guns.
210protected/31external files exact. Trees/wind,283beach/4606upper grass,1855dry/599
submerged stones, accepted cliffs AND materials, jetty/home and navigation preserved.
Source master/18tree derivatives/BeachTufts02 unchanged. Read lagoon-readability-v001/
AUTHORING.md and saved-manifest.json. Save1796/fresh24484 verify map
b08c97f54cd73c2c059c80e5928e46daca3ec28ca662acf976b03eb267068f1e; BuiltData148e438f... exact.
Five fixed-time water pairs, live/fresh entrance viewed;41motion frames retained,
only003/022/039viewed. ABAB600frame GPU19.1478/19.2716/19.28255/19.32335ms,
water~.202ms and917draws; no attributable water-cost increase or headset acceptance.
Four packaged600frame mono views: entrance_taxi 10.197 ms; lagoon_overhead 10.2379 ms; shelf_detail 6.9135 ms; home_water 12.714 ms.
Both launchers select **D:/SeaplaneVR-Builds/new-island-lagoon-readability-1/archive/Windows**.
Package SHA2563da6b93a35d59d0099a6175fc7c127edc2688774b867618bea715e2c538af40d. Full source/cook/archive and initial player/
gangway/24-part rival startup verified. Previous43/combat archives intact. No played/VR claim.
All owners/listeners released. 250raw entries/27viewed images retained.
First frozen capture transient excluded; diagnostic frozen01 never assigned for production.
Scoped commit proof: gates/mcp/aaa44-lagoon-readability-checkpoint/checkpoint-head-verified.json.

**Next:** inspect current interior waterline/overhead against compact references1/6;
distinguish remaining flat/dark water areas from legitimate reflections/shadows before
a different correction. Preserve this entrance fix, approved cliffs, complete trees/wind,
beach contact, combat/navigation. Then review canopy/beach/water cohesion. Do not repeat
AAA35 broad reroutes, AAA42 rejected controls or default to another grass micro-adjustment.
Fine foliage aliasing, close foliage cost, normal-play/user review and final VR remain.

**Delivered AAA43 / BeachTufts02, over AAA41 art and existing aerial combat.**
Retained art PROGRESS; NI-AAA unfinished. [Review and evidence](../audits/new-island/2026-09-20-beach-tufts/README.md).
283 beach tufts gain two shorter rotated scanned clumps. Five mesh bindings only;
all poses, materials/collision and all other 593-actor fields exact, including Guns.
1,162 plants/current wind, 4,606 upper grass, 1,855 dry/599 submerged stones, accepted
cliffs AND materials, jetty/home, water/depth/navigation preserved. 205 protected and
31 external files exact. No combat implementation included in this scoped art commit.
Source BeachTufts02 SHA256 747b3c14e1c66e60952df0a6b257a00fed815c744f7697daad784057a6d54bc3.
Full BeachStones01 master and 18 tree derivatives unchanged. Read
artifacts/islands/island_02/beach-tufts-v002/AUTHORING.md and saved-manifest.json.
20 LODs pass triangle/UV/normal fidelity; all 31,635 blade roots beneath sand.
Save 11688 / fresh 2064 verify map SHA256 1d597849a8f1335d3b0940024bf112eef1bc512dce5f855671bd4bc678b32970.
BuiltData148e438f... exact. All GPU/build owners and MCP listeners released.
44 native motion frames retained; only 3/23/40 viewed. Close ABAB600-frame GPU medians
7.3125/7.11815/7.12235/7.07460 ms; no measurable increase or claimed speedup/VR acceptance.
Packaged 600-frame mono views: contact_close 3.8308 ms; grass_mid 4.1103 ms; bowl_waterline 8.8628 ms. Three actual images inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-tufts-1/archive/Windows**,
including delivered combat. Previous aerial-combat-1 archive preserved.
Package SHA256 f287004ab46c9529cefff513a56e4f322d7be29ef5b47305997d858e11c059d1. Full source/cook/archive checks pass after runtime;
player/gangway startup and 24-part airborne rival initialize. No played/firing/VR claim.
239 raw entries / 15 actually viewed images retained.
Scoped commit proof: gates/mcp/aaa43-beach-tufts-checkpoint/checkpoint-head-verified.json.

AAA42's six water controls and BeachTufts01 widening rejected/unassigned. No production
water change; do not repeat. First broad timing restore failed on no-op SetStaticMesh;
explicitly repaired and excluded, corrected close ABAB passes. Fine blade aliasing remains.
[Water investigation](../audits/new-island/2026-09-20-water-radiance/README.md).

**Next:** fresh integrated aerial/entrance/waterline/beach/foliage comparison against
the exact references, then fix the largest visible trees/beach/water gap. Do not default
to another grass tweak or rejected water control. Preserve current complete trees/wind,
beach grounding, accepted cliffs AND materials, combat and all navigation. Arch reflection,
fine grass aliasing, close foliage cost, integrated user/played and final VR evidence remain.
User resumed after combat release. Goal API is now ACTIVE; NI-AAA remains unfinished.

**Delivered AAA-41 / BeachContactAO01, from verified 109ef903.**
Retained art PROGRESS; NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-beach-occlusion/README.md).
1,855 dry stones gain source-derived sand contact AO plus restrained lower-face shading.
Seven material overrides only (3 terrain / 4 stone), 6 saved packages; 593 actors otherwise exact.
Original master / 18 tree derivatives,1,162 plants / current wind,599 submerged stones, accepted
cliffs AND materials, jetty/home, water/depth and navigation exact.199 protected files
and7 unrelated edits verified. Full master remains BeachStones01 SHA2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192.
Supplementary CUDA02bake is isolated; read beach-occlusion-v001/AUTHORING and saved-manifest.
Save 8032 / fresh 14960 mapcf71ff6d4459a3053715541c26547661c98558dc4fc1b4615400c055d12b2980; BuiltData148e438f... exact.
Native 44 motion frames retained; only 3/23/41 viewed. ABAB 600 frames per phase GPU
8.2714/8.23395/8.27165/8.27550ms,496 draws each; no meaningful measured cost increase.
Packaged 600-frame mono views: contact_close 3.8164ms; beach_detail 6.4072ms; bowl_waterline 8.8105ms. No played/headset/final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-occlusion-1/archive/Windows**.
Package SHA2d8d98676fc7579c142f11a262ca38f9aa56010ec647458a4fd523de59c70aff; prior BeachStones01 archive retained.
Source/cook/archive/startup and fresh render pass. All owners/listeners closed.
239 raw entries / 16 actually viewed images retained.
OptiX01 and sampler-limit native preview explicitly rejected, never promoted; successful
CUDA02/shared-sampler retry retained. Source-registration all 1,855 centres passes.
Relocated 31 completed build / 5 runtime receipt directories to D:; hashes / original paths exact.
Scoped commit proof: gates/mcp/aaa41-beach-occlusion-checkpoint/checkpoint-head-verified.json.

**Next:** prioritize arch-water reflection in a fresh integrated reference comparison.
Inspect actual reflection path and previous AAA13/AAA35 failure history before a different
destination-only correction. Thin beachgrass and close foliage cost remain open.
Preserve current beach grounding, accepted cliffs AND materials, full trees/wind,
Sediment03, rounded stones and all navigation. No further stone subdivision/contact-bake
loop or repeated failed water controls. Integrated user/played review still required.

**Delivered AAA-40 / BeachStones01, from verified ac48489c.**
Previous AAA39 and this pass classified retained art PROGRESS; NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-beach-stones/README.md).
Four dry pebble prototypes gain softly abraded outlines,168->672triangles each.
All1855placements exact;626990source vertices checked and every stone intersects sand.
Other6654source objects,599submerged stones, current18tree derivatives/wind exact.
Only four native mesh bindings change across593actors. All materials/collision,1162plants,
accepted cliffs AND materials, jetty/home, water and gameplay fields remain exact.
Native source positions/topology exact; max normal error0.36705degrees.
Read shore-contact-v002/AUTHORING.md and saved-manifest.json before resuming.
MasterBeachStones01 SHA2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192.
Save8836/fresh5676 verify map91eea4049266c9e4bd4eb7a987c876600c2ab3bfbe109935a8d7161a96c6d3cf.
BuiltData148e438f... exact.195protectedfiles and7unrelated edits exact; all owners closed.
42motionframes retained; only3/21/40 viewed. Three packaged600frame mono GPU views:
contact_close 4.1196ms; beach_detail 6.402ms; bowl_waterline 8.8545ms. No A/B, played, headset or final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-stones-2/archive/Windows**.
Package SHA795201aaefe36b815c80e6176f369513caa76ba01a18dc555e40cc42eb2191e8; previous TreeBreeze02 archive retained.
Source/cook/archive/startup checks pass. 200raw entries and14viewed images retained.
Attempt1 failed before cook due to WindowsPowerShell5; attempt2 used hostPS7 successfully.
Scoped commit proof: gates/mcp/aaa40-beach-stones-checkpoint/checkpoint-head-verified.json.

**Next:** integrated beach/lagoon/wooded-rim comparison against the references. Close pebble
ground shading remains weak despite verified geometry contact(NI-V40-01), and beachgrass
looks thin(NI-V40-02). Inspect current destination-only materials/lighting and make one
bounded correction supported by actual views. Preserve accepted cliffs AND materials,
current trees/wind, Sediment03, rounded dry/submerged stones, water depth and navigation.
Arch reflection, close foliage cost and integrated user/played review remain open.
Do not repeat bulky trees, twig pruning, leaf-collapse/extraLOD pilots, wind setup,
dry-stone subdivision or rejected AAA35water controls. No structural seam fix claimed.

**Delivered AAA-39 / TreeBreeze02, from verified b8096a8a.**
Retained art PROGRESS; NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-tree-breeze/README.md).
Gentle coherent motion now covers all21 destination canopy groups/1162plants.
22 copied materials change81overrides only; full leaves, geometry, placement, root
custom data, collision, cliffs/jetty/home and original water remain unchanged.
Roots through local65cm stay fixed; square height weight increases crown movement.
Uniform wave expressions replace costly vertex trig; added world displacement
<=9.487cm, declared10cm, no vertical movement. Original root-contact WPO preserved.
Smaller plants naturally move less under the common source-height weighting.

Native ABAB600frames/phase: first36tree pilot+.2222/.1739ms; uniform pilot
+.1197/.0374ms; full-canopy+.32965/.2811ms GPU,827original/824breeze draw medians.
These are desktop editor comparisons, not90Hz/headset proof. Source and all original
leaf surface outputs remain exact. Close foliage cost remains open.
39frame stationary clips and42frame moving canopy clip retained; only listed samples
were viewed. No whole-clip, played or final AAA acceptance.

Saved by21988, reopened/verified by12916. Map 0b8773cb400135c0fd066819411502c83b367c8c5cb869a0d0a7d9b2ba562df4;
BuiltData148e438f... and WeatheredStones master/18TwigContinuity derivatives exact.
Read tree-breeze-v001/AUTHORING.md and saved-manifest.json before resuming.
All22Breeze02 materials retained;4Breeze01 controls saved but UNASSIGNED.
169 protected files and7unrelated edits exact. All GPU owners/listeners closed.
Both launchers select **D:/SeaplaneVR-Builds/new-island-tree-breeze-1/archive/Windows**.
Package SHA 61f11ca8c41ea76624d5267d067c1e7d2c98a46eee53c454425c41ecd143cced; prior Sediment03 archive retained.
Source/cook/archive and startup checks pass.600frame packaged mono GPU medians:
canopy 10.9128ms, close leaves 12.3069ms,
lagoon 8.8074ms. Three actual packaged images inspected.
374raw evidence entries and19viewed images retained.
Scoped commit proof: gates/mcp/aaa39-tree-breeze-checkpoint/checkpoint-head-verified.json.

**Next:** continue beach/water integration. Fresh close beach/shore/arch views against
the references should locate the remaining jagged rock-base/sand join. Test a bounded
shore-contact dressing or material transition while preserving accepted cliff geometry
AND materials, current wind, Sediment03, rounded stones, water depth and route clearance.
Arch reflection remains unresolved; revisit only with a distinct evidence-backed cause,
not the rejected AAA35depth/mip/normal/specular/fog controls. Keep exact latest source,
map/package and ownership in this block. Do not repeat bulky trees, twig pruning,
leaf-collapse/extraLOD pilots or wind setup. Integrated user/played review remains open.

**Previous AAA-38 / foliage pilots, from verified fc35bf35.**
Previous AAA-37 PROGRESS; this pass diagnostic PROGRESS. NI-AAA ACTIVE.
[Pilot comparisons and restoration](../audits/new-island/2026-09-20-foliage-transition/README.md).
**No production art change retained.** Source/scene/package stay at AAA37Sediment03.
Source and native details: foliage-transition-v001/AUTHORING.md. Read before resuming.

One A01 tree-group pilot retains all35,885leaf components and exact wood.20mm source
trial reduced18.4%triangles. First40mm source had1geometry/784UVflips: rejected.
Guarded source02 has122823triangles and0flips; original near/far models exact.
Source03 removes an IDENTICAL duplicate distant level. All three sources saved/reopened
and exported by official Blender MCP; four native unassigned assets retained as evidence.
Five/four-level transition previews add9draws and paired+.046..+.167ms GPU; no demonstrated
visual/cost gain. Direct near-model control saves.198/.252ms but visibly sharpens close
leaf edges: rejected. **Keep current full leaf detail. Do not roll out these assets.**
Four600-frame ABAB runs are mono editor evidence only. RHIprimitive counter stayed constant
even when visible geometry changed; actual foliage logs show intermediate submissions.
Earlier commentary claiming the model was unused is superseded. No headset/played claim.

593actors/1162plants remain exact; only36A01 mesh bindings were previewed and restored.
Fresh editor24756 verifies original world plus all4saved pilots' native render bytes,
materials, bounds, build/collision settings. All owners/listeners closed.
Map b13c0371df625bd852914286cfeab3ef57939c4d1d14781b1e9574cc8dbb1824;
BuiltData148e438f..., WeatheredStones source and18TwigContinuity derivatives exact.
157protectedfiles and7unrelated edits exact. Both launchers still select
D:/SeaplaneVR-Builds/new-island-sediment-mosaic-1/archive/Windows; no new package.
539raw evidence entries and24actually viewed images retained in195,119,344byte archive.
Only3/20/39 of41baseline-motion frames viewed; no whole-motion certification.
Scoped commit verification: gates/mcp/aaa38-foliage-transition-checkpoint/checkpoint-head-verified.json.

**Next:** a bounded destination-tree wind prototype. Inspect current bark/branch/leaf
materials and per-instance root/height data. Test subtle coherent sway on ONE tree group,
anchored at roots; leaves must stay attached to branches. Use copied destination-only
materials, explicit displacement bounds, actual static/moving views and measured GPU cost.
No wind has been authored. Preserve full leaf geometry, current canopy coverage, Sediment03,
WeatheredStones, ShelfFairing, accepted cliffs/jetty, home and original water. Do not repeat
these leaf-collapse/extraLOD controls, bulky-tree replacement, twig pruning or AAA35water
controls. Shore join, arch reflection and integrated user/played review remain open.

**Previous AAA-37 / Sediment03, from verified c3efb8eb.**
AAA-36 PROGRESS; this pass retained art PROGRESS. NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-sediment-mosaic/README.md).
Smaller irregular gravel deposits and fine sand replace the coarse uniform seabed mix.
Sediment01 rejected as too sandy; Sediment02 superseded to restore original shallow fade in Sediment03.
Only two copied weight nodes and three terrain material overrides change across 593 actors.
All 1,162 plants, 599 stones, geometry/collision, water, cliff/jetty/home and gameplay exact.
Six matched original/final close/beach/broad images inspected. Motion3 has 43 frames;
only 3/21/40 viewed. Jagged rock-base join remains; no seam fix or whole-motion approval.

Stage sediment-mosaic-v001; native SedimentMosaic_V1Trial; read AUTHORING.md.
Author 16804 / fresh 24624 verify/save/reopen/close. Map b13c0371df625bd852914286cfeab3ef57939c4d1d14781b1e9574cc8dbb1824.
BuiltData 148e438f... and WeatheredStones source/tree derivatives exact. Twelve copied
assets retained; only four Sediment03 assets bound. Originals and rejected trials preserved.
Internal Pattern03 selection key means NEW Sediment03 mapping in prepared3.json.
Current source/cook/archive/startup checks pass; both launchers select
**D:/SeaplaneVR-Builds/new-island-sediment-mosaic-1/archive/Windows**.
Package SHA a3a6da82346d6d8ee7d86a005d9f0ac47d29a9043bd5600199f7b396247d8f93; previous WeatheredStones archive retained.
Packaged 600-frame mono GPU medians: stone_close 5.2643 ms,
reef_broad 8.2366 ms, beach_detail 6.1661 ms.
Three packaged images inspected. No controlled A/B timing, played or stereo approval.
Prior close-foliage 12.1262 ms remains unresolved; desktop timings are not 90 Hz headset proof.
157 protected file hashes and seven unrelated edits exact. No live GPU owners/listeners.
276 raw evidence files and 21 actually inspected images retained.
Scoped checkpoint verification: gates/mcp/aaa37-sediment-mosaic-checkpoint/checkpoint-head-verified.json.

**Next:** return to current foliage readability and cost. Fresh close/canopy/waterline
views plus finite native camera motion should identify whether remaining fine twig/leaf
artifacts come from alpha coverage, LOD switching or geometry; make one bounded correction
from evidence and measure it. Preserve accepted canopy coverage and current Sediment03,
WeatheredStones, ShelfFairing, cliffs, jetty, original water and home. Do not redo bulky-tree
replacement or twig cleanup, or repeat AAA-35 water controls. Low shore join, arch reflection,
close foliage cost and integrated played/user visual review remain open. NI-AAA not complete.

**Previous AAA-36 / WeatheredStones01, from verified d058ca06.**
AAA-35 classified diagnostic PROGRESS; this pass retained art PROGRESS. NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-weathered-stones/README.md).
599 submerged stones retain exact placements, materials and NoCollision; only four
mesh bindings differ across all 593 actors. Four local smoothing passes and smooth normals
remove harsh layered edges, retaining 572 triangles per prototype. All 1,162 plants exact.
Source WeatheredStones01 saved/reopened by Blender 17688, SHA baee5031a31f98707f97eb21abb4110718678dcce4764d78992bf5973d67bf68.
7,910 other source objects exact; 172,512 stone vertices contact/submergence checked.
Native source positions/topology exact; maximum packed-normal error 0.35412 degrees.
Six matched close/shelf/beach images and 3/21/40 of 43 motion frames inspected; whole motion
sequence not certified. Uniform gravel, some dark stone contrast and arch band remain.

Author 412 and fresh 16276 verify/save/reopen/close. Map 13388cacba97b75a54e1e15251e90eec79f0b7633e3c9e9ce13e2db7a06b87ee.
BuiltData 148e438f... exact; previous sources, tree derivatives and native assets retained.
Stage weathered-stones-v001; native WeatheredStones_V1Trial; read AUTHORING.md.
BuildCookRun 253.97 s succeeds. Complete source/cook/archive and startup checks pass;
both launchers select **D:/SeaplaneVR-Builds/new-island-weathered-stones-2/archive/Windows**.
Package SHAcff2d41f29f9565ee9c3f6b75ac14c24a29d10b643a2cccdd8e4ebc3985d1544. TwigContinuity archive retained.
Packaged 600-frame mono GPU medians: stone_close 5.2449 ms,
reef_close 5.6474 ms, beach_to_water 10.8759 ms.
Three package images actually viewed. No controlled timing comparison, played or stereo
approval. Prior close foliage 12.1262 ms remains an open performance issue.
153 protected hashes and seven unrelated edits exact; no live GPU owners/listeners.
Evidence 185 raw entries, 12 actually viewed images. Source/failed launches/restoration
receipts retained. First package 1 caught editor shutdown; its retry rejected the existing
failed run. Build 2 is independent. Scoped commit verification follows in
gates/mcp/aaa36-weathered-stones-checkpoint/checkpoint-head-verified.json.

**Next:** improve uniform gravel/sediment transitions around the now-weathered stones.
Inspect current Pattern03 branches (shore-pattern-v001/config3.json) against reference
shallows; compare one bounded sediment treatment in close/shelf/beach views. Preserve
current WeatheredStones source/meshes, ShelfFairing terrain, TwigContinuity foliage,
accepted cliffs/jetty, original water and home. Do not repeat stone rounding or rejected
AAA-35 water controls. Fine foliage/LOD, arch reflection and integrated user review remain.

**Previous AAA-35 / water continuity investigation, from verified52ea87e7.**
Previous AAA-34 PROGRESS. This pass: diagnostic PROGRESS, **no production art change**.
NI-AAA remains ACTIVE. Read water-continuity-v001/AUTHORING.md and
[native comparisons/restoration](../audits/new-island/2026-09-20-water-continuity/README.md).
Eighteen copied parent/instance pairs plus one backing marker are saved but UNASSIGNED.
All appearance trials rejected. Fixed42-second comparisons do not show a sufficient
improvement from LagoonOptics02 or LongCrests01; earlier provisional commentary is
superseded. Broad depth reroutes also risk home changes and unwanted outer-coast foam.

Flat coverage proves continuous sea geometry. Separate transmission controls show fog
on the distant backing contributes to their bright rectangle, but disabling fog on the
ORIGINAL full water still leaves its reflection. This is NOT a single-root-cause fix.
Do not repeat unchanged depth, mip, long-wave, normal/specular or fog controls.
31current native PNGs actually inspected;219raw entries in51,089,158byte archive.
First screenshot superseded/missing and baseline-file verifier failure retained honestly.

Original editor9896 and fresh24532 verify all593actors/1,162plants and original surface/
backing graphs, then close. Map391f9adf... / BuiltData148e438f... remain byte-identical;
135protected files, latest native/source derivatives and seven unrelated edits exact.
Fog restored2/SkyAtmosphere0; no renderer/config/geometry/physical-water changes.
Both launchers retain new-island-twig-continuity-1. No new package, timing, motion,
played or headset claim. No authoring owners/listeners remain. Commit verification is
recorded in gates/mcp/aaa35-water-continuity-checkpoint/checkpoint-head-verified.json.

**Next:** inspect angular shoreline stones/uniform gravel in current shelf/beach views
against references3/6, then author one bounded rounded/weathered stone prototype in
the latest ShelfFairing source through Blender MCP. Preserve contacts/placements, shelf,
route depth, accepted cliffs, all current trees, jetty, original water and home. Compare
native close and beach views before rollout. Arch reflection remains OPEN; any future
solution must distinguish real reflected geometry from transmitted background and use
fixed-time comparisons. Do not restart bulky-tree replacement or repeat this investigation.

**Previous AAA-34 / TwigContinuity01, from verified a34a9500.**
Previous AAA-33 PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-twig-continuity/README.md).
77 isolated leaf-free twig fragments removed from all18 mature source prototypes:
249near/231far triangles each.573 trees use the new copies; every leaf/bark face and
remaining source attribute retained. New LOD counts258427/9891/8116/8116.
Prominent upper-left floating twig is absent in matched close pixels; upper-right thin
twig and fine leaf/LOD artifacts remain. Broad canopy/aerial coverage preserved.

H=twig-continuity-v001; native TwigContinuity_V1Trial; read AUTHORING.md.
18 derivatives saved/reopened/exported via Blender MCP.15,365,700 native triangle corners
verified, positions0cm/UV<0.000000052/normal<0.389degree. Original bound shrink caught and
restored; screens/build/default materials/body/collision exact.22material graphs unchanged.
Only18mesh bindings differ across593actors; all1162placements/customroots/shore/water/
Reflection10/accepted cliffs/jetty/home/controls exact.135protectedhashes/7unrelated edits exact.
Initial pilot restored before full rollout; matcher-summary/bounds recovery documented.

Save8372/fresh8044 verified and closed. Map391f9adf4249be0184aef6c4939fb8c3e8bf66385a0f96d649558710252ffc00.
BuiltData148e438f... exact; all prior source files retained. Separate source derivatives
and new packages pinned in saved-manifest.json.42before/44after native motion frames;
only3samples per sequence inspected.13.413s candidate animation preserves pixels/timing.
Packaged600-frame GPU: leaf_close 12.1262 ms, canopy_detail 10.6383 ms, whole_island 9.2037 ms, bowl_waterline 8.7951 ms.
Close foliage exceeds11.11ms in mono; optimization remains open. No controlled ABAB this
pass; these observations do not establish90Hz/headset/flight approval.

Both launchers select **D:/SeaplaneVR-Builds/new-island-twig-continuity-1/archive/Windows**.
Prior ShelfFairing archive retained. Current source/cook/archive/startup/launcher checks pass.
Package SHA6b265ddd5de1b73d9ebf84bb5299d95482402f793464f01a4ae3c7e0d9019943.
Evidence1457raw entries/102images/17actually inspected.
No live GPU owners/listeners. Scoped checkpoint verification separate; NI-AAA stays active.
Next: fresh packaged entrance/waterline reference review, then diagnose the known arch-water
band against actual geometry/depth/reflection; make a bounded correction only from a proven
cause. Preserve cliffs and latest foliage/shelf. Do not repeat unchanged historical water
controls or recreate this cleanup. Fine leaf/branch/LOD continuity, angular stones/gravel
uniformity, faint shelf variation and integrated played/headset/user review remain open.

**Previous AAA-33 / ShelfFairing01, from verified 32ff79ab.**
Previous AAA-32 PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-shelf-transition/README.md).
The prominent central shelf stripe was traced to a ridge/depression in source geometry.
Section boundaries/normals and a rejected slope-mask control did not explain it.
Bounded source fairing changes 239 vertices / 572 faces, at most -32.37/+34.02 cm;
702 adjacent normal faces updated, all other normals/XY/topology/UV/contact colors exact.
71 of 599 stones reanchored vertically; every stone vertex checked, same maximum exposure.
Dependent optical depth atlas updates 468 raw / 392 encoded pixels; other water logic exact.
Accepted cliff/dry beach and complete protected route faces fixed; 7,909 other source objects exact.

H=shelf-transition-v001; native ShelfTransition_V1Trial; read AUTHORING.md.
Source ShelfFairing01 SHA 31411975..., FBX 4c2b6852..., separate CrownLOD01 tree source unchanged.
Save editor 924 / fresh 18012 verified and closed. Map 41c2c58d2b3ff536b5ca648e531b34a34a781c5c410f66d41fc1048fb63b010e.
BuiltData 148e438f... exact. All 2,985,174 native triangles match source, normals<0.390degree,
UV exact, contact colors pass. 36 paired route/berth/dry-beach collision controls exact;
100 source shelf rays agree within 0.000821cm. Full 593actor scope proof passes.
Reef rotation/scale decomposition roundoff max 2.78e-16 documented; source orientation exact.
Failed idempotent mesh-return assertion corrected; exact reload resolved restore-roundoff check.
Initial lifecycle guards caught editor startup/shutdown races; no overlapping GPU owners.

Close/wide comparisons and sampled native motion show a smoother central shelf transition.
42 before / 43 after camera frames retained, only 3 samples per sequence inspected;
candidate animation 13.417s has exact pixels/timing.
Packaged 600-frame GPU: reef_close 5.6556 ms, reef_broad 8.2125 ms, beach_detail 6.23 ms. No controlled editor ABAB timings this pass;
mono stationary captures do not establish 90Hz/headset/flown-arrival acceptance.

Both launchers select **D:/SeaplaneVR-Builds/new-island-shelf-transition-1/archive/Windows**.
Prior ShoreIntegration archive preserved. Source/cook/archive/startup/launcher dry runs pass.
Package SHA d82672aebab6a79b50e48f28f4d03048378c43bb35420ae4442c63fa8239e05f.
131 protected hashes and 7unrelated edits exact.
Evidence 373 raw entries /100 images /
18 actually inspected. No live GPU owners/listeners.
Scoped commit verification separate; do not mark the whole goal complete.
Next: source-based foliage twig/LOD continuity, preserving accepted canopy coverage and
current shelf. Reinspect current close/aerial foliage and separate CrownLOD01 source first.
Faint shelf variation outside the corrected patch, angular stones/gravel uniformity and
known arch water band remain open; integrated played/headset/user review still required.

**Previous AAA-32 / StoneDepth01, from verified 835ee84e.**
Previous AAA-31 PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-shore-integration/README.md).
One copied 18-node material gives 599 submerged stones the surrounding seabed's depth
attenuation and wet specular reduction. Close/broad/moving samples show fewer chalky,
disconnected stone tops. Only 4 reef HISM material bindings change across 593 actor records.
All geometry/collision/placements, trees, water/Reflection10, accepted cliffs/beach, jetty,
home and controls exact. No source geometry, C++ or Blueprint changes.

H=shore-integration-v001; native ShoreIntegration_V1Trial; read AUTHORING.md.
Save 25336 / fresh 25060 verified and closed. Map 4ef6a5f552699c44461997704b1f2cff1d43c14e11dc4649715c9043b7a8184e.
BuiltData 148e438f..., source ReefClusters01 SHA 5a7d46a7..., tree CrownLOD01 SHA 70cb1024... unchanged.
Original material and every unpatched node/setting/output exact; saved copy compiles.
42 native frames before/42 after; only samples 3/20/39 samples inspected per sequence; candidate export
13.192s preserves pixels/timing. Packaged 600-frame GPU: reef_close 5.6356 ms, reef_broad 8.2176 ms, beach_detail 6.23 ms.
No editor ABAB timing this revision; packaged mono observations are not 90 Hz/headset acceptance.
Water-hidden/refraction 0 diagnostics did not establish the shelf line cause. Restored
water visible / refraction 2 before save. Shelf line/angular stone outlines, twig/LOD continuity
and known arch water band remain OPEN. Do not claim those fixed or repeat unchanged controls.

Both launchers select **D:/SeaplaneVR-Builds/new-island-shore-integration-1/archive/Windows**.
Prior FoliageNormals archive preserved. Full source/cook/archive/startup/dry-run checks pass.
Package SHA 5ec875cff45ad016bd8fdcf8b5a4f7e6f6918b71d75c7977e2961b9ea378cb33.
130 protected hashes and 7 unrelated edits exact.
No live GPU owners/listeners. Evidence 269raw entries /96images /
15actually inspected. Scoped commit verification separate.
Next: locate the shelf line against actual triangles/material boundaries in a bounded native
diagnostic, compare current terrain source, then change geometry/material only with a proven
cause. Preserve taxi/turn depth and accepted dry shore/cliffs. Then source-based twig/LOD
continuity. Integrated played/headset/user review remains for final acceptance.

**Previous AAA-31 / FoliageNormals01, from verified c5700abc.**
Previous AAA-30 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-foliage-normals/README.md).
Ten copied leaf materials blend crown ellipsoid normals with the original leaf normals.
Coherent crown relief improves aerial and close canopy views; fine twigs/leaf edges remain open.
Only39leaf bindings across21groups/1,162plants and1dependent sea binding change in593actors.
All geometry/LODs/placements/roots, accepted cliffs, ShorePattern03,599reef stones,1,855pebbles,
4,889grass, jetty, home and controls intact. No C++/Blueprint/source-geometry changes.
Offline Reflection10 updated; temporary capture removed; water graph/parameters otherwise exact.

H=foliage-normals-v001; native FoliageNormals_V1Trial; read AUTHORING.md.
Source still ReefClusters01 SHA5a7d46a7...; tree CrownLOD01 SHA70cb1024...;
BuiltData148e438f... unchanged. Save23712/fresh19748 plus output-audit24936 verified and closed.
Map 4c5f6026685922ef4c3b761a0cbe7ff952650af598483ee4b729a093bdb8bca9.
Prepared graph signatures and coordinate settings verified after fresh reopen. Initial invalid
Transform pin was inspected and the unreferenced partial recovered; final10copies compile.
Distinct crown field hypothesis, not repetition of the five rejected backface-only trials.
Matched aerial/leaf/canopy/bowl views and43frame before/after native motion retained;
only3/21/40 samples inspected per sequence. Lossless candidate export 13.125s.
Same-camera600frame editor ABAB GPU21.55365/22.21110/21.85560/22.27855ms
(before/new/before/new),825draws; mean cost+0.5402ms/+2.49percent. Retained for visual improvement;
optimization OPEN, not90Hz or headset acceptance. Packaged1600x900/600frame GPU: leaf_close 12.1385 ms, canopy_detail 10.6814 ms, whole_island 9.2795 ms, bowl_waterline 8.8479 ms.
No flown arrival/headset/final AAA acceptance; sparse camera samples only inspected.

Both launchers select **D:/SeaplaneVR-Builds/new-island-foliage-normals-1/archive/Windows**.
Prior ReefClusters archive preserved; full source/cook/archive/startup/dry-run checks pass.
Package SHA 8793405a8ffacfacd1382f42b14f612b7e9106111ba851923707cdbb46ee16bb.
116 protected hashes and seven unrelated edits exact.
No live GPU owners/listeners. Evidence 325raw entries /105images /
24actually inspected. Scope commit to be verified separately.
Next: shore integration, diagnose the visible shelf transition and overly bright stone tops
from waterline/jetty/moving views before a bounded copied source/material change. Preserve
taxi/turn depth and accepted dry beach/cliffs. Then diagnose twig/LOD continuity from source
and projected size; avoid tiny pigment cycles or rejected arch-water controls. Arch band
cause remains unproven. Integrated played/headset/user review remains for final acceptance.

**Previous AAA-30 / ReefClusters01, from verified 1e6e7ef2.**
Previous AAA-29 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-reef-clusters/README.md).
599 fractured submerged limestone pieces in 20 irregular clusters replace 124 rounded proxies:
18 large / 41 medium / 540 small; 4 new meshes of 288 vertices / 572 triangles. Four existing HISM groups change
mesh/populations only; all other observed fields across 593 actors exact. Cliffs/dry shore/water,
Reflection09, 1,162 plants, 1,855 pebbles, 4,889 grass, jetty/home/controls retained.
Flat fractured pieces and associated fragments improve shallows. Bright stone tops and
the horizontal shelf band remain OPEN, as do foliage card noise and arch water band.

H=reef-clusters-v001; native ReefClusters_V1Trial; read AUTHORING.md. Source saved/reopened:
DriftwoodCove_ReefClusters01.blend SHA 5a7d46a7136320b0d5d1319ca182d4227b8ac17cfdaecc31db58a595dc091d75.
Parent ReefShelf01 f3b42177... and tree CrownLOD 70cb1024... preserved. 7,910 other source objects exact.
All 172,512 vertices outside the 19 m half-route / 34 x 31 m turn ellipse; minimum strip margin 0.321423 m,
ellipse minimum 1.59559. Highest -0.682304 m, maximum exposure 0.306607 m; NoCollision/no shadows.
Import vertices/topology exact. Initial 293-stone source attempt discarded unsaved, density
increased; first native unexpected asset name recovered by exact geometry proof then rename.
Save 8540 / fresh 11376 verified/closed. Map 23f95e359acd9e3c064a6bf6d50e4533c622ec55b17a40bd3ba19d3da521f83d.
BuiltData 148e438f... unchanged. No C++/Blueprint, no new reflection bake.
40 before / 42 candidate native motion frames; samples 3/20/38 before and 3/20/39 candidate inspected;
13.373 s lossless candidate export. Two 600-frame samples per arrangement in the same editor/camera:
before GPU 13.3289/13.3120 ms, candidate 13.3335/13.6453 ms; draws 529/516. Not ABAB or VR.
Three packaged views/600-frame CSVs checked: reef_close 5.6525ms, reef_broad 8.1941ms, beach_detail 6.23ms.
No flown arrival, headset or final AAA acceptance; sparse motion samples only inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-reef-clusters-1/archive/Windows**.
Prior ShorePattern archive preserved; full source/cook/archive/startup checks and dry runs pass.
Package SHA 68480fa605dcc33b696584d1ebf4c32e84e374e8b1db7997ad549597b5d69a0b.
112 protected hashes and seven unrelated edits exact.
No live GPU owners/listeners. Evidence: 277 raw entries,
92 images, 16 actually inspected.
Next: reference-led foliage readability from aerial/rim/waterline, with a distinct source/material
hypothesis and matched moving views. Read next-foliage-review.json: inspect leaf normals and
per-LOD twig continuity before changing a copied prototype. Preserve accepted silhouettes/roots/placements. Then shore
integration. Do not repeat tiny pigment cycles/rejected water controls; full goal remains active.

**Previous AAA-29 / ShorePattern03, from verified03270e3d.**
Previous AAA-28 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-shore-pattern/README.md).
Irregular pale fine-sand pockets interrupt the gravel shelf with matching smooth normals.
Three material slots onactor380 change; all 593 actors/geometry/placements otherwise exact.
Pattern01 green absorption and Pattern02 dull sand rejected/unassigned. Cliffs/dry shore,
water/Reflection09,1,162plants,1,855pebbles,124stones,jetty/home/controls retained.
This is a working shore refinement. Horizontal shelf band, isolated stones, foliage card
noise and arch water band remain OPEN. No new Blender geometry or texture assets.

H=shore-pattern-v001; nativeShorePattern_V1Trial; readAUTHORING.md.
Save11548/fresh21944 verified/closed. Map69db2bfabd3dfcf88117a1ddd9a81a975efcf336e7b33070afcf37775a386341.
BuiltData148e438f..., masterReefShelf01f3b42177... and treeCrownLOD70cb1024... exact.
42native motion frames each variant;3/21/40inspected each.13.271s lossless export.
600frameABAB GPU8.18025/8.22375/8.22820/8.21480ms: similar in this mono beach view.
Three packaged views/600frameCSVs checked: reef_close 5.6412ms, reef_broad 8.1536ms, beach_detail 6.1716ms.
No flown arrival, headset or final AAA acceptance; sparse motion samples only inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-shore-pattern-1/archive/Windows**.
Prior CanopyVolume archive preserved; fullsource/cook/archive/startup checks pass.
Package SHAb697bda5db399183d223ba3e9aeee194d3933b852dc2dcc5751f38130ea6660a.
100protected hashes and seven unrelated edits exact.
No live GPU owners/listeners. Evidence293raw entries,
100images,22actually inspected.
20completed runtime evidence folders moved to D with hash-exact junctions; no deletion.
Next: authored stone grouping/integration or foliage readability against references.
Do not repeat tiny pigment cycles/rejected water controls; fullgoal remains active.

**Previous AAA-28 / CanopyVolume01, from verified d7b9ee1e.**
Previous AAA-27 classified PROGRESS; full NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-canopy-volume/README.md).
Ten copied leaf materials add vertex-evaluated instance-local crown interior shading to
base/subsurface colour. All original leaf nodes/alpha/normals remain.39leaf bindings
on21groups/1,162plants plus1sea binding change; all593actor placements/geometry exact.
Reflection09 refreshed offline; capture actor removed. This is artistic crown shading,
not physical AO or corrected normals. Fine card noise and arch water band remain OPEN.
Matched3still pairs and3/22/42of44motion frames per variant inspected. ABAB600frames
original21.0872/21.18945ms vs candidate21.43335/21.47790ms GPU,839draws both;
approx0.32ms/1.5% higher average in dense mono editor view, not a VR performance pass.

H=canopy-volume-v001; native CanopyVolume_V1Trial; read AUTHORING.md.
Saved9176/fresh22340 verified and closed. Map0c8f6b31a7688db52dd747f19999260e61c70fd16210842c585a2b92bf453ba3.
BuiltData148e438f..., masterReefShelf01f3b42177... and treeCrownLOD70cb1024... exact.
First prepare pin-name error cleaned; VS input used. Early screenshots delayed, no crash.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-volume-1/archive/Windows**.
Previous CrestWaves archive preserved. Full source/cook/archive and packaged startup
checks pass; three packaged camera pairs/600frameCSVs visually inspected at1600x900
D3D11SM5RTX3070mono. No flown arrival, headset or final user visual acceptance.
Package SHAc3195a192c18070ee7cbcd58caf0fe699def8c9fc060d93c95e9d1a4fc8994f6.
86protected file hashes and seven unrelated edits exact. No GPU owners/listeners.
Evidence: 299raw entries,102images,
19actually inspected;13.305s lossless native camera animation.
Next: fresh beach/shore composition against later1/6references; pursue substantial
natural sand/pebble/underwater variation while preserving cliffs/layout/taxi room.
Do not repeat tiny pigment cycles or rejected water reflection controls.

**Previous AAA-27 / CrestWaves, from verified f39400ec.**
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
[Native and packaged review](../audits/new-island/2026-09-19-grass-coverage/README.md).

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
[Native and packaged review](../audits/new-island/2026-09-19-beach-grass/README.md).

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
[Native and packaged review](../audits/new-island/2026-09-19-beach-foot/README.md).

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
[Native and packaged review](../audits/new-island/2026-09-19-beach-scatter/README.md).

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
[Native and packaged review](../audits/new-island/2026-09-19-jetty-finish/README.md).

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
[Native and packaged review](../audits/new-island/2026-09-19-leaf-shade/README.md).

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
[Native and packaged water review](../audits/new-island/2026-09-19-water-bake/README.md).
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
[Native reflection/cost review](../audits/new-island/2026-09-19-water-planar/README.md).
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
[Native water diagnostic review](../audits/new-island/2026-09-19-water-fields/README.md).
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

**Retained AAA-15 / CrownLOD01, from verified4299b57f.**
NI-AAA ACTIVE; PROGRESS. [Current crown/package review](../audits/new-island/2026-09-19-crown-lod/README.md).
First31-tree Crown_A group now uses source-derived bough LODs10122/8347/8347 triangles
instead of130013/67088/29328, preserving its258676-triangle near mesh exactly.
Native near positions/normals/UV/material membership/collision arrays are byte-identical;
far source/FBX/native correspondence passes (zero position error,<.367deg normal error).
One group mesh binding plus one far-leaf material slot changed. All1,162plant placement
hashes/custom root data, existing materials/LOD scales/shadows, accepted cliffs,
ShoreFinish beach, water/atlas, lighting, jetty/home/controls remain exact.
Sourcecrown-lod-v001/DriftwoodCove_CrownLOD01.blend SHA70cb1024... augments unchanged
masterShoreFinish01 SHA90f27c6c.... NewmeshCrownLOD_V1Trial/SM_Island02_CrownLOD01
SHA60837e7b.... Read crown-lod-v001/AUTHORING.md and saved-manifest.json.
Map1b549b6180ace51e4c092e59b2d796035808ea9ab34bcea5e8f302a36d69c503 savedPID14496,
fresh verified21984; BuiltData148e438f... exact. Native fresh image inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-crown-lod-1/archive/Windows**.
Package receipt SHAfe48686b0872f342c7dc6d05bc2a95bb13d5703111b712f1421a2b7b5a9401a4;
source/cook/archive reverified. Three packaged camera pairs/600-frame CSVs and normal
startup contract pass. GPU mediansms: canopy10.2805,
overhead9.8601,whole9.0014.
Mono1600x900D3D11SM5RTX3070 only; not flight/taxi/stereo/native90Hz acceptance.
Four600-frame native-editor ABAB captures show pairedGPUdelta-.5213/-.6879ms,822draws.
Two40-frame native camera sequences retained at captured timings with exact lossless
pixels/durations; sampled motion review. Leaf-card lighting/noise remains unresolved.

Initial restricted collector rejected unknown prototype before edits. Initial same-pose
HISM refresh changed only1.3e-15 numeric roundtrip; preview discarded. First profiling
cleanup failed on same-mesh returnFalse; corrected and preview discarded. Fresh14496
baseline verified exact; final binding rewrites no transforms. Second ABAB restored all
scene/camera/settings. Source inspection polygon label corrected; executed source kept.
294protectedfiles/sevenunrelatededits exact; onlymap/twoselectors authorized.
Previous LeafPolish source/map/archive retained. All editor/build/game owners and8000/
9876listeners closed. Controlsaaa15-crown-lod-native-1/source-1/native-2/native-3/
reopen-1/package-1; raw source/native/perf/build/runtime evidence retained and hash-verified.
No final user visual approval. Original CrownPrototype and LeafPolish assets match parent.

**Previous AAA-14 / LeafPolish01, from verifiedd0ca32f0.**
NI-AAA ACTIVE; PROGRESS. [Current foliage/package review](../audits/new-island/2026-09-19-leaf-polish/README.md).
Three island-specific texture copies preserve leaf mip coverage at .6665; ten copied
material graphs change only texture references, no added samples/nodes.38leafbindings
across21groups/all1,162plants updated. The .333 control thinned small plants and is rejected.
Fuller shrub/crown coverage is retained; leaf-card lighting/noise and LOD cost remain open.
Original foliage assets match HEAD. All tree meshes/placement/root/custom-data/LOD/shadows,
accepted cliff geometry/material, ShoreFinish beach, water/atlas, lighting, jetty/home/
controls preserved. Native584-actor comparison permits only the38leafbindings.

Source remains shore-finish-v001/DriftwoodCove_ShoreFinish01.blend SHA90f27c6c....
Mapbc3fa4f3cbf23c18de33a6372148931d16045e70f0880231c2f8e5dde6897cad saved25460,
verified after fresh reopen17916 with all extra fields and13newpackages.
BuiltData148e438f... exact. Read leaf-polish-v001/AUTHORING.md and saved-manifest.json.
Both launchers now select **D:/SeaplaneVR-Builds/new-island-leaf-polish-2/archive/Windows**.
Package receipt SHA2cd3a2997cef8f14f0f1bbb517635e2cfb27f68bb180882dd0e6a74a1ce48011;
full source/cook/archive reverified. Build exit0,247.34sec; four packaged camera pairs/
600-frame CSVs and normal startup contract pass. GPU medianscanopy11.2404/overhead11.3245/
beach11.3285/shore6.6826ms. Mono1600x900D3D11SM5RTX3070 only; no flight/taxi/stereo90Hz pass.
Shore diagnostic FrameTimep9533.609/max277.6231ms remains a pacing limitation.
Four600-frame native-editor ABAB runs show pairedGPUdelta-.00475/+.03720ms, same822draws;
21.72–21.84ms editor total is not a native90Hz pass. Two40-frame native camera sequences
retained at captured timings, lossless pixel/duration verification; sampled motion review.

Initial prepare API error recovered before scene edits. High-resolution motion hit50s
watchdog and restored scene; lightweight nativeCaptureViewport runs succeeded. Queued
fresh screenshot was lost on close; fresh verification passed, no screenshot claimed.
Build1 preflight refused an exiting editor before launching a child; build2 succeeded.
Transient generated-log lock cleared on bounded retry.280protectedfiles/sevenunrelated
edits exact; onlymap/twoselectors authorized. Previous ShoreFinish source/map/archive kept.
All editor/build/game owners and8000/9876listeners closed. Controlsaaa14-leaf-polish-
native-1/reopen-1/package-1/package-2. Raw executed helpers, controls, native frames,
package/runtime/CSV evidence retained and hash-verified. No final user visual approval.

**Previous AAA-13 / water reflection controls, from verified0b5bfc1b.**
NI-AAA ACTIVE; PROGRESS through new diagnostic evidence, **no production art change retained**.
[Actual controls and fresh restoration](../audits/new-island/2026-09-19-water-reflection/README.md).
Two material trials (broad low-slope ripples; filtered-variance roughness) rejected:
neither resolves the flat arch band; the second darkens it and adds a smooth patch.
No-refraction, black full-opacity lit water, sea exclusion from reflection capture,
lowered20cm capture, capture brightness0 and sun specular0 controls leave the band visible.
Cause remains UNPROVEN. The black lit control still includes direct specular; do not
misreport it as captured-reflection isolation. No pixel-exact animated-water comparison.
Two native reflection builds were unsaved; original capture/sea/light values restored.
Eight diagnostic packages saved unassigned under WaterReflection_V1Trial. No source,
geometry, atlas, cliff, beach, tree, jetty, control or renderer-setting change retained.

Fresh editor23640 reverified584actors, all1,162plants, light/beach/canopy extra fields,
original water graph/parameters/capture and ShoreFinish assets. Saved map2635ee82... and
BuiltData148e438f... EXACT; source90f27c6c... exact. Both launchers still ShoreFinish1.
No package, performance, motion, played arrival or headset test run this diagnostic turn.
Fresh canopy baseline and21-group/22-material inspection retained for WP-03. Editors7312
and23640 closed normally; final owners and8000/9876listeners empty. Control namespaces
aaa13-water-reflection-native-1/reopen-1; authoring water-reflection-v001/AUTHORING.md.
Previous goal turn AAA-12 was PROGRESS. These negative trials are evidence, not an art pass.

**Retained AAA-12 / ShoreFinish01 source + ShoreFinish03 material — from c5640a4b.**
NI-AAA ACTIVE; PROGRESS. [Current shore/package review](../audits/new-island/2026-09-19-shore-finish/README.md).
Two stray rock-material beach faces708149/708150 (0.061681m²) corrected to sand.
All source/native positions, normals, UVs/topology and6,447 other source objects exact.
The material's four wet-edge parameters and sand-slope blend remove the scalloped
shaded-sand band. Actual camp/detail/shore/wide and fresh-reopen views inspected.
Diagnostic flat/normal/cavity materials NOT selected. Accepted cliff material/geometry,
all1,162 plants, lighting, water/atlas, camp, jetty motion and controls preserved.

Source shore-finish-v001/DriftwoodCove_ShoreFinish01.blend SHA
90f27c6cd901ce309cb46ff909b2a3337c49d741dcc56409474f16a3dfb2f63d. Read AUTHORING.md and saved-manifest.json.
Native mesh SM_Island02_ShoreFinish01, MI_ShoreFinish03/M_ShoreFinish03 in ShoreFinish_V1Trial.
Map SHA2635ee822201cf83c6f85a9fb4611b921a3b38f9984325a8de76b52f435bd4c8; BuiltData148e438f... unchanged.
Saved PID15116/fresh PID4508 full584-actor/extras verification passed. Seven native
route sweeps clear; six patch contact positions exact. All authoring/build/game owners closed.
Both launchers select **D:/SeaplaneVR-Builds/new-island-shore-finish-1/archive/Windows**.
Package receipt SHA29cddebacb80ea32d1835c79ee43f8ef4d11b65203cb3402e67f902641207424; full source/cook/archive reverified
after five packaged camera pairs/600-frame CSVs and normal initial spawn/ramp proof.
GPU medians: camp_arrival 7.20 ms; beach_detail 6.17 ms; shore_detail 6.72 ms; beach_to_water 11.33 ms; lagoon_overhead 11.40 ms. Mono1600x900 D3D11/SM5 RTX3070 only;
not played flight/taxi/stereo/native90Hz acceptance. Shore-detail frame p95 33.95 ms,
max161.03 ms remains a diagnostic pacing limitation. 280 protected files and seven unrelated
edits exact; authorized map/two selectors changed. Prior sources/maps/builds retained.
Controls aaa12-shore-finish-native-1/source-1/native-2/reopen-1/package-1. Raw executed
helpers, diagnostics, native arrays, build/runtime evidence retained and byte-verified.

**Parent AAA-11 / BeachProfile02 — from verified7811d106.** NI-AAA ACTIVE; PROGRESS.
[Current shelf/package review](../audits/new-island/2026-09-19-beach-profile/README.md).
Gentler submerged sand shelf and coherent local water-depth atlas retained after
three matched native pairs, fresh reopen and seven packaged camera pairs/CSVs.
Accepted cliffs/materials, all 1,162 plants, lighting, camp, jetty motion, home and
controls preserved. Pale sand triangle, natural wet-shore detail, distant arch
reflection, leaf-card appearance/cost and close barrel facets remain open.

Packaged shaded sand also shows a faint scalloped band; diagnose with the dry-sand
triangle instead of claiming finished natural shore detail.

Source beach-profile-v002/DriftwoodCove_BeachProfile02.blend SHA
a09a9a7b1c93ed268773eb9e866c6c9b38aae1bd1b7076e76ed8a061da601078. Saved/reopened6,448 objects; original BeachPolish source retained.
2,016 submerged vertices raised<=1.065m,4,498 faces affected,5,656 beach normal faces.
Dry/deep/rock/ground vertices, other normals, topology/UV/materials and6,447 other
objects exact. Do NOT claim all boundary surfaces exact: actual near-dry lift
<=0.1121m/deep boundary<=0.2425m; waterline edge-point-cloud bound0.659m.
26,145 paired BVH samples/3,135 section rays, no source prop overlap at changed dry edge.
Main route and berth through Y220 exact/minimum 6.543m; widerX+-8/Y195..226 depth
>=3.902m, maxbedlift0.1573m; deck-width footprint depth>=5.815m. Jetty unchanged.
Read AUTHORING.md and survey/atlas manifests before further geometry work.
Local atlas replaces 3,818 actual deformation pixels;3,517 encoded texels differ after
filter,59 newly dry samples encode0. Only this texture changes in copied WaterPolish02.

Native authority: beach-profile-v002/saved-manifest.json. Map SHA
e893439dc5d8a76d42daf7e80b24752a3a3614e640686e535880e7807e75203c; BuiltData148e438f... unchanged.8 versioned BeachProfile_V2Trial assets,
only terrain and destination optical-water bindings changed. Native2,985,174triangles
match source exactly; protected native rock/ground positions/normals/UVs exact.
1,325 complex collision casts maxerror0.000061m; static full-world routes/depths PASS.
Saved by process 24908 and fresh process 21700 full 584 actor scene/extras PASS, then clean close.
Four alternating600-frame editor GPU 11.6208/11.69075/11.6204/11.65415 ms,664 draws.

Both local PSVR2 launchers select **D:/SeaplaneVR-Builds/new-island-beach-profile-2/archive/Windows**.
Package receipt SHA`4106bce0fd0078ec3150e828c3d8c24292db6b7fa5d567fbd61c8c2e8f060d72`. Native build/runtime exit0; source/cook/IoStore/archive
reverified after seven paired camera views/600-frame CSVs. Native poses/resolution
verified; initial explorer/aircraft/ramp contract PASS. GPU medians6.1506–11.4053 ms,
1600x900monoD3D11/SM5RTX3070. Not played flight/taxi, stereo or native90Hz acceptance.
271 protected inputs and seven unrelated edits exact; authorized map/two selectors
changed. Prior map/source/builds retained. All owners/callbacks/listeners closed.
Controls aaa11-beach-profile-source-1/native-1/reopen-1/package-1; aaa11-beach2-* raw
evidence archived and hash-verified. Initial boundary-surface assertion failed and
was replaced with explicit measurements. A duplicate status filename was rejected
locally before MCP. Clean editor exits disconnected transport; no retry was needed.
Legacy beach-profile-v001 material-role study remains untouched and unretained.

**Exact next action:** continue the integrated trees/beach/water art pass from ReefShelf01.
Start with the current packaged broad lagoon and bowl-waterline views, the prior canopy
view and the exact references. Keep the124 submerged stones as a first shelf layer;
do not call it a finished rocky seabed. The larger visual gaps are the water reflection
band, unnaturally uniform shelf texture and leaf-card shading at normal play distances.
Choose a substantial, reference-led improvement with matched native and moving views.
Preserve approved cliffs, tree shapes/placements, beach grass mapping, compact arch,
taxi depth, open central water, home and controls. Read failed water trials before
trying a new diagnosis; extent/noise/no-parallax/global recapture/live-planar failed.
Do not return to bulky original trees or repeat tiny pigment/grass-gain cycles.
Follow retained art with fresh save/reopen and package checks. Final acceptance still
requires ordinary takeoff, approximately one-minute flight, offshore landing, arch taxi
and jetty arrival in the current package, suitable headset timing and user visual review.

**Parent AAA-10 / BeachPolish01 — verified7811d106.** Retained normal smoothing,
map1398ed52..., source3d910242..., original water treatment. The earlier archive
new-island-beach-polish-1 and full receipts remain in the
[beach-polish audit](../audits/new-island/2026-09-19-beach-polish/README.md).

**Parent AAA-09 / WaterPolish02 — verified37df165d.** Saved local water treatment,
fresh native reopen, eight packaged views/CSVs and both former launcher updates passed.
Map349adbd4..., source CoveIntegration b750560d...,1,162plants/584actors.
Its materials, physical water and reflection BuiltData are retained by AAA-10.
The earlier archive remains new-island-water-polish-1.44 actual moving-editor frames
were sparse monoscopic evidence, not a played taxi. Full receipts and original failure
history: [water audit](../audits/new-island/2026-09-19-water-polish/README.md).

**Parent AAA-08 playable delivery, from verified f11684b5 — 2026-09-19.**
Classification PROGRESS. NI-AAA ACTIVE. [Current packaged review](../audits/new-island/2026-09-19-playable-delivery/README.md).
The complete584-actor CoveIntegration01 scene is the production Journey map,
`/Game/SeaplaneVR/Maps/L_IslandJourney_V1`, with1,162 plants. Promotion and fresh editor
reopen matched every authored actor/component plus light/caustic/beach and canopy root,
custom-data, LOD and velocity fields. No C++ or Blueprint changes. Source remains
cove-integration-v001/DriftwoodCove_CoveIntegration.blend, SHA
`b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d`.

**Parent native authority:** playable-delivery-v001/reflection-manifest.json.
Map SHA `bd49d0d86c0bfba43d16bb74433b0c79d0951189af368c38e21bd3fac45bd57f`;
L_IslandJourney_V1_BuiltData SHA
`148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589`.
production-manifest.json retains pre-reflection promotion evidence (map c64d08ea...);
production-world.json.gz is the matching authored scene. All three rollbacks are retained:
JourneyBeforeCoveIntegration.umap.rollback (cc4247d5...), CoveBeforeReflection.umap.rollback
(c64d08ea...), JourneyOldReflection.uasset.rollback (cfecb31c..., verified original LFS).

**Previous verified archive and former launcher selections:**
**D:/SeaplaneVR-Builds/new-island-cove-reflections-1/archive/Windows**.
Build run new-island-cove-reflections-1, native exit0; package receipt SHA
`1dbc1cc4bb433a37ee21856b5f36d86686d2ebe18316da12b8f2c921bff31825`.
Complete source/cook/stage/archive recheck passed after runtime review; direct current
island dependencies and reflection BuiltData are cooked. Normal startup has one possessed
explorer, one aircraft and boarding ramp state0; no stale berth-binding fault. This is
startup/rendering proof, not normal-control/flight/taxi/headset acceptance. Prior archives
new-island-cove-integrated-1 and lagoon-ripples1-1 remain intact. Launcher changes/dry-runs
retained in playable-delivery-v001; only the two machine-config package paths changed.

**DEL-01 resolved:** native Build Reflection Captures (no full light build) produced and
saved the lagoon capture data. All eight current packaged images inspected: unbuilt
warning absent without screen-warning suppression; far water now deeper turquoise instead
of the pale band. This is an actual rendering change, not just warning removal. Existing
capture actor/settings and all authored scene values stayed exact. Missing BuiltData was
also a tracked deletion before repair; do not invent its unproven cause.

First editor23852 saved both assets, then crashed on LoadMap because Python retained a
UPackage via FPyReferenceCollector. Helper now saves/returns; independent editor19048
reopened and verified current hashes/full authored scene and then closed. Engine debug
CustomDepthWorldUnits shader reported D3D11 compiler error/fallback during capture build;
retain that log, do not claim every shader passed. New package build/log checks passed.
Read playable-delivery-v001/AUTHORING.md and reflection-build-action.json for recovery.

runtime-cove-reflection-review-1 PASS: eight paired native cameras, eight complete600-frame
CSVs, poses/resolution checked, native exit0. Only DebugCameraController spectator moved.
Monoscopic1600x900 D3D11/SM5 RTX3070 GPU medians7.2714–11.4381ms; overhead11.2845,
beach11.4381, canopy11.1821 exceed11.1ms. Beach basepass6.0723ms; overhead shadow3.4151ms.
Matched prior run shows small GPU median differences (-0.0773 to+0.1143ms), not a statistical
speedup or90Hz pass. Previous editor13.8322ms was another workload/resolution.

Controls aaa08-cove-delivery-native-1, aaa08-cove-reflection-native-1/reopen-1/package-1.
All owners closed; no engine/game/Blender process, callbacks or8000/9876 listeners remain.
Seven unrelated tracked edits restored byte-exact after both builds. Protected verification
is261 unchanged files PLUS2 authorized launcher selectors, not all263 unchanged. Canonical
map and BuiltData are intentional changes. Current evidence and prior failure records are
retained byte-exact in the two audit ZIPs. Do not rerun completed promotion/reflection builds.

The former water-trial queue was progressed by AAA-09 above. Follow its exact next action.

**Latest committed AAA-07 checkpoint / CoveIntegration01, f11684b5 from 8346c419.**
Classification PROGRESS; NI-AAA ACTIVE. [Saved canopy, beach and moving review](../audits/new-island/2026-09-19-cove-integration/README.md).
Resume map: `/Game/SeaplaneVR/Islands/Island02/CoveIntegration_V1Trial/L_Island02CoveIntegration01`,584 actors.
Map SHA `effd2d23784668e01e3710d4b8a536e4542e381d2edb61e5551799324204a6b6`. Two new packages: map and MI_CoveBeach01.
Full source `cove-integration-v001/DriftwoodCove_CoveIntegration.blend`,6,448 objects,
SHA `b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d`. Read cove-integration-v001/AUTHORING.md.

Added340 terrain-seated instances of18 approved mature tree variants into canopy gaps.
Existing822 plants retained; now573 mature trees plus589 small plants,1,162 total. Original
6,108 source geometries/poses exact;245,105 base samples support the added roots with35mm
minimum burial. No new tree assets/modifiers/root deformation; original native custom root
parameters, LOD scale, velocity settings, meshes and every original pose remain exact.

One local100m warm diffuse fill at[0,192,32]m, intensity3/falloff2, lifts the shaded beach,
wood and lagoon. Stronger intensity8 trial rejected for flattened shadows. Sun/sky/caustic
settings and approved cliff geometry AND material unchanged. Destination-only beach instance
changes four wet-sand values on slots1/3; visible change is subtle. Original water shader,
geometry/physics, camp, jetty, aircraft/home retained. No C++ or Blueprint changes.

Source/native saved and reopened. Initial source pose check was tighter than float32 spacing;
exact float32 readback proves all authored poses (maximum rounding0.0000145068m). Initial
material-setter return check failed because UE5.8 returns false unconditionally after setting
the value; local Engine source confirmed it, native values checked before recovery. No
original asset was altered. Full saved-world comparison, fill and beach readback passed.

Matched saved aerial/arrival/beach views and45 actual moving aerial editor frames captured;
lossless decoded pixels/timing verified, frames20/40 inspected. Aerial saved-map A/B median
GPU11.2075/13.8322ms (+2.6247),1,026/831 measured frames,draws720/724. This is an unresolved
performance cost and exceeds90Hz even in this desktop observation; no packaged/VR acceptance.
Trees retain stylized leaf-card character; water shadow/refraction/shore contact needs played
review; close barrel facets INT-03 remain. No user approval of this revision is implied.

Parent/canonical restored; Blender23692 and Unreal8536 closed, no active callbacks/owners or
8000/9876 listeners.261 protected files and seven unrelated tracked edits exact. Final close
RPC disconnected during exit; receipt/log/empty process inventory prove shutdown. Controls
aaa07-cove-integration-source-1/native-1. Public launchers still select lagoon-ripples1-1.

The former promotion/package queue is completed above. Resume the current production scene
and the water/performance queue, not another cliff, tree replacement/root repair or isolated prop loop.

**Parent AAA-06 / ArrivalCamp01, verified8346c419.**
Map `/Game/SeaplaneVR/Islands/Island02/ArrivalCamp_V1Trial/L_Island02ArrivalCamp01`,583 actors,
SHA `9a9ff3699195e109b72e150cca797697ad01afffb0540857f57bf5163ed4edd5`.
Source arrival-camp-v001/DriftwoodCove_ArrivalCamp.blend,6,108 objects,
SHA `535900c6c29a5cce029244041680804ebbb1628fa9afd9376eb7b7dd699a2ae7`.
Small terrain-seated canvas tent/crate/bedroll and13 local camp/jetty materials; original
geometry/collision/jetty motion/shore contacts preserved. [Arrival checkpoint](../audits/new-island/2026-09-19-arrival-camp/README.md)
owns detailed source/native verification,42 motion frames and the earlier arrival-camera
9.53035/9.5588ms comparison. Its former integrated-art queue is superseded above.

**Parent AAA-05 checkpoint / GroundDressing01, verified 049a5bbd.**
Map `/Game/SeaplaneVR/Islands/Island02/GroundDressing_V1Trial/L_Island02GroundDressing01`,580 actors,
SHA `f042c05145c77bce9bd893a9c5981faae5c69d56f8d22e8adb7cdfae25514740`.
Source `ground-dressing-v001/DriftwoodCove_GroundDressing.blend`,6,105 objects,
SHA `439c064f792729e44ba875cabf1b34bcc9e25e3d89ca9ae6e348ce1648e0cb84`.
Nine HISM groups contain4,606 canopy grass,283 back-beach grass and393 pebbles, retaining all
prior terrain/plants/root parameters. [Ground dressing evidence](../audits/new-island/2026-09-19-ground-dressing/README.md)
and its AUTHORING.md own detailed scale, save/reopen, performance and preservation evidence.

**Previous AAA-05 native checkpoint / RootContact01, from verified a203d0d4.**
Classification PROGRESS; NI-AAA ACTIVE. [Actual root/canopy comparison](../audits/new-island/2026-09-19-root-native/README.md).
**Resume map:** `/Game/SeaplaneVR/Islands/Island02/RootContact_V1Trial/L_Island02RootContact01`,571 actors.
Map SHA `72e292afba681edf77f101a50c04c23635f1f625e4a9008a9da59a1fdd3edf4b`. Seven new packages: six bark materials and map.
Source root-contact-v001 unchanged; read root-native-v001/AUTHORING.md for exact integration.
231 roots use the saved smooth source formula through two per-instance floats. All822 poses,
21 original shared meshes and upper positions remain exact. Native readback covers all four
LODs/all sections; leaves and branches are above the65cm cutoff and retain original materials.
Cliffs accepted in NI-D09, current water/beach materials, jetty, aircraft and collision remain.

Initial600cm WPO bounds changed HISM LOD selection and removed canopy; rejected. Final bounds
derive from native vertices/instance scales (maximum displacement norm182.234cm), include2cm
margin and compensate LOD distance. Only six bark shaders remain. Static WPO velocity writes
disabled on these21 groups; re-enable if animated wind is later added. DEFAULT editor-property
notification reconstructed BP components in a failed attempt; exact saved map restored, then
NEVER notification plus render refresh retained. No Blueprint/C++ changes or component churn.

Same-camera editor A/B: median GPU13.992ms baseline /14.107ms retained (+0.115ms;678/673 measured
frames). Initial+1.685ms mostly came from99 unnecessary velocity draws, now zero. Final detailed
GPU pass counters were unavailable/zero; global GPUTime/draw counts populated. This short
desktop comparison is not packaged/VR/90Hz acceptance. Full goal performance remains open.

Clear roots131/329, canopy and beach reviewed; root0 native camera is foliage-obstructed, not
contact acceptance.40 actual moving canopy frames exported losslessly,20/39 inspected (~3fps,
monoscopic art only). Motion predates only static-velocity optimization; final stills follow it.
Final save/reopen in PID16684 verifies full world, custom data, LOD scales and velocity flags.
LagoonLight01 then canonical restored; clean editor close and empty owners/listeners verified.
Controls aaa05-root-contact-native-1;204 protected rows/seven unrelated edits exact. No pending
callback or owner. Public launchers remain lagoon-ripples1-1; no new package yet.

Ground/beach and camp supporting passes are saved above; resume CoveIntegration01 for current playable delivery and measured optimization.

**Previous AAA-05 source checkpoint / RootContact01, from verified d49f5ebc.**
Native integration completed above; this section retains source evidence.
Classification PROGRESS; NI-AAA ACTIVE. [Source comparisons](../audits/new-island/2026-09-18-root-contact/README.md).
Saved source `artifacts/islands/island_02/root-contact-v001/DriftwoodCove_RootContacts.blend`,
SHA `9263c3ec44b0d84fd0141f2d94a9965f4cc3dd9c1b3fb962c53d7bf52b766119`.
All original 822 plant meshes/poses and accepted terrain remain exact; shared procedural
modifiers repair 231 root bases. Upper plants above local 0.65 m stay unchanged.
591 plants are unchanged. The old 233 highest-ray failures overstate local support gaps;
do not repeat that search or sink entire trees. Rejected nearest/radial projection folded
roots. Retained smooth taper/depth has no new collapsed root triangles and all 137,528
changed base samples pass actual terrain-volume checks. Unchanged plants retain the
existing 2 cm tolerance; four sparse exterior points there are below that tolerance.

Three actual matched clay comparisons improve floating feet. Saved procedural source
render also inspected. Five modifier examples match positions within 6e-8 m and normal
vectors within 1.37e-7; upper positions exact. Reopen verifies all 231 parameters.
Render modifiers enabled; authoring viewport modifiers default off to preserve shared
mesh memory. Enable one isolated plant for viewport review. Do not apply all destructively.
Blender 5.2 modifier inputs use properties.inputs.<socket>.value; receipts retain the
diagnosed old-API and serialization errors. Source parent restored and PID 5960 closed;
empty process/listener inventory confirmed. No pending callback or Unreal session.

**Native source handoff completed in RootContact01 above.** Source contact data remains authoritative.

**Previous native checkpoint / LagoonLight01, continuing verified c3e3308a.**
Classification PROGRESS; NI-AAA ACTIVE. Accepted cliffs preserved under NI-D09.
[Actual water/beach comparisons](../audits/new-island/2026-09-18-lagoon-light/README.md).
**Resume map:** `/Game/SeaplaneVR/Islands/Island02/LagoonLight_V1Trial/L_Island02LagoonLight01`,571 actors.
Map SHA `c2a918c0c40603bc2bedf8a2c478528424493ea896a413173c34938ec4d198a9`. Rollback LagoonBeauty01 exact.
Study `artifacts/islands/island_02/lagoon-light-v001`;five new packages: water/beach parents,
instances and working map. Topology011, all 822 plants and accepted rock slot 0 unchanged.

One NO_SHADOWS control confirms direct shadows create the dark water boundary; baseline
lighting restored. Retained local water illumination reduces contrast while retaining
shadows, sun, specular, refraction, opacity, WPO/physical water and home formulas. Two added
nodes, no texture samples. This is approximate art scattering, not calibrated light transport.
Fresh canopy confirmed persistent beach grid. Disabling broad sand variation did not fix
it; earlier pre-gravel views are clean. Retained beach restores macro variation and replaces
the gravel mask lattice and mismatched average colour. Grid absent in refined/reopened
canopy view, fine detail retained. No added samples. All materials compile without errors.
Only three material bindings on sea/terrain sand change; full world and separate sun/light
function/shadow property checks pass. No accepted cliff, tree placement or jetty edits.

15 actual stills reviewed including 3 reopened views; saved camera passage 43 frames, 20/40
visually inspected, all 43 exported losslessly with captured intervals. Sparse (~3fps)
monoscopic art review, not smooth-video, played flight, stereo or performance acceptance.
Save/reopen exact in PID13064; LagoonBeauty01 then canonical restored. Clean editor exit
and empty owners/listeners verified. Close RPC disconnected on exit; no repeated close.
Controls `gates/mcp/aaa04-lagoon-light-native-1` ; 160 protected prior/selector/unrelated rows
exact. No C++/Blueprint change or pending callback. Public launchers remain lagoon-ripples1-1.

**Source contact work supersedes the earlier root queue.** See RootContact01 above.
Keep LagoonLight01 as the native baseline until that repair is integrated and reviewed.
Preserve accepted cliffs, water/beach corrections, routes and the replacement canopy.
Continue natural ground transitions and beach/jetty/camp after root integration.

**Previous AAA-04/05/06 checkpoint / LagoonBeauty01, continuing verified46c69cab.**
Historical checkpoint; resume LagoonLight01 and its next action above.
Classification: PROGRESS. NI-AAA ACTIVE. NI-D09 preserves the accepted cliffs and prioritizes
trees, beach and water. All589 bulky trees were already replaced; all822plants remain.
[Actual comparisons and motion](../audits/new-island/2026-09-18-lagoon-beauty/README.md).

**Resume map:** `/Game/SeaplaneVR/Islands/Island02/LagoonBeauty_V1Trial/L_Island02LagoonBeauty01`,571actors.
Map SHA `b835cc49c0497479335ebc12f511efa69f3227b5596ebf34935355c742efb480`. Immediate rollback LagoonShore01 remains exact.
Study `artifacts/islands/island_02/lagoon-beauty-v001`;15 new packages:12 parent materials,
two instances and map. Topology011 source, mesh, accepted cliff geometry/material unchanged.

Richer green foliage, two-sided transmission and deterministic instance variation across
10 existing leaf materials; masks, all21groups/822transforms and tree geometry preserved.
Warmer sand, a narrower wet band, broad variation and restrained dry gravel patches reuse
existing samples. First gravel trial too bright/broad; refined and recaptured. Water adds
local turquoise clarity, calmer normal ripples and shallow scattering; home region and
physical water/WPO unchanged. No new texture samples. Zero material compile errors.
41bindings on23components are the only observed scene changes. Jetty and explicit corrected
caustic sunlight binding exact; no C++/Blueprint changes or callbacks remain.

23 native stills reviewed:7 before,7 first material pass,3 rejected broad-gravel trial,
3 final gravel and3 saved/reopened. Three native editor-camera sequences43/44/42frames;
frames20/40 from each inspected. Final sequence includes retained gravel. All129frames
exported losslessly at their captured intervals. About3fps sparse monoscopic art evidence,
not smooth-video, gameplay, stereo or performance approval. Home-before streaming unsettled;
no pixel-identical home claim. Distant beach patching in first reopened canopy view needs
a settled repeat to distinguish streaming from material variation.

Saved/reopened exact in PID14836. LagoonShore01 then canonical restored; clean editor exit,
empty owner/listener inventory confirmed. Close RPC disconnected on exit; native receipt
proves completion, no retry. Controls `gates/mcp/aaa05-lagoon-beauty-native-1`.
Protected priors, public launchers and seven unrelated tracked edits exact.

**Next: finish the most visible trees/beach/water integration issues under NI-D09.**
Start from LagoonBeauty01, preserve accepted cliffs. Diagnose the hard water shadow/reflection
edge with isolated lighting/reflection evidence, then correct it in a versioned local water
material; do not repeat broad tint-only passes. Resolve233 inherited exposed roots and bare
canopy-ground transitions using current terrain contacts and a versioned planting manifest.
Refine grounded upper-shore detail, then supporting jetty/camp. See lagoon-beauty-v001/next-stage.md.
The beach is mostly shaded and needs integrated review. Synchronize saved caustic sun slope
if later lighting rotates. Then measured performance, current package, played arrival and
user review. Public launchers still select lagoon-ripples1-1; no new packaged arrival.

**Previous AAA-04 checkpoint / lagoon-shore01, continuing verified addc0f6d.**
Historical checkpoint; its next-action order is superseded by NI-D09 and LagoonBeauty01.
Classification: PROGRESS. NI-AAA remains ACTIVE. All589 bulky trees already replaced;
all822plants remain unchanged. [Comparisons and moving captures](../audits/new-island/2026-09-18-lagoon-shore/README.md).

**Resume map:** `/Game/SeaplaneVR/Islands/Island02/LagoonShore_V1Trial/L_Island02LagoonShore01`,571actors.
Map SHA `37f1b374d3916f95dfe9269e16f5b45a7e7784778a7f23beee394ff781fff494`. Source/mesh remain topology011 unchanged.
Study `artifacts/islands/island_02/lagoon-shore-v001`; three new native packages (parent,
instance and working map). LagoonWater01 is the unchanged immediate rollback.

Cloned terrain rock material limits the submerged sediment mask by vertex normalZ .35–.80,
exposing the existing limestone on steep faces. No added graph nodes or texture reads;
zero compile errors. All other observed graph data and source material remain exact.
Only terrain rock-slot0 override changed; full observed world and separate corrected
sunlight binding checks passed. Water, geometry/collision, all822plants and jetty exact.

Five before/after views and two saved/reopened views inspected. Two native editor-camera
wall passes captured41/42 frames; frames15/30/40 visually inspected in each. Lossless exports
preserve all83 frames and their captured timing. Stretching is reduced; a sharper, locally
angular rock-to-sediment edge remains. No smooth-video, gameplay, stereo or cost approval.

Save/reopen exact in PID20876. Saved close and jetty views reviewed. LagoonWater01 then
canonical restored; editor clean exit and empty owners/listeners verified. Close RPC
disconnected on exit; native receipt confirmed completion, no retry. Controls
`gates/mcp/aaa04-lagoon-shore-native-1`. Protected priors, public selectors and seven
unrelated tracked edits exact. No C++/Blueprint change or pending callbacks.

**Next: AAA-06 beach/jetty/camp**, starting from this saved map. Inspect actual jetty
material bindings and close wood/barrel/shore-link views; refine wood grain/weathering,
paint wear/rust and lashings, then add a restrained camp and grounded beach detail.
See lagoon-shore-v001/next-stage.md for source facts and concrete workflow. Preserve
floating assembly/hinge contacts; verify affected geometry/motion when changed. Then
integrated lighting and AAA-08 performance/package/played arrival/user review. Do not
rebuild trees or repeat tiny water/tint studies before this broader scene progression.
Hard shadows, wet strip, angular sediment edge, repeated/melted rock forms,233 exposed
roots and unfinished beach/jetty remain. Synchronize the saved caustic slope if sun rotates.
Public launchers still select lagoon-ripples1-1; no new package or played arrival.

**Previous AAA-04 checkpoint / lagoon-water01, continuing verified82bc9bf3.**
Historical checkpoint; next action superseded by lagoon-shore01 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. All589 bulky trees already replaced;
all822plants remain unchanged. [Comparisons and moving captures](../audits/new-island/2026-09-18-lagoon-water/README.md).

**Resume map:** `/Game/SeaplaneVR/Islands/Island02/LagoonWater_V1Trial/L_Island02LagoonWater01`,571actors.
Map SHA `ed7b73e600772c121419414f16bead15046318c070ef06b66c2ee3c464d2122b`. Source/mesh remain topology011 unchanged.
Study `artifacts/islands/island_02/lagoon-water-v001`; two new native packages (light
function and working map). Limestone01 is the unchanged immediate rollback.

Near arch-foot bright vertical streaks were caused by the inherited sunlight caustic
function's XY-only projection. Current no-water, unlit and caustic-disabled controls
isolated the cause. Cloned M_LagoonCaustics01 now uses the refracted sun ray's water-entry
point within a local260–330m mask. Outside330m the home formula is unchanged. No added
texture reads; zero material compile errors. Source graph and all other observed graph
nodes/settings/outputs exact. Explicit light binding/direction/scale/fade checks supplement
the generic world observer, which does not record the light-function material.

Five before/after views, three diagnostic controls and two reopened views inspected.
Two101-frame native editor-camera passages captured; selected frames inspected, both
restore callbacks passed. Lossless animated exports retain every frame and actual capture
intervals (about3fps); no smooth-video, played-flight, stereo or performance approval.
Home shore shows no obvious water regression; animation phase/texture-streaming differences
prevent pixel-identity claims. Sun intensity/direction, water shader/height, all geometry,
collision, jetty, warm limestone, sediment, soil and plants are unchanged.

Save/reopen exact including the separate sun binding. Same-process saved arch/jetty
captures reviewed. Limestone01 then canonical restored; PID5992 clean exit and empty
owners/listeners verified. Global close RPC disconnected on exit; native receipt confirms
completion, no retry. Controls `gates/mcp/aaa04-lagoon-water-native-1`. Protected priors,
public selectors and seven unrelated tracked edits exact. No C++/Blueprint change.

**Next:** Resume LagoonWater01. Fix the separate far submerged cliff-foot texture stretch
(visible even unlit without water) with a bounded slope-aware/triplanar sediment study.
Preserve the corrected sunlight, warm dry rock, all822plants and taxi envelopes. Then
progress beach/jetty/camp detail and integrated lighting; do not repeat small tint loops.
See lagoon-water-v001/next-stage.md. Far sediment streaks, hard shadows/wet strip, repeated
rock motifs,233 exposed roots and unfinished jetty remain. If rotating sunlight, update
the saved caustic projection slope. Public launchers still select lagoon-ripples1-1;
no new package or played arrival. No pending callbacks or active owners.

**Previous AAA-03 checkpoint / limestone01, continuing verified b9c2c80e.**
Historical checkpoint; next action superseded by lagoon-water01 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. All589 original bulky trees were already
replaced; all822plants remain unchanged. [Actual comparisons and limitations](../audits/new-island/2026-09-18-limestone/README.md).

**Resume map:** `/Game/SeaplaneVR/Islands/Island02/Limestone_V1Trial/L_Island02Limestone01`,571actors.
Map SHA `fabcf4cff57b4d8254bdda8142e76e2ccb31e2e0412f5e34670da483461aa18b`.
Material study: `artifacts/islands/island_02/limestone-v001`; three native packages.
Geometry/source remain topology011 below, unchanged; no source re-export or collision edit.
`CliffTopology11` remains the unchanged immediate rollback. Source010 stays rejected.

Cloned rock parent+instance, four added nodes, only terrain rock-slot0 overridden.
RGB multiplier1.16/1.07/0.90, gain1, albedo cap0.85; dry fade20–600cm leaves submerged
colour unchanged. Original20–140cm fade was rejected for a more distinct cool foot band.
Both material compiles returned zero errors. Inherited observable graph nodes/settings
and other outputs exact; API ambiguities documented. Soil, sediment, water, lighting,
exposure, mesh, collision and all other observed world fields remain exact.
Actual viewport getter confirms Lit; six before, six initial, six revised, three saved
and two cold-process images reviewed. Small warmer-stone improvement retained; dark
shadows, the inherited wet-foot strip, broader forms, scan motifs and233 exposed roots
remain. Full AAA appearance/motion/performance/packaged delivery are not accepted.

Save/reopen exact. First owner4836 crashed during restoration because the helper held a
component from an inactive map; saved packages stayed intact. Fixed component lifetime;
fresh owner3720 reopened the exact saved world, native shade/sun views inspected, repaired
RESTORE and canonical CLOSE passed. Global editor clean exit and empty owners/listeners
verified. Controls: `gates/mcp/aaa03-limestone-native-1`; see saved-review.json.
Protected priors/public selectors/seven unrelated tracked edits exact. C filled during
this run; one old generated build archive was SHA-verified and redirected to D through
its original path (51files,2,288,926,435bytes). Receipt archived; no build was deleted.
Existing CustomDepthWorldUnits buffer/debug shader and heavy collision warnings remain;
the new material's successful compile is not a current packaged shader/performance pass.

**Next:** Resume Limestone01 on topology011. AAA-04 integrated water/shore review: inspect
actual arch-to-lagoon motion and float-height shore/jetty views against original photos1–3
and compact6. Diagnose visible water/arch interface, vertical patterns and shore contact
before changing water/material/geometry. Fix the largest confirmed defect in a bounded
island-only revision; preserve the warm stone, soil, plants, actual water height and taxi
envelopes. Shared water/light changes need home comparison. Follow limestone-v001/next-stage.md.
Public launchers still select `lagoon-ripples1-1`; no new package or played-arrival claim.

**Previous AAA-03 checkpoint / upper cliff and shoulder011, continuing b71d3e9d.**
Historical checkpoint; next action superseded by limestone01 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. All589 bulky trees were already replaced;
all822plants remain exact. [Actual comparison and limitations](../audits/new-island/2026-09-18-cliff-crest/README.md).

**Resume source:** `artifacts/islands/island_02/cliff-topology-v011/DriftwoodCove_CliffTopology.blend`.
Source SHA `3d2e601022b6a5a6f51bdda3bc17a20c5edcad9ab08773092144c0cb16f642e7`, 391,543,196bytes.
FBX SHA `d111b06984c61ff87c118eb8dd2607665522687d94ecb7fcba880470d7950427`, 298,230,284bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V11Trial/L_Island02CliffTopology11`, SHA `c979450ced5d7b0e653f09838fc7a2cba3e1531f917a941cd5d6b87e6a3e8f5b`,571actors.
Topology009 is unchanged rollback. Source010 is a rejected material experiment with five
unused native packages and NO saved map010. Terrain object SM_Island02_Continuous69;
identify source by manifests. Six011packages; only terrain mesh binding changes.

Rock-only attempt left ground shoulder smooth. Crossed radial charts were rejected.
Conforming3Dshoulder refinement preserves support/seams and measured relief. Native010
rock-role shoulder made polygon soil islands; whole-ground limestone override made the rim
uniformly pale; both rejected. Source011 keeps identical010geometry/normals and preserves
ground role2 with original per-face UV interpolation. Fourteen actual011before/after views
reviewed. Ten source010clays/root/geometry checks inherited explicitly through bit-exact
shape proof; source011 separately saved/reopened/exported. No blanket smoothing or normal
relaxation. Total1492609vertices/2985174triangles (+150158/about5.30% from009).
All2816983outside faces and822plants exact;338601root contacts unchanged;233inherited exposed.
Broad rounded forms, repeated rock motifs, roots and material/light integration remain open.

All 2,985,174 native triangles and corner positions/materials/UVs match source11.
All 44 sampled contacts pass (41hit/3clear), maximum error 0.000382280cm.
All 19 depth samples/7 static route sweeps pass.
These are sampled static checks, not played arrival or measured runtime cost.
Fullworld saved/reopened, fresh saved detail/overhead actually viewed, same editor process.
Serial Blender7536/Unreal428 then Blender5820/Unreal15732 restored canonical and closed;
empty owners/listeners verified. Controls: `aaa03-cliff-crest-source-1`,
`aaa03-cliff-topology-native-10`, `aaa03-cliff-material-source-1`, `aaa03-cliff-topology-native-11`.
Protected prior files/public selectors/seven unrelated edits exact; no storage move.
Engine CustomDepthWorldUnits buffer/debug visualization shader still fails compilation before and after import (PCD3D_SM5/FDebugViewModePS X8000). Actual textured views inspected; clean packaged shader validation remains open. Heavy collision warnings remain; no runtime budget claim.

**Next:** Resume topology011/CliffTopology11. Address T11-V1: compare actual material bindings/graphs, sunlit and shadow faces, lighting, exposure and viewport mode against original photo2 and compact photo6. Run a bounded island-only limestone material integration study with geometry/plants fixed before another microgeometry cycle. Preserve soil blending, home island, compact lagoon/arch, jetty and all822plants; any shared light change needs home comparisons. See next-material-inspection.md. Larger caps, scan motifs, inherited roots and the full art/motion/performance/package queue remain open.
Public launchers select `lagoon-ripples1-1`. No current package/played arrival/performance claim.

**Previous AAA-03 checkpoint / close ledge edges refined, continuing 9aded4b0.**
Historical checkpoint; next action superseded by topology011 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. All589 original bulky trees were already
replaced; all822 plants remain exact. [Actual comparisons and limitations](../audits/new-island/2026-09-18-cliff-edges/README.md).
Actual ten matched source clays and fourteen native images reviewed. Local angular ledge
lips now read more continuously. This is a modest close-detail improvement; broad soft
faces, smooth crest caps, coarse edges elsewhere and repeated scan motifs remain.

**Resume source:** `artifacts/islands/island_02/cliff-topology-v009/DriftwoodCove_CliffTopology.blend`.
Source SHA `7721d3209215ee053102ea277ae5ce39f27988ef564a79479f2a13ab36c18628`, 385,038,111 bytes.
FBX SHA `764fa2da93357669625cdccc6328213611c133793ab05fba3243aecc26cdd37a`, 287,132,092 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V9Trial/L_Island02CliffTopology09`, SHA `69f34c28a435f7d78b5df5ec4dfa8f6e2cf2d72b4df6eedebeee285ada2b2174`, 571 actors.
Topology008 remains unchanged rollback. Terrain object is SM_Island02_Continuous69;
identify revision by manifests. Six new packages; only terrain mesh binding changes.

Fresh source008 inspection diagnosed0.12m chart steps spanning up to0.934347m over ledges
in198..216degrees/24..38m. Two conforming adaptive passes add19,387measured surface points.
All1,398,143original vertices remain bit-exact. Replace15,190faces with53,964;2,781,052outside
faces positions/UV/normals exact. Total1,417,530vertices/2,835,016triangles (+38,774/about1.39%).
Same source008 field, amplitude, mapping and finite root-clearance guard; no smoothing or
normal relaxation. Sampler reproduces1980existing points within0.000008472m. Regional maximum
surface edge0.331096m after; >0.30m edgecount1216to7 (different edge populations).
4,252,524closed/wound edges; zero proper crossings in finite screen excluding shared,
coplanar and unchanged-only pairs. All338,601actual base samples exactly unchanged;233inherited
exposed bases remain. Export maximum normal deviation8.000003degrees. Seam metadata corrected
to parent008 IDs with all geometry arrays unchanged before save. No new materials/water.
Read-only `next-crest-survey.json` locates upper rock/root regions for the next inspection;
it includes receding sheets and is not an approved edit domain. Inspect the actual visible
crest sheet and rim/material boundary through Blender MCP before authoring.

All 2,835,016 native triangles and corner positions/UVs match the source.
All 44 sampled contacts pass (41 hit/3 clear), maximum error 0.000382280 cm.
All 19 depth samples/7 static route sweeps pass.
These are sampled static checks, not played arrival, exhaustive collision or measured runtime cost.
Full world saved/reopened; fresh saved detail/overhead actually reviewed in same process.
Blender6136 restored C26/closed before Unreal15156; all handles closed, canonical restored,
editor closed and empty owner/listener inventory verified. Controls:
`gates/mcp/aaa03-cliff-edge-source-1`, `aaa03-cliff-topology-native-9`.
Protected prior files, public selectors and seven unrelated edits exact. No storage move.
Engine CustomDepthWorldUnits buffer/debug visualization shader still fails compilation before and after import (PCD3D_SM5/FDebugViewModePS X8000). Actual textured views inspected; clean packaged shader validation remains open. Heavy collision-export warnings also remain; no runtime budget claim.

**Next:** Resume topology009/CliffTopology09. Address T8-V1 smooth crest caps and shoulders visible in detail/context and overhead against original photo2 and compact photo6. Inspect the actual crest topology and root support, then author a coherent broken-rock transition into the retained fractured wall. Preserve the refined ledges, root support, shore feet, compact lagoon/arch, jetty and all822 plants. Do not weaken the8degree normal gate or apply blanket smoothing/noisy displacement. Broad faces, other coarse edges, inherited roots and the full art/motion/performance/package queue remain open.
Public launchers select `lagoon-ripples1-1`. No cold restart/performance/played arrival/package claim.

**Previous AAA-03 checkpoint / ledge support integrated, continuing d544bc9b.**
Historical checkpoint; next action superseded by topology009 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. All 589 bulky trees were already replaced;
all 822 plants are preserved. [Actual comparisons and limitations](../audits/new-island/2026-09-18-cliff-support/README.md).
All ten actual source clays and fourteen matched native images inspected. Upper strip now
has fractured beds connecting to the wall. Smaller support patch, smooth caps, coarse
edges/soft faces and scan motifs remain; this does not complete the environment.

**Resume source:** `artifacts/islands/island_02/cliff-topology-v008/DriftwoodCove_CliffTopology.blend`.
Source SHA `8b7d6d4b10dd783c1dfd160f0cd9744e941930619c669abb99776e6fb737c685`, 382,117,043 bytes.
FBX SHA `2cb9d75230df79323e6b47294dd0b213f8be8c23010b61190274dedaffdc4802`, 282,108,044 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V8Trial/L_Island02CliffTopology08`, SHA `a1096264415db03cbc81ad34681281f6ab35b4c3c450f0de72b2b7de67598416`, 571 actors.

Topology007 remains unchanged rollback. Terrain object is still SM_Island02_Continuous69;
identify revision through manifests. Six new packages; only terrain mesh binding changes.

Selected approximately197..215 degrees, requested11..60m with measured2m crest guard.
Actual boundary10.403..42.727m;66,840faces,1,372seamvertices/two simple loops, zero crossing
or reversed projected faces. Two disconnected faces excluded. Finite support island around
plant456 replaces its full-height column; other rim columns remain. Actual84supportfaces,
1.5m margin, chart234.065..239.645m/height14.015..23.635m. Attempt1 failed exact contacts:
165rays hit new overhead relief, maxchange10.398468m; rejected before save/import, archived.
Attempt2 uses actual608footprintpoints to constrain upper relief outside radius66.702524m
over204.546821..206.495553degrees,0.4degree falloff,0.3m softness, above22.135292m.
3,754points move outward by at most0.520488m; original support/seams remain exact.
All338,601plant contact samples unchanged, zero new exposure;233inherited exposed remain.
Total1,398,143vertices/2,796,242triangles(+12,174/about0.44%),2,717,228outside faces exact.
Maxradialchange1.481061m. Finite screen4,194,363closed/wound edges, zero proper crossings;
shared/coplanar/unchanged exclusions mean no exhaustive proof. Same archived source4macro
and CC0 cliff_side field/mapping reused; no new material or water change. Normal gate8degrees.
All 2,796,242 native triangles and their corner positions/UVs match the source.
Maximum corner-normal error 0.389100 degrees. All 44 sampled contacts pass
(41 hit/3 clear), maximum error 0.000382280 cm.
All 19 depth samples/7 static route sweeps pass.
These establish sampled static geometry correspondence, not played arrival or runtime cost.


Sole Blender5820 restored C26/closed before Unreal356. Saved/reopened source and full world;
fresh saved detail/overhead actually reviewed, same process. All handles closed, canonical
restored, editor closed, empty owner/listener inventory verified. Controls:
`gates/mcp/aaa03-cliff-support-source-1`, `aaa03-cliff-topology-native-8`.
Protected priors, public selectors and seven unrelated edits exact; no storage move.
Engine CustomDepthWorldUnits buffer/debug visualization shader still fails compilation before and after import (PCD3D_SM5/FDebugViewModePS X8000). Actual textured views inspected; clean packaged shader validation remains open. See shader-warning-review.json and archived editor log.

**Next:** Resume topology008/CliffTopology08. Diagnose T4-V2 close stepped edges against the actual detail view and reference photo2/compact6; inspect surface triangle directions and bedding breaks, then author a coherent local geometric refinement. Preserve the new upper-strip integration, actual root support, shore feet, compact arch/lagoon, jetty and all 822 plants. Do not weaken the 8-degree normal gate or repeat noisy displacement/blanket smoothing/subdivision of the old folded field. Smooth upper caps, inherited roots, outer cliff and the wider art/motion/performance/package queue remain open.
Public launchers select `lagoon-ripples1-1`. No cold restart/performance/played arrival/package claim.

**Previous AAA-03 checkpoint / western flank integrated, continuing 0c4bb2a0.**
Historical checkpoint; next step superseded by topology008 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. Tree replacement was already complete;
all822 plants remain exact. [Actual comparisons, saved review and limitations](../audits/new-island/2026-09-18-cliff-flank/README.md).
All14 actual native comparisons and ten source clays inspected. The old vertical seam
and remaining long shelves on the west flank are absorbed into coherent fractured rock.
Smooth protected support strip, rim caps, coarse stepped edges and scan motifs remain.

**Resume this working revision:** `artifacts/islands/island_02/cliff-topology-v007/DriftwoodCove_CliffTopology.blend`
SHA `512779f77c55f3f3cf27749a6ccca37d7b07ee589ed1d22bee8585b1f278fa42`, 382,155,044 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V7Trial/L_Island02CliffTopology07`
SHA `4c11610215193e06eaa9b90aff3ff95d6f8290bf965d685b46a70cbca462a86e`,571 actors. Topology006 remains unchanged rollback.
Saved terrain object still `SM_Island02_Continuous69`; identify revision from manifests.
Six new packages: mesh,four unused importer materials,map. Only terrain mesh binding changes.
All822 plants,water/materials,compact lagoon,jetty,shore feet and arch preserved.

Connected selection approximately158..245 degrees uses a0..360 degree chart, actual first
radial contacts, protected roots/upper columns and2 m crest guard. Initial shoreline-boundary
vertices dipped to2.7631 m; archived before geometry and excluded faces below3.02 m.
Final154,996 faces replaced by492,670;2,010 seam vertices/edges and2,291,398 outside faces
positions/UV/normals exact;two disconnected faces excluded,three reversed projected faces
replaced. Total1,392,056 vertices/2,784,068 triangles(+337,674/about13.8%). Max radial change
3.056230 m. Finite screen4,176,102 consistently wound two-face edges,zero detected proper
crossings; shared/coplanar/unchanged exclusions mean no exhaustive proof. All338,601 plant
base samples exact,zero support change/new exposure;233 inherited exposed bases remain.
CC0 cliff_side geometry at18.3 m square/4 m relief/.12 m grid/.035 m filter/3 m seam blend;
source6 mapping retained at join with continuous flank phase/shear over172..200 degrees.
Periodic reuse remains. Normal gate8 degrees,max8.000003. FBX SHA
`5a10af60637c1e37b28bf4c0b8a59dae3582aff66b7bdfd0fba0f35d17851147`.
Native triangles/corner positions/UVs exact;max normal error0.389100 degrees.
48 contacts pass(45 hit/3 clear),max error0.000382280 cm;
19 depth samples/7 static route checks clear.

Read-only support-column diagnosis identifies192 support faces across14 plants. Plant456
has84 faces at204.498..206.738 degrees/15.515..22.135 m. Its5.58 m-wide column starts14.015 m
and continues to rim, explaining the smooth strip. Test a local support island instead of
that whole upper column next; keep actual faces/base contacts exact and inspect projected
boundary crossings before geometry. Other rim support columns are mostly short.

Sole Blender13012 restored C26/closed before sole Unreal15056. Source and full native world
saved/reopened. Fresh saved-map detail/overhead actually inspected in same editor process.
All handles closed,canonical restored,editor closed;empty owner/listener inventory and
terminal close receipt verified. Controls:`gates/mcp/aaa03-cliff-flank-source-1` and
`aaa03-cliff-topology-native-7`. No overlapping calls,timeout,restart or storage move.
Protected canonical/prior files,public selectors and seven unrelated edits remain exact.

Engine debug-depth CustomDepthWorldUnits shader failed compilation before and after
import (PCD3D_SM5/FDebugViewModePS X8000). Actual textured images inspected; clean packaged
shader validation remains open. See shader-warning-review.json and archived editor log.

**Next:** Resume topology007/CliffTopology07. Inspect the plant456 support column as a local protected island, checking projection boundaries and all actual base contacts before rebuilding. Then refine coarse close edges and smooth upper caps. Compare right/context/detail/arch views to original photo2 and compact6. Preserve shore feet, arch, 822 plants, lagoon and jetty. Outer cliff, inherited roots, beach/jetty/camp, lighting, moving review, measured cost and current package remain open.
Public launchers select `lagoon-ripples1-1`. No cold restart/performance/played arrival/package claim.

**Previous AAA-03 checkpoint / tall shadowed wall retained, continuing b7106a0b.**
Historical checkpoint; its next step is superseded by topology007 above.
Classification: PROGRESS. NI-AAA remains ACTIVE. Tree replacement was already complete:
589 bulky originals replaced + 233 retained = 822 plants, all preserved in this pass.
[Actual comparisons, saved review and limitations](../audits/new-island/2026-09-18-shadow-wall/README.md).
All 14 actual matched native images and ten source clays inspected. Long parallel shelves
on the tall shadowed wall now break into shorter beds/deeper vertical joints. Left join
and arch-arrival view improve. Retain working revision. T5-V1/T4-V1 improved/open;
T4-V2 coarse edges/soft faces/repeated motifs remains. T6-V1: far-right untreated beds,
old vertical seam and smooth flank are the next integration target. Full AAA is incomplete.

**Resume this working revision:** `artifacts/islands/island_02/cliff-topology-v006/DriftwoodCove_CliffTopology.blend`
SHA `ad6935241a7b5b49c6142947610812ec0ad82bf8a49f3a25e675db8785f2cbc4`, 365,119,539 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V6Trial/L_Island02CliffTopology06`
SHA `e4b828f5660c940ebdc2bdbe08889592f953374452c8707fe9b6f589846f3f88`, 571 actors. Topology005 remains unchanged rollback.
Saved terrain object still `SM_Island02_Continuous69`; identify revision using manifests.
Six new packages: mesh, four unused importer materials, map. Only terrain mesh binding changes.
All 822 plants, water/materials, compact lagoon, jetty, shore feet and arch preserved.

Selection approximately 77..172 degrees / 3.6..66 m follows first radial contact, protected
root support and measured 2 m crest guard. 261,065 faces replaced by 734,049 faces;
2,475 seam vertices/edges and 1,712,345 outside faces exact; 65 disconnected faces excluded.
Total 1,223,219 vertices / 2,446,394 triangles (+472,984/about 24%). Max radial change 3.321892 m;
no new point below 3 m. Archived CC0 cliff_side relief:18.3 m square/4 m height/.12 m grid/.035 m filter,
3 m seam blend with continuous sector phase/orientation variation. Periodic reuse remains.
Finite screen:3,669,591 closed consistently wound edges, zero detected proper crossings;
shared/coplanar/unchanged exclusions mean no exhaustive proof. All 338,601 plant base samples
exact, zero support change/new exposure; 233 inherited exposed bases remain. Normal gate 8 degrees,
max 8.000003. FBX SHA `1fedd8746c1835f9579c1a19e80d30cb7f05073d7ee23812e3b5603621334672`.
Native triangles/corner positions/UVs exact; max normal error 0.389100 degrees.
53 contacts pass (50 hit/3 clear), max error 0.000382280 cm; 19 depth/7 static route checks clear.

Attempt1 rejected before save:15 plants support changed/four newly exposed; preserved under
attempt-1. Root-only exclusions and rolled-crest crossings diagnosed in attempts2/3;
upper support columns plus measured crest guard fixed the chart. Never relax root gate.
Sole Blender11568 restored C26/closed before sole Unreal456. Full-world save/reopen plus fresh
saved-map detail/overhead actually reviewed in same editor process. All handles closed,
canonical restored, editor closed; empty owner/listener inventory and terminal receipt verified.
Controls:`gates/mcp/aaa03-cliff-shadow-source-1` and `aaa03-cliff-topology-native-6`.
No overlapping calls, timeout or restart. Heavy folders D-backed; no storage move this pass.
Protected canonical/prior files, public selectors and seven unrelated edits remain exact.

**Next:** resume topology006/CliffTopology06. Integrate far-right untreated long beds and
old vertical seam (T6-V1), then refine close edges. Reinspect original photo2/compact6 and actual
right/context/arch cameras. Preserve newly fractured wall, root support, shore feet, arch, 822 plants.
Do not uniformly stretch one scan around ring or return to noisy displacement/soft averaging.
Use source clays, actual native comparisons, affected checks and versioned save/reopen. Outer cliff,
233 inherited roots, beach/jetty/camp, lighting, moving review, measured cost, current package remain open.
Public launchers select `lagoon-ripples1-1`. No cold restart/performance/played arrival/package claim.

**Previous AAA-03 checkpoint / wider inner-wall integration retained, continuing 2f574fa2.**
Historical checkpoint; its next step is superseded by topology006 above.
Classification: PROGRESS. NI-AAA remains ACTIVE.
[Actual comparisons, saved review and limitations](../audits/new-island/2026-09-18-cliff-integration/README.md).
All 14 actual matched native images and eight source clays inspected. The former central
rectangular patch is absorbed into adjoining fractured wall sectors. Long shelf lips are
reduced. Retained as a working improvement; smooth outer shoulders, untreated long beds,
coarse stepped close edges and some soft faces remain. T4-V1 improved/open, T4-V2 open;
T5-V1 records the conspicuous untreated shadowed wall in the arch/right views.

**Resume this working revision:** `artifacts/islands/island_02/cliff-topology-v005/DriftwoodCove_CliffTopology.blend`
SHA `b69df909817f118eee8b863de919cc59e7a5404ff6e50affe6febcea82aff7d9`, 344,955,780 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V5Trial/L_Island02CliffTopology05`
SHA `c1bfccb0e4cec03c25e6e5d9f5d0f1130972fb5f72244c082ac0ef893713e04b`, 571 actors.
Topology004/CliffTopology04 below remains unchanged rollback. Saved terrain object is
still `SM_Island02_Continuous69`; identify revision using manifests, not object name.
Six new packages: mesh, four unused importer materials and map. Only terrain mesh binding
changes. Water/materials, all 822 plants, jetty, arch and compact composition preserved.

Irregular selection around -8..86 degrees and 3.6..34.2 m follows protected nonrock fans.
Coordinate-wrap/fork/disconnected selection errors were diagnosed before geometry changes;
258,984 faces replaced by 436,810 faces, seven reversed projected faces removed.
Total 986,727 vertices / 1,973,410 triangles (+177,826, about 9.9% over004).
All 1,408 seam vertices/edges and 1,536,600 outside faces exact. No new point below 3 m.
Archived CC0 cliff_side geometry uses18.3 m square,4 m relief,0.12 m grid,0.035 m filter,
3 m seam blend; adjoining sectors have bounded continuous phase variation. Central
mapping retained. Periodic scan reuse is not fully solved; this is not full-ring completion.
Finite screen:2,960,115 consistently wound two-face edges, zero detected proper crossings;
shared/coplanar/unchanged-only exclusions mean this is not exhaustive global proof.
All822 plant signatures and338,601 base samples exact;233 inherited exposed bases remain,
zero new. Max radial change2.752763 m. Normal gate remains8 degrees,max8.000003.
FBX SHA `d372f294f96fbd4c5985249d43de990d7b15f2b073dbadb018da96ac91205d64`.
Native triangles/corner positions/UVs correspond exactly;max normal error0.389100 degrees.
56 contacts pass(53hit/3clear),max error0.000447333 cm;19depth samples/7static sweeps clear.

Full-world SaveAs/reopen and separate saved-map detail/overhead review pass in the same
editor process. All handles closed, canonical world restored, editor closed. Empty final
owner/listener inventory plus terminal close receipt resolve shutdown transport ReadError.
Controls:`gates/mcp/aaa03-cliff-integration-source-1` and `aaa03-cliff-topology-native-5`.
Source measurement initially timed out from per-ray NPZ decompression; diagnosed read-only
Blender23872 was explicitly stopped, records archived, then empty inventory confirmed.
Sole7464 reverified exact parent/plants; caching array fixed71,841rays to1.88s. It later
restored C26/closed before sole Unreal24712. No overlapping editor/Blender calls.
Archived pine_tree_01 source moved hash-exact to D-backed storage with original junction
path preserved while apps closed;627,279,883bytes moved,C free increased36MB to623MB.
Protected sources/maps/prior packages/selectors and seven unrelated edits remain exact.

**Next:** resume topology005/CliffTopology05. Address the remaining long beds on the
shadowed inner wall and the transition at the smooth shoulder, then coarse close edges.
Inspect original photo2/compact6 and matched detail/context/arch cameras. Preserve new
integrated wall, roots, shore feet, arch and all822plants. Do not uniformly stretch one
scan around the ring or resume noisy displacement/soft face averaging/old folded-field
subdivision. Use source clays and actual native review, affected contacts/routes, then
versioned save/reopen. Outer cliff,233inherited roots,beach/jetty/camp,lighting,moving
review,measured cost and verified current package remain open. Public launchers still
select `lagoon-ripples1-1`. No cold restart/performance/played arrival/package claim.

**Previous AAA-03 checkpoint / connected inner-wall patch retained, continuing 46670385.**
Historical checkpoint; its next step is superseded by topology005 above.
Classification: PROGRESS. Tree replacement COMPLETE: 589 bulky originals replaced + 233 retained
= 822 plants. NI-AAA remains ACTIVE. [Actual source/native comparisons, saved review and limitations](../audits/new-island/2026-09-18-cliff-topology/README.md).
Sole Blender PID 15820 restored C26 and closed before sole Unreal PID 19316. New map saved/
reopened, preview closed, fresh saved-map handle opened and actual detail/overhead inspected
in the same editor process. All handles closed, exact canonical world restored and editor
closed. Terminal close receipt plus empty owner/listener inventory resolve the shutdown
transport ReadError. No authoring/game process or listeners on 8000/9876 remain.
Controls: `gates/mcp/aaa03-cliff-topology-source-1` and `aaa03-cliff-topology-native-4`.

**Resume this working revision:** `artifacts/islands/island_02/cliff-topology-v004/DriftwoodCove_CliffTopology.blend`
SHA `0c5fd091dd624eb4d62650d20f3b4f80e112d76c5360765e533cab677b7093da`, 336,881,928 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V4Trial/L_Island02CliffTopology04`
SHA `ccf9aa5503adac6603ef822e703c1aa059ce288e30cd9add1ecb0f406313c849`, 571 actors.
Source4/ShoreFoot04 below are unchanged rollback, superseded as the next working baseline.
Saved topology004 terrain object remains `SM_Island02_Continuous69`; use manifests, not
the retained object name, to identify the revision. Six new packages: mesh, four unused
importer materials and working map. No water/material change; only terrain mesh binding.

**Visual decision:** all ten actual matched panel/detail/context/overhead/arch images
inspected. Shorter shelves, coherent fractured faces and vertical breaks improve the local
wall substantially over source4 and rejected panel6. Retain as a working improvement only.
T4-V1: the rectangular patch transition is obvious, with repeated long beds around it.
T4-V2: close stepped protrusions and some soft faces remain; periodic scan reuse/wider
integration need attention. Whole-cliff N70-V1 remains open. Same-process saved detail/
overhead agree; no cold-restart, moving, performance, played arrival or package claim.

Original photo 2 and compact photo 6 reinspected. The rebuilt inner chart replaces 54,105
faces including 30 reversed projected triangles; 927 boundary vertices/edges exact. Excluded
an unintended outer-wall component and repaired one forked selection by 3 faces first.
Topology001's 85 polygon facets read as masonry; 002's 227 smaller facets still read tiled;
003's blended scan becomes porous/soft. All rejected in source clays, no saved source/native.
004 directly maps archived CC0 cliff_side displacement at 18.3 m square, 4 m relief, 0.12 m
grid, 0.035 m filter, 3 m seam blend. No stochastic face averaging or colour/material substitution.
Keep failure history; do not resume Voronoi outline tuning or the panel6 tooth treatment.
Total 897,814 vertices / 1,795,584 triangles, +125,266 triangles (~7.5%) above parent4. 179,371 new
patch faces; 1,616,213 outside faces positions/UVs/normals exact. Maximum radial change 2.6035 m.
Finite screen: 2,693,376 closed consistently wound edges, zero detected proper crossings;
shared-vertex/coplanar/unchanged-only pairs excluded, not exhaustive proof. All 822 plant
signatures and 338,601 base samples exact; 233 inherited exposed bases remain, zero new.
All terrain below 3 m and arch/shore/route envelopes protected. Normal gate remains 8 degrees,
max 8.000003. FBX SHA `6b0def241d94e93635bbbc54675e03221c83ffa570e9116bc88b5950929142dd`.
Every native triangle/corner position and UV matches, max normal error 0.386294 degrees.
54 contacts pass (51 hit/3 clear), max error 0.000418394 cm; 19 depth samples/7 static route sweeps clear.
Full-world SaveAs/reopen and separate saved-map review pass. Protected sources/maps,
prior native packages, public selectors and seven unrelated edits remain exact.

**Next:** resume topology004/CliffTopology04. Integrate adjoining inner-wall sectors with
irregular boundaries and coherent fractured faces to remove T4-V1; refine close stepped
edges without losing the new structure. Inspect reference photo 2/compact 6 and matched
detail/context before broader extension. Preserve roots, improved shore feet, arch and
all 822 plants. Do not stretch this one scan uniformly around the full ring or repeat noisy
displacement, blanket smoothing or subdivision of the old folded field. Review source
clays and actual native views, then affected contacts/routes and versioned save/reopen.
Outer-cliff plainness/deeper shelf, inherited roots, beach/jetty/camp, lighting, moving
review, measured cost and verified current package remain open. Public launchers still
select `lagoon-ripples1-1`. This local retention does not complete NI-AAA.

**AAA-03 checkpoint / inner cliff panel REJECTED, continuing 2f21de19.** Classification:
PROGRESS through an evaluated trial, no retained visual improvement.
[Actual native comparison, failures and restoration](../audits/new-island/2026-09-18-fractured-panel/README.md).
Blender PID 3784 restored C26 and closed before sole Unreal PID 25076. Unsaved preview
discarded; saved04 fully restored, then canonical restored and editor closed. Terminal
receipt plus empty owner/listener inventory resolve the shutdown transport ReadError.
No live handles or authoring owners; ports 8000/9876 unowned at this checkpoint.
Controls: `gates/mcp/aaa03-cliff-panel-source-1` and `aaa03-cliff-panel-native-6`.
Clean retained parent is saved shoreline source 4 below. Panel variants 001–005 are
temporary array prototypes. Panel006 is saved/reopened as an experimental Blender source.
Actual matched panel/detail/context clays show shorter, varied faces, but v001/v002 are
too spiky. V003's bounded relaxation became rounded and is rejected visually. V002 has
20 proper crossing pairs; adaptive v004 has 43 and is rejected. The nearest-two plane
blend was discontinuous at neighbour exchanges; v005 replaces it with continuous
normalized weights over all planes, using v002's refined parent, without the rejected
rounding. It still had 16 crossings at two small inherited folded features. V006 transports
those measured features coherently: zero proper crossings in the changed-vs-full screen,
closed consistent topology, and all 338,601 actual tree-base support samples exactly match
fresh parent4. All 822 plant signatures exact; 233 inherited exposed bases remain.
V006 matched clays warranted native review. Ten actual matched Unreal before/after views
now inspected: shorter ledges, but dense triangular teeth, diagonal slivers and ragged
thin shelves in the close view. REJECT as a working revision. Do not extend this treatment.
Source `cliff-panel-v006/DriftwoodCove_CliffPanel.blend` SHA
`8c93e7bb2b209b51a1ef70c2505a30982ba2c19c58ce793b2f717e84e81e066b`, 346,026,076 bytes.
Export SHA `72ff4fbabd21c2b346648c031e435ce2415c23ed07a54f0b52d646c70f6a0c7b`;
968,442 vertices / 1,936,840 triangles, maximum measured corner deviation 8.000003 degrees.
Native import matches all 1,936,840 triangles/material roles and 5,810,520 corner UVs;
maximum normal correspondence error 0.386294 degrees. Five saved unassigned diagnostic
packages retained; no candidate map. 54 source contact rays were prepared. Native contacts/
routes, SaveAs/reopen, played flight, performance and package are unrun after rejection.
All file pins, retained maps/sources, public selectors and seven unrelated edits exact.
Full raw source/native controls and rejected variant evidence archived with the review.
Next: resume source4/saved04. Diagnose source triangle directions against the failed
native detail view, then rebuild one small coherent patch with topology aligned to a
few authored bedding breaks and terminating fracture faces. Preserve patch boundary,
roots and shore. Judge at the matched source detail camera before larger changes/import.
Do not repeat noisy radial displacement, blanket smoothing or more subdivision of the
same field; these have failed. Do not rerun panel6 OPEN/IMPORT or extend it around the ring.
All terrain below 3 m and all 822 plant poses remain protected. Source4/map04 are still
the retained working revision; full NI-AAA and current packaged delivery remain open.

**Retained AAA-04 checkpoint / inner shoreline faceting reduced; source4 retained.**
Continued c6a42b31a796e741466acbae1824d32672a22937; classification PROGRESS. Tree replacement
COMPLETE: 589 bulky originals replaced + 233 retained = 822 plants. NI-AAA ACTIVE.
[Actual matched native/clay comparison and persistence](../audits/new-island/2026-09-18-shore-fairing/README.md).

**Retained source and underlying art priority:** resume `artifacts/islands/island_02/shore-foot-v004` and
`/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V4Trial/L_Island02ShoreFoot04`. Address N70-V1, the
larger visible reference mismatch: long repeated cliff beds, rounded oversized lips and
insufficient fracture hierarchy. Inspect one representative inner-wall panel against
original photos 2/3 and compact photo 6. Author varied fracture faces and broken ledge ends
in the continuous terrain; use the panel6 failure above to change the topology approach.
Judge close and medium-scale forms in clay and actual native views before extending.
Preserve improved shore feet, all 822 plants, real arch and route
envelopes. Do not spend the next pass merely smoothing another small submerged strip,
repeat either rejected prop scatter, freeze crude geometry or weaken the 8-degree normal gate.
SF3-V1 locally reduced, not whole-cliff solved; SF3-V2 outer plainness/deeper angular
shelf, N70-V3 local root footprints among the 233 retained plants, N70-V5 beach/jetty/camp/light/motion/cost/current
package remain open. Working retention is not final AAA acceptance.

**Previous closed native checkpoint:** no Unreal/Blender/game or listener on ports 8000/9876 at that checkpoint.
Blender PID 15100 restored canonical C26 and closed before sole Unreal PID 8956. Native saved map 03 opened
exactly (571 actors), source 4 imported/previewed, matching water copied, map 04 saved/reopened.
Fresh saved-map handle whole-world check plus actual overhead/foot images inspected in
same editor process, not cold restart. Canonical restored and editor closed; terminal
receipt/empty inventory resolve shutdown transport errors. Controls:
gates/mcp/aaa04-shore-foot-source-4 and aaa04-shore-native-4. No live handles.
Use ART_ROCK_PATCH_SHORE_FOOT4_STUDY_ helpers after official discovery to review saved04;
do not run preview OPEN/IMPORT again. Nine retained packages in study-manifest.json.

Source SHA `b195f9a529196b545be79ea117f4686bbb6f77106b96115e62ae8af7653224c8`, 331,332,078 bytes;
map SHA `cf0d660458ff8a5b7bfeeaa09a5c6594356a0a469bc73361fe3c4fac0feb0762`. Source 4 has 835,181 vertices /
1,670,318 triangles: local conforming Loop pass adds 22,621 vertices / 45,242 triangles (2.78%),
7,035 old vertices move at most 0.182530 m, edge samples at most 0.176022 m. All 910 boundary vertices remain exact;
486 strong creases retained. All 1,609,692 unselected triangles/positions/UV/normals and
822 plants exact. Independent full mesh remains closed (two faces per edge); no exhaustive
self-intersection claim. Maximum corner-face deviation: 8.000003 degrees, gate unchanged.
All 1,670,318 native triangles/material roles and 5,010,954 corner UVs match after the V flip;
maximum normal error: 0.386294 degrees. All 30 contacts pass (27 hits / 3 clear), maximum error 0.000382280 cm;
19 depth samples / 7 route sweeps clear. Static controls, not played flight.

Fresh source 3 baseline inner/outer/foot and source 4 with matching water inner/outer/foot/
overhead/home actually inspected, as were both clays. Inner triangular breaks greatly
reduced, larger connected forms retained; outer change subtle, angular shelf persists.
Matching 1024 R8 atlas SHA `db185f9a711f17d3905b366f5f3c724fa8cf6e1f8adf4bbf95a0547c8dad988d`;
73 changed pixels within the same patches + 3 m. Largest filtered depth delta: 2.5736 m; source rays
at [109.619, 152.666] m hit 4.455 m before / 13.509 m after (no upper hit), reflecting local
sampled shelf coverage. No evident new optical regression. Graph only changes the atlas;
parameters/waves/home branch exact, project-material compile errors empty. Home resource
readiness differs; no pixel-identity claim. Source 3 and all older sources/native packages,
seven unrelated tracked edits and public selectors exact. Package remains `lagoon-ripples1-1`.
Read-only camera/collision queries keep full scene checks; full package hashes verified
around mutation/save/close instead of repeated for every unchanged image.

Source 3 / map 03 remains rollback: connected feet were useful but triangulated; full history
in [prior audit](../audits/new-island/2026-09-18-local-shore-foot/README.md). Blocks1/2
scattered-rock layouts were rejected as isolated/attached tips, not coherent shoreline.
Do not reset that failure history or retry merely larger groups.

**Previous checkpoint / sparse shoreline scan layout REJECTED.** Continued
ab93cc2f147288f1c859e8f58a8d73282080669c; classification PROGRESS through an evaluated
trial, with no retained visual improvement. Tree replacement COMPLETE:589 bulky
originals replaced +233 retained =822 improved plants. NI-AAA remains ACTIVE.
[Source/native review and restoration](../audits/new-island/2026-09-18-shore-blocks/README.md).
Thirty small scanned rocks in ten groups are too sparse: pale isolated specks in the
actual inner view, barely visible outside, no useful overhead improvement. Smooth
backing and angular shelf remain. All three actual native views and two source clays
were inspected against original photo1/compact photo6. Do not repeat this placement.
No new native package/map saved; complete saved02 world restored, then canonical.

Rejected source shore-blocks-v001/DriftwoodCove_ShoreBlocks.blend SHA
1355529e5b77c86d6f36370f089252890ecc78e16a27332d542bad2af17c5969 saved/reopened with
853objects; original823objects/all822plants/terrain exact. Existing guarded scanned
ledge/boulder assets reused, fourLODs each; no new asset download. Source sampled
base distances<=-0.0507m, axis>=39.64m and turning-square guard>=43.38m. Native placement
transforms and all original actors exact. Contact/route/cost tests not run for rejected
layout; no physical/AAA acceptance inferred. Author client timed out300s but terminal
receipt confirms completion; no retry. Cache shared mesh signatures on next source
checks instead of rehashing geometry for each linked plant instance. Existing older
shore-detail-v001 untouched. Empty D-backed ShoreBlocks_V1Trial has no retained asset.

**Retained checkpoint / AAA-04: shore2 native and matching depth saved.**
Continued cf6d39d2575f01b9b4cec9d08d710b3b1bfeec29; classification PROGRESS. Tree replacement
COMPLETE:589 bulky originals replaced +233 retained =822 improved plants. NI-AAA ACTIVE.
[Actual native review and persistence evidence](../audits/new-island/2026-09-18-shore-foot-native2/README.md).

**Previous art action (superseded by source3 above):** resume source `artifacts/islands/island_02/shore-foot-v002` and saved
`/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V2Trial/L_Island02ShoreFoot02`, NOT rejected
shore-blocks-v001. Author a few connected limestone feet on the same viewed strips:
larger partly emergent masses with smaller stones grouped at their bases, rather than
ten isolated three-piece groups. Survey actual shelf contacts, preserve all822 plants,
original terrain, real arch and aircraft depth/turning/taxi envelopes. Compare matched
clays and actual inner/outer views to original photo1/compact photo6 before extending;
qualify contacts/routes/cost only for a visually useful candidate. If backing still
dominates, correct that local form instead of scattering more tiny deep props. Do not
repeat import/atlas preparation, wholesale exposed notch or bulk tree replacement.
Continue local roots, beach/barreljetty/camp, lighting and measured optimization.

**Previous owner checkpoint:** all authoring CLOSED, no Unreal/Blender/game or8000/9876 owners.
Blender14668 restored canonical C26 and closed before Unreal18816 became sole owner.
Serial official MCP OPEN inspected exact saved02 and existing rock assets; APPLY added
30preview actors. RESTORE verified complete saved02, CLOSE verified canonical/package
pins. Main CLOSE receipt plus terminal exit/empty inventory confirm shutdown despite
shutdown httpx.ReadError; no retry. No live preview handle remains. Latest controls:
gates/mcp/aaa04-shore-blocks-source-1 and aaa04-shore-blocks-native-1. Prior retained
source2 controls:gates/mcp/aaa04-shore-native-2. Seven unrelated edits, original source
baselines, source1five/saved70six/source2nine packages and public selectors exact.

Map SHA `ff27d7520c46444222496d16022a5f5d06906717db1a7af620aa7f1ab6b8dcda`.
Nine new native packages retained, recorded in source2/study-manifest.json and
native-packages.json. Only terrain mesh and declared sea material bindings changed in
the saved working map. Source70/saved70 six packages, source1 five unassigned packages,
canonical C26/V35/map, seven unrelated tracked edits and public selectors exact.
To inspect this saved map use SHORE_FOOT2_STUDY_ helpers on a fresh sole Unreal owner,
after official tool discovery. They include all current packages; old art70 helpers do
not. Do not call the preview OPEN/IMPORT sequence to review an already saved map.

Source2 blend SHA52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726;
329381255bytes,812560vertices/1625076triangles,43705vertices moved max2.6792m,
34042faces retriangulated. Source unchanged this turn. All faces touching top-1m retain
positions/topology/UV/corner normals; deformation below-1.4m,3m protection fade. Every
plant signature/elevation/beach/seabed vertex preserved. FBX SHA
6dcc7adcc12673188a841385cb3ea113855d00f069d997189b7eb1021e1d8e05.
Native all1625076triangle positions/materials exact;4875228corner UVs exact after Vflip,
maxnormalerror0.386294deg.32nativecontacts pass(29hit/3clear),maxerror0.000475cm;
19depthsamples/7route sweeps clear. Sampled static checks, not played flight or exhaustive
self-intersection proof.

Water:1024R8 atlas500m square,48.828125cm spacing, PNG SHA
82d21fbcee12bb3b23e2fdf80f334f346732c9d70c1b0beba534bf689a0ead57. Copied graph differs
only by atlas sample; parameters/waves/settings/home branch exact. Three new water assets
saved, explicit project-material compile errors empty. Engine CustomDepthWorldUnits
debug-view shader reports D3D11 X8000 separately; logged, not a project-water compile pass.

Actual geometry-only3 and updated-water6 views inspected; matching old arch reused.
Rejected source1 exposed facets are gone. Source2 visual gain is modest, atlas differences
subtle. Retained as coherent WORKING revision, not final AAA acceptance. Home water has no
evident atlas spill; images not identical because aircraft/branch material readiness
differs. Package/world preservation separately exact. N70-V1 long repeated beds/coarse
lips, V2 plain exterior/arch/bare rim, V3 local233root-footprint defects, V4 smooth
underwater strip/deeper angular shelf/missing stones, V5 beach/jetty/camp/light/motion/cost
remain open. Water occlusion does not resolve source shelf angularity.

Prior source1/native rejection and source2 boundary-fade correction are preserved in
[previous audit](../audits/new-island/2026-09-18-shore-foot/README.md). Do not repeat the
54facefold study, failed hard protection edge, stale BMesh adapter or mesh-name recovery.
No C++/Blueprint changes. Public launch remains lagoon-ripples1-1; no new current playable
package, played/headset result or final user visual approval. Original source manifests
record historical native_accepted:false; study-manifest owns this later working retention.

**Retained checkpoint / AAA-04: art70 runtime review1 complete.**
Continued05836c61a0213846d67487c0e0ad24bfbb64b7df (PROGRESS). No source or native asset
change. Saved70 world and all six packages remain exact. Tree replacement COMPLETE:
589 replaced +233 retained =822 improved plants. NI-AAA remains ACTIVE.
[Moving cameras, measurements, defects and limits](../audits/new-island/2026-09-18-native-art70-runtime-review/README.md).

**Prior next art action (now advanced in shore1/2 above):** version a local submerged cliff-foot/shore revision from source70
through Blender MCP. Inspect actual source sections at the viewed curtain/shelf; make
irregular coherent rock/sediment profiles instead of the abrupt vertical underwater
transition. Preserve the arch, central taxi/depth/turning envelopes and approved canopy.
Check the inherited V35 bathymetry atlas against changed nearshore geometry and regenerate
from source if needed. Keep current material/lighting for the first geometry comparison.
Continue local root bases, beach/barreljetty/camp, light and measured optimization next.
Do not repeat unchanged cost, moving captures, import/correspondence or nine prior water
controls; the current baseline is sufficient to proceed with art. Smooth motion/LOD and
current package/gameplay still need later acceptance evidence.

Eight warmed desktop CSV visits,300 raw frames each, all2400 retained; no shots during
timing. GPU median ranges: aerial9.45-9.46ms, arch10.50-10.52, jetty8.12-8.23,
innerwall12.04-12.92. Inner p95 up to14.04ms/max21.20. D3D11/SM5 forward MSAA4,
RTX3070/driver560.94, UE5.8.2. Source70 reduction is not by itself runtime qualification.
Inner basepass~3.48ms, shadowdepth~2.76, prepass1.61-1.77; water translucency~0.03ms.
Do not assume water is the main cost. RenderThreadTime near0.0003ms is anomalous;
retain raw values but do not claim render CPU pass. Not90Hz, packaged or headset proof.

Actual moving images: taxi85frames~2.93fps; wide orbit118frames~4.09fps. MP4s retain
observed request intervals without interpolation, full decode passed. Direct viewport
2038x788/FOV90; CSV systemresolution1920x1080 is not viewport-size proof. Selected12
native frames across taxi/close/wide orbit actually viewed; not all playback judged.
N70-V1..V5 remain: repeated beds/coarse lips, plain walls, roots/bare rim, abrupt submerged
profile, unfinished beach/jetty/camp/light. Sparse captures do not qualify shimmer/LODs.
Initial highres taxi stalled and yielded4frames; first direct capture omitted required
captureTransform and was cancelled/restored; fixed client passes observed transform.
Initial orbit cropped coast; revised300m radius/265m altitude includes whole silhouette.
Targeted window capture included an old firewall prompt and was not used for scene
evidence; no permission changed. Do not repeat these failed capture methods.

Controls:gates/mcp/aaa04-art70-runtime-1; retained helper:
artifacts/islands/island_02/native-art70-review-v001. Owned ART70_REVIEW_ dispatcher
supports INSPECT/COST/MOTION_TAXI_STREAM/MOTION_ORBIT_STREAM/STATUS/CANCEL. Study OPEN
required. Exact world/packages pinned; version and adapt scope for intended new art.
All callbacks terminal/restored; STUDY_CLOSE restored canonical world. Official editor
CLOSE receipt and clean exit confirmed despite transport ReadError during server exit.
Final Unreal/Blender process and8000/9876 listener inventory EMPTY. No live handle.
Source70, six saved70packages, canonical sources/map, public selectors and seven unrelated
tracked edits exact. NoC++/BP changed. protected-final.json owns checks;
checkpoint-head-verified.json owns scoped Git/LFS proof. Public package remains
lagoon-ripples1-1. Full AAA environment and playable delivery are unfinished.

**Retained checkpoint / AAA-03: source47/native30 retain saved native art70.**
Continued afa4aecd2e4d0b57127630f3b1f60851ef09f36b (PROGRESS). Source70 corrects
normal storage in69, and the reduced terrain has now been imported, reviewed, checked
against source, and saved in a separate native art map. This is retained art progress;
NI-AAA remains ACTIVE. Tree replacement COMPLETE:589 replaced +233 retained =822plants.
[Actual views, defects, checks and resume operations](../audits/new-island/2026-09-18-angular-limestone-native-revision/README.md).

**Prior next action (runtime review now completed above):** continue from the saved70 native map rather than repeating IMPORT/APPLY
or correspondence on unchanged terrain. Read70/study-runtime.py and study-manifest.json.
Use a fresh sole Unreal owner/serial official MCP to OPEN the study, inspect moving
lagoon/arch views and measure its actual cost. Then prioritize coherent water/shore,
submerged cliff-foot profiles and local tree-base integration, with the remaining rock
defects below guiding further source work. Continue beach/barreljetty/camp, lighting,
motion, measured optimization and a current playable delivery. All are still in scope.

Persistent map: /Game/SeaplaneVR/Islands/Island02/CliffContinuous_V69Trial/L_Island02Art70.
SHAfba19a3e2b012f94d080521977f322de4d4ebd06be746e385e1df88ef14a80a0.
Six new packages retained in that D-backed folder: one mesh, four unused importer
materials, and the map. Actual mesh slots reuse existing rock/ground/sediment materials.
70/study-manifest.json pins all six hashes;70/study-world.json.gz pins the full saved scene.
Save As/reopen matched the complete world graph after map-name normalization. A fresh
STUDY_OPEN and actual reopened aerial also passed; STUDY_CLOSE restored canonical world.
The owned two-line CONTINUOUS69_ dispatcher route is deliberately RETAINED for reopening
this persistent revision; the earlier temporary-branch restoration plan is superseded.
Geometry/tool alias69 identifies actual source70 by export path/hash, not its numeric name.

Official modes (fresh run_id; list_toolsets/describe_toolset first):
ART_ROCK_PATCH_CONTINUOUS69_STUDY_OPEN from a clean canonical map;
ART_ROCK_PATCH_CONTINUOUS69_STUDY_VIEW_AERIAL / VIEW_WIDE / VIEW_RIGHT / VIEW_ENTRANCE /
VIEW_BEACH / VIEW_OFFSHORE; ART_ROCK_PATCH_CONTINUOUS69_STUDY_CLOSE before editor close.
Review helper enforces exact retained packages/world. Version intended later edits and
adapt the scoped helper; do not relax preservation checks or call old ARCHIVE_REMOVE.

Source70: artifacts/islands/island_02/cliff-cage-v070/DriftwoodCove_AngularStudy.blend,
327760967bytes,SHA40a57e8c81c0e40d7c5e0848d77ce57439497ea0a470bcd6b5246d4aa6e3329b.
823objects: terrain812560vertices/1625076triangles plus822 improved plants.
Geometry/UV/roles and every plant signature exact to69. Source67 had9028204triangles;
the82% reduction is relative to that study, not a measured runtime improvement.
FBX146068572bytes,SHA10dbc512ac8d1bd8b29b9eb2769a225ee389988f5f81694b0e47aa2591aa3e84.
ExpectationsSHA4b2e4e549139d21bafb477c95be04116712ffeb37df7c132a7df1fe865629e2f.

Saved69 export initially FAILED before FBX:INT16_2D custom_normal storage had113142corners
over the unchanged8.01deg limit,max9.226224deg. Controlled FLOAT_VECTOR corner storage
reduced intended-normal error1.244551deg to1.2e-6deg. New70 saves/reopens explicit float
normals exact;maxface8.000002693deg,zeroover8.01. All failures/control evidence retained;
the gate was not weakened. Two saved70 clays actually viewed. Source69 stays unchanged.

Native render correspondence: all1625076triangles/4875228corners positions and material
roles exact;UVs exact after V inversion;maxnormalerror0.386295deg,zero invalid normals.
All822 plants at exact saved70positions (811 differ from canonical);unrelated actors exact.
120 fixed native complex-contact queries PASS:119 first hits and one clear segment,
maxcontacterror0.000474241cm. Distributed material/spatial controls plus nine arch rays,
independent first-hit source intersections against all triangles. Sampled physics only.
All19depthqueries meet6m and seven landing/taxi/arch/return/60mturning sweeps are clear.
No played flight/taxi or full root support claimed. No C++/Blueprint changes.
Collision/navigation export reports1625076faces with a high-triangle warning; counts
alone do not prove complete collision identity. Build-memory estimate2489.2MB vs prior67
13.78GB is not measured runtime/VRAM/headset performance. Native dump warns cooked CPU
conversion lacks Allow CPU Access (game does not use that conversion). Baseline debug
shader X8000 warning retained; actual captures render, not all debug shaders claimed good.

All14 new native images actually viewed:four canonical before,nine after,one saved aerial.
N70-V1: clearer horizontal beds, but long repeated ledges and coarse/serrated close lips.
N70-V2: plain upper/exterior/arch transitions and broad bare rim surfaces.
N70-V3: pre-existing exposed root skirts remain unqualified.
N70-V4: abrupt submerged profiles and unfinished water/shore integration.
N70-V5: pale regular beach/jetty, absent finished camp, lighting/motion/performance pending.
These are working images, not user-approved final AAA quality.

Root context: same233 full-footprint defects were diagnosed on69; unchanged five-probe
tests do not establish full contact. Tree565's4.328574m highest-ray difference was an
overhead ledge, not support movement: actual local support changed about2mm. Preserve
approved canopy appearance while fixing bases with local/inside-volume/overhang-aware
checks and actual views. Do not repeat the unchanged128928-candidate placement search
(only19of233 seated), sliver-repair loops, manufacturedV1 or unrestrictedV3 decimation.

Canonical production V35/C26 remains unchanged;source63 is the native-qualified rollback,
source67 the construction comparison. CanonicalmapSHAcc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1;
C26SHA6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a;
V35SHA7dc7f3866de96e08e4d38410fba739c40ab0351b2010b4fc85f78585b8957d99.
Public launchers still select lagoon-ripples1-1. No new package or final user review.
Prior arch-water audit still applies: side outlines follow physical cliff/sea silhouettes;
the broad dark band is arch shadow. Do not repeat those unchanged nine controls or
introduce a spatial shader blend based on the earlier mistaken seam inference.

Ownership: Blender24920 restored canonicalC26 clean and closed before Unreal21472 opened.
All Unreal operations terminal, study saved/closed, canonical map restored clean. Official
CLOSE wrote its receipt and editor logged clean exit; HTTP client ReadError occurred as
the server exited. Do not repeat it. Final editor/process/8000/9876inventory EMPTY.
No live handle or callback. Source47/native30/70/audit and retained native packages are
D-backed. source47/protected-final.json verifies protected sources, map, selectors and
all seven unrelated tracked edits exact. source47/checkpoint-head-verified.json owns the
scoped Git/LFS checkpoint proof. Prior detailed source69 authoring evidence is retained
in [angular reduction audit](../audits/new-island/2026-09-18-angular-limestone-reduction/README.md).

**Previous checkpoint / AAA-03: source44 saved continuous limestone candidate67.**
Continued verified cc2a80277238ce507e3a69dee3a8291d9aac64f8/source43 (PROGRESS).
The stronger broad bedding improves back/right wall coherence and reduces blank forms.
All 16 source clays were actually viewed, including seven from the saved/reopened source.
67 is selected for further qualification, NOT native acceptance or production promotion.
Source63 remains the native-qualified rollback; production remains V35/C26.
Full NI-AAA ACTIVE. Tree replacement COMPLETE: 589 replaced +233 retained =822 plants.
[Candidate, reviewed views and defects](../audits/new-island/2026-09-18-continuous-limestone-candidate/README.md).

Candidate artifacts/islands/island_02/cliff-cage-v067/DriftwoodCove_ContinuousStudy.blend
SHA139a5c915838d5a1ac79f8f903125bbf9dc5d564f1ed58cd8f125ffb25535068, 576501361bytes.
Saved/reopened signatures exact: 823objects =one continuous terrain +822 plants.
Terrain4514124vertices/9028204triangles, four existing material slots with new 8m box UVs.
All plant meshes/materials/originalXY/yaws/scales preserved; 811 root heights adjusted,
maximum0.214050293m. Existing centre/four0.3m-foot support criteria and protected prisms
pass for all822. These five probes DO NOT establish full scaled trunk-base contact:
root638 looks perched in its saved clay (N67-V3); inspect its actual footprint next.

Construction: raw0.25m voxel remesh with volume preservation/adaptivity/pole fixing OFF.
Initial raw9054656triangles had32precision failures/30native collapses; collapse17short
edges removes34faces, maxmovement3.788841468e-6m. Clean9054622triangles passed topology,
precision/native-collapse and finite proper-crossing screens. Broader scanned/jointed
radial sculpture changed425404vertices, max5.642838m, Zexact. Final raw remesh9028240faces;
removed36zero-area faces with ZEROcoordinate movement. Old lower04/05 patch was not frozen.
Final terrain closed/wound, zero proper crossings/precision/native collapse failures in
the source screen; minarea4.354660632e-9m2 /native4.376471043e-5cm2. Not native verification.

Root relocation proposals V2/V3/V4 support816/818/820 respectively, never applied.
Read-only spacing-disabled diagnosis supports821 but adds7spacing pairs, never accepted.
Instead scoped local bedrock footholds preserve all establishedXY: 4426vertices change
max0.673878m, then258vertices around638 max1.231152m. Final rooted2 geometry passes the
same screens and all822 original five-probe criteria without relaxing thresholds.
Material roles transferred from actual63nearest faces (maxdistance2.955525m); UVs are
regenerated, not identical old UVs. Prototype14degree-clamped angle-weighted normals
still require edge-connected fan/export/native fidelity review. Native29 NOT started.

Remaining visual defects: N67-V1 softened fine ledges; N67-V2 comparatively plain upper/
exterior surfaces and arch underside; N67-V3 actual638 trunk footprint contact; N67-V4
unreviewed material/UV seams, native appearance and9million-triangle cost. Source clays
show no final water/shore/jetty/light/motion/performance/package/user approval.
Root proposal V1 failed numpy-int64 JSON serialization. Saved-preview V1 failed tuple/
JSON-list signature comparison before images; V2 normalizes representation, verifies
exact signatures and renders all seven saved-source views. Both failures retained.
One inline state helper failed cp1252 decoding and was fixed using UTF8; no duplicate MCP.

All operations terminal. Official Blender MCP was serial with sole PID21232/9876.
Source63 restored clean after studies; canonical C26 reopened clean,840objects, then
Blender closed through MCP. Final owners and8000/9876listeners empty; Unreal never opened.
No live handle to poll. Canonical map/source, launchers and seven unrelated tracked edits
exact. Source63SHA183cb536e5a6e0ba64c95412c33634199f2631ceb375aaa8f0fd3c85ccc1a829 exact.
Source44/67/audit are D-backed. Checkpoint includes final blend, rooted2/material-UV data,
scripts/configs/reports and16images. Six regenerable intermediate NPZ caches remain onD,
hash-listed separately and excluded fromGit. Source44/checkpoint-head-verified.json owns
the exact Git/LFS handoff after commit. No new current playable package has been delivered.

NEXT source45: inspect actual scaled trunk-base support, especially638, on saved67 before
claiming visual root completion. Keep all822 improved models and establishedXY/yaw/scale.
Then qualify67 export/normals/materials and fresh arch/route/shore contacts for native29.
The prior two-sector importer cannot be run unchanged against this one-mesh candidate.
Do not promote on topology alone: assess actual Unreal views and measured cost, resolve
the listed art defects, and continue water/shore/beach/jetty/light/motion/package work.
Preserve63rollback andV35/C26. Do not repeat rejected65/66methods or tree replacement.

**Previous checkpoint / AAA-03: source43 studies65/66 rejected;63 remains the working base.**
Continued verified57435261a82bd800848844f764f90a259369d6c1/source42 (PROGRESS).
This continuation established a causal remeshing fault and reviewed21 actual clays;
neither study qualifies as improved art or a new saved source. Production remainsV35/C26.
FullNI-AAA ACTIVE. Tree replacement COMPLETE:589 replaced +233 retained =822 plants.
[Reviewed studies, decisions and exact manifest](../audits/new-island/2026-09-18-continuous-exterior-studies/README.md).

Study65 used a shared4x24x3m Freudenthal Y-volume map, with complete root-support
faces protected. Independent88704tetrahedra:positive Jacobians0.928226471..1.059313456.
Conform completed687.9s despite the300s client observation timeout; recovery confirmed
the same operation and clean63. No duplicate call. 2850594->5205246triangles.
New-vertex conditioning removed4364slivers within0.5mm, preserved all original vertices,
and left5200882triangles:all11units closed/wound, zero precision/native collapse failures,
all822roots pass, but25proper crossings remain. Six matched clays show negligible visual
gain for the added triangles.65 NOTSELECTED;do not continue precision micro-repairs.
Corrected residual diagnosisV2 reproduces25float32-only crossings;none infloat64,
reference or original parents. V1 firstnine paired04/05attributions were wrong due to
face ordering. V2 is authoritative;no tolerances/exclusions were relaxed.

Study66 made a continuous exterior from all18actual63terrain meshes using Blender
voxel remeshing. All15clays reviewed:coarse baseline/scanned,fine baseline/scanned,
and fine unprojected baseline xcontext/wide/right. Coarse0.35m rounds ledges away;
fine0.175m/adaptivity0.25 shows faceting and spikes. Broad blank faces and different
wall treatments persist. Scan relief does not resolve the whole-wall art mismatch.
Fine baseline FAIL:14764proper crossings,2precision failures,2native collapsed faces.
Fine scanned FAIL:15068crossings,same2degenerates. Both closed/wound.
At the same0.175m/adaptivity0.25, disabling ONLY volume preservation reduces crossings
to76;4source precision failures and2native collapsed faces remain. Thus most baseline
faults predate sculpting and arise from volume-preservation reprojection. This is a
useful construction finding,not accepted geometry. No version of66 selected.
Fine preserved-volume supports792/822sameXYroots;805needZchange,max0.201542m.
Unprojected supports788/822;816needZchange,max0.216537m. These are proposed-ground
diagnoses;no trees moved. Coarse geometry and unprojected-scanned geometry/previews
UNRUN. No UV/material transfer,arch/routes/shore contacts or native trial for66.

All operations terminal. Every prototype restored63 clean;canonicalC26 reopened clean.
Blender23096 closed through official MCP;final engine/game owners and8000/9876listeners
empty. Unreal never opened. No live handle to poll. Source43/studies65/66/audit D-backed.
63SHA183cb536e5a6e0ba64c95412c33634199f2631ceb375aaa8f0fd3c85ccc1a829 exact.
Canonical source/map,old launchers andseven unrelated tracked edits exact. No new
playable package,flight,moving water/jetty,performance,headset or final approval inferred.
The scoped checkpoint includes scripts/configs/geometry diagnostics/per-sector payloads
and21images. Two large derived65union caches remain local onD,hash-listed separately
in the audit manifest,deliberately excluded fromGit;not needed by the next study.
Source43/checkpoint-head-verified.json owns the exact Git/LFS handoff after commit.

NEXT source44: isolate raw remeshing before adaptive simplification. Inspect63 and the
recorded66results;test a fresh0.25m voxel exterior with volume preservation,adaptivity
and pole fixing disabled. Check geometry and matched views before further work. If
usable as a construction surface,apply deliberate broad reference-led limestone forms
before final remeshing instead of warping simplified triangles. Passing topology alone
does not justify rounded or incoherent art. Require a clear whole-wall visual gain.
Any changed exterior needs fresh roots,arch/routes/shore,normals,material/UV and native
fidelity checks before promotion. Native29 has NOTstarted. Preserve63rollback andV35/C26.
Do not repeat guessed cap removal,weak65precision repair or completed tree replacement.
Continue toward coherent cliffs,shore/water,beach/jetty,light,motion,performance and a
verified playable package;the full goal is incomplete.

**Previous checkpoint / AAA-03: source42 study64 rejected;63 remains working base.**
Continued verified8aa6fe674a9de7ad7225eafef811e5e5539eb7dc/native28 (PROGRESS).
Whole-wall studies tested broader03..13 arc, not another lower04/05 micro-pass.
Twelve actual clays reviewed:baseline63,beds-a,fractured,scan-beds xcontext/wide/right.
Analytic beds rejected for artificial continuous ribbons. Scanned relief improved
coherence but failed3262 proper crossings and74 root controls; no candidate saved,
exported or imported. Source63 remains native-qualified working base; productionV35/C26.
[Actual studies and failed geometry diagnosis](../audits/new-island/2026-09-18-whole-wall-coherence-study/README.md).
Full NI-AAA ACTIVE. Tree replacement COMPLETE:589 replaced +233 retained =822 plants.

Broader unchanged63 baseline passes same10-unit screen over11sectors:zero crossings,
zero precision/collapsed faces,closed/wound,all822 roots pass. Thus failures are caused
by study64 shaping. Screen is within-unit:04/05 paired exterior plus nine independent
sections; shared-vertex neighbours/coplanar containment excluded. No whole-world proof.
All candidate shared used vertices exact andallZ/unused coordinates exact are necessary
but insufficient. Camera attribution:context04/05/06,wide06..10. Survey40mm/clay24mm;
attribution is not native image evidence. All source clays use matched prototype normals,
not final edge-connected fan/native proof. ExistingCC0 cliff_side scan reused with provenance.

Four analysis-only connected-exterior attempts FAIL topology. Opposite duplicate removal:
96wrong-incidence edges. Common-vertex face classifier:394;historical cap attempt:10533;
mixed exact/lineage attempt:2105. None was saved to a scene; no connected screen ran.
Do not use these arrays as repaired meshes. Different refinement histories invalidate
coordinate-only cap classification and the guess that07/08's last918 faces are caps.
Current-source tree-support reconstruction records4110 centre/foot probes and5111
unique vertices on complete top-hit triangles. Future guards must protect whole support
faces with a smooth fade and recheck actual first-hit heights/normals/relief.

All operations terminal. Every prototype reopened63 clean. CanonicalC26 reopened clean;
Blender14496 closed through official MCP. Final engine/game owners and8000/9876 listeners
empty. Unreal never opened; no live handle to poll. Source42/study64/audit D-backed.
63SHA183cb536e5a6e0ba64c95412c33634199f2631ceb375aaa8f0fd3c85ccc1a829 exact.
Canonical source/map,old launchers andseven unrelated tracked edits exact. No playable
package,flight,water/jetty motion,performance,headset or final visual approval inferred.

NEXT: source43 whole-wall study from63. Design deformation/refinement that preserves
closed section surfaces and joins using actual current topology and verified cap lineage;
do not repeat failed cap guesses or unchanged64 shaping. Use64/root-support-faces.json
androot-support-points.npz to protect complete tree support. Prove source geometry before
saving/exporting,then review context/wide/right against compact reference6 andlatest
native63. Source42/checkpoint-head-verified.json will own exact scopedGit/LFS handoff.
Only a qualified new source proceeds to fresh native29; no native29 started. Continue
whole-cliff/shore/water/beach/jetty/light/motion/performance/package scope. Do not restart
the completed tree replacement or unchanged63 qualification.

**Previous completed checkpoint / AAA-03: source63 qualified in native28; next working base.**
Native28 continued verified6eeeb917804bf5fb31afeefaff3288095d7d3c27/source41 (PROGRESS).
Unreal11888 inspected canonical V35/C26, imported/previewed63, passed corrected CHECK,
captured ten matched views, restored the entire canonical world, archived/removed six
trial packages and closed normally. All operations terminal; final engine/game owners
and8000/9876 listeners empty. No live session to poll. Blender never opened this turn.
**Tree replacement COMPLETE:589 bulky originals replaced +233 retained =822 plants.**
Full NI-AAA remains active. Do not restart tree replacement or unchanged63 qualification.
[Native63 comparison and checks](../audits/new-island/2026-09-18-continuous-lower-relief-native/README.md).
[Source41 study62/qualified63](../audits/new-island/2026-09-18-continuous-lower-relief-source/README.md).

63 SHA183cb536e5a6e0ba64c95412c33634199f2631ceb375aaa8f0fd3c85ccc1a829.
Parent61 SHA fdf32a561ac2ee5667ab65b4111edbd88e9c4ec5334c635c4b96cf83fdd0762a exact.
63/native-decision.json selects63 as the next art WORKING BASE. Its older candidate-
status.json is historical source-only evidence. Production remains V35/C26, not63;
both public launchers still select old lagoon-ripples1-1. No current package delivered.

Actual native geometry matches source:04=462050,05=543138 triangles; pair1005188,
502596 welded union vertices,1050 shared edges, closed/oppositely wound. Coordinate
error zero.877504 declared normal faces/2632512 corners pass1degree limit, maximum
0.382227230degree. Same triangle count as61. Source14degree and finite crossing gates
unchanged.822 native root controls,7 static route sweeps and16 jetty contacts pass.
Home529actors/1697packages and41destination actors preserved. Static water_valid=false;
no dynamic jetty/water, played flight, movement, timing or headset acceptance inferred.

545 fresh first hits pass, max0.00176820045cm. Regions:317distributed/focused,
24refined_lower,12waterline_repair,24new_broad_wall,24waterline,24lower,12right,
48shared_boundary,60fold_transition. CHECK1 failed one owner: lower63-SM_Island02_
Sector_05-lower-0. Full fresh DIAG confirmed one discrepancy. Independent current all18
source arrays prove exact coincident05/06 triangles at the same first point/parameter;
actual imported float32cm triangles independently match. CHECK-interface-2 permits
only that pair on that ray;544 owners unique. Original rays/export and failed result
preserved. No old exception copied; all ray positions and2cm tolerance unchanged.

Ten fresh native images, all five prior61 native images and compact reference6 actually
viewed. Recorded camera positions/targets match; FOV not independently measured.63
reduces lower quarter-metre cell faceting without more triangles; large ledges remain.
Some small contours soften; accepted only as a local working-base tradeoff. Wide gain
is modest. Broad upper/left blank faces and coarse right neighbour remain inconsistent;
regular thin bedding, straight vertical slits, repeated scan motifs, waterline streaks
and unfinished beach remain. Whole lagoon is substantially below reference AAA.

Source41 history:study62 unguarded bicubic failed84 proper crossings in five folds;
guarded cubic retains measured fold-triangle bounds+0.3m margin with0.75m fade and
waterline/perimeter collars.63 changes103316/116017 vertexX values,max0.105923/0.114700m;
allYZ,UVs,roles,topology,unused entries,external joins,840poses,838other objects and822
plants exact. Immediate61 lineage is identity in interpolated63_reference_vertices;
older refined61_*/broad59_*/conforming57_* remain historical. Full finite screen0crossings
excludes shared-vertex neighbours/coplanar containment; no global theorem.12sourceclays
reviewed and63 saved/reopened. Do not rerun unguarded cubic unchanged.

Six native63 packages SHA-archived under63/native-packages, external-referencer checked
and removed. All2778 previous packages and full world exact. Canonicalmap/V35/C26,
parent61, bothselectors and seven unrelated tracked edits exact. Native28 audit/raw
manifest and scoped Git/LFS checkpoint preserve this stage. Editor near-zero tangent/
binormal and CPU-access warnings retained; no cooked-build inference. No C++/BP change,
foreground-readiness retry, moving/performance/package evidence or final approval.

NEXT: source42/study64 from qualified63. Shift to whole-wall coherence: inspect the
broad upper/left panels and coarse right transition, identify their exact source sectors
and boundary/root constraints, then study larger irregular fractured limestone beds
with sharp undersides and varied depth across the visible wall. Compare context/wide
clays against reference6 early, before dense remesh/import. Keep local63 progress;
do not spend another pass solely refining lower-grid interpolation. Reject melted
stone or more repetitive thin ridges. Preserve lineage, external joins,822plants,
arch/jetty/routes and unchanged geometry/normal/contact limits. Qualify selected source
and fresh native only for actual changes. Continue shore/water/beach/jetty/light/moving
review/performance/current playable package scope after broader cliff work.

**Previous completed checkpoint / AAA-03: source61 qualified in native27; historical base.**
Native27 continued verified e28c51742c5c72677bd51f7d7a24109369087859/source40.
All operations are terminal. Unreal8436 inspected canonical V35/C26, imported and previewed
61, passed corrected CHECK, captured ten matched native views, restored the full canonical
world, archived/removed six trial packages, and closed normally. No Blender opened.
Final engine/game owners and listeners8000/9876 are empty. No live session to poll.
**Tree replacement is COMPLETE:589 bulky originals replaced +233 retained =822 plants.**
Do not resume replacement or requalify unchanged61. Full NI-AAA remains active.
[Native61 comparisons, validation and restoration](../audits/new-island/2026-09-17-refined-lower-wall-native/README.md).
[Source61 studies and qualification](../audits/new-island/2026-09-17-refined-lower-wall-source/README.md).

61 SHA fdf32a561ac2ee5667ab65b4111edbd88e9c4ec5334c635c4b96cf83fdd0762a.
Parent59 SHA eb6f0024130da0eb5326f9ad65365e8770a1aabdc308fd5462b406bf40b81965 exact.
61/native-decision.json selects61 as the next art WORKING BASE, not production promotion
or final AAA acceptance. Canonical production remains V35/C26; source-only status files
are historical. Both public launchers still select the old lagoon-ripples1-1 package.

Actual source/native pair:04 has462050 triangles and231551 used welded vertices;
05 has543138 triangles and272095 used welded vertices. Total1005188 triangles,
502596 welded union vertices,1050 shared edges, closed/oppositely wound with no unmatched
edges. Native positions/triangles exact.877504 declared smooth faces/2632512 corners pass
unchanged1degree accuracy; maximum error0.382227230 degrees. Source14degree deviation
limit, finite crossing screen and native-centimetre precision checks unchanged.
All840 source poses,838 other objects and822plants exact; new refined61_* metadata owns
immediate59 lineage, max reconstruction error0.498915mm. External deformation/error zero.
Historical conforming57_*/broad59_* and unused bookkeeping vertices remain historical.

485 fresh first hits pass, max error0.001180486cm; coverage317 distributed/focused,
24refined_lower,12waterline_repair,24new_broad_wall,24waterline,24lower,12right,
48shared_boundary. CHECK1 failed one owner at lower61-SM_Island02_Sector_05-lower-0.
DIAG confirmed exactly one discrepancy. Fresh all18-source proof found exact coincident
05/06 triangles at the same first-hit parameter/point; native proof found both exact
quantized triangles in actual imports. CHECK-interface-2 allows ONLY that pair on that
ray;484 owners remain unique. All485 rays/points and2cm threshold unchanged. Originals
and failed CHECK/diagnosis preserved. No59 precision exception or blanket neighbour rule.
822 native root controls,7 static route sweeps,16 jetty contacts pass. Home529 actors /
1697 packages and41 destination actors unchanged. water_valid=false in static editor;
this does not verify live water/jetty movement, played flight or runtime performance.

Ten fresh canonical-before/61-after images, all five prior59 native images and reference6
actually inspected. All five recorded camera positions/targets agree; native FOV was not
independently measured. Lower limestone bedding now continues through the old8..13m shelf.
Local waterline repair has no visible spike/hole in inspected views. Wide gain is local.
Close views still show regular quarter-metre facets and straight dark grooves. Unworked
upper/left panels, coarse right neighbour, vertical cuts, repeated scan motifs, waterline
streaks and unfinished beach remain. Whole lagoon is substantially below reference AAA.
Pair cost grew25.5% vs59; editor collision-triangle warnings retained, no timing claim.

Full world restored; six61 packages SHA-archived under61/native-packages and referencer-
checked removed. All2778 previous packages exact. Normal LogExit plus empty owner/listener
inventory verifies closure; MCP client ReadError occurred during exit and was not retried.
Canonical map/V35/C26,parent59, both launch selectors and seven unrelated tracked edits
exact. Native27 audit manifest/raw and scoped Git/LFS verification persist the checkpoint.
No C++/Blueprint change, no package/foreground-readiness retry or final approval claim.

Prior native27 next action (source41 completed above): study62 from qualified61. Diagnose sample-cell interpolation versus
normal fans; test continuous relief interpolation on the existing finer mesh before
adding triangles. This is a hypothesis, not a proved remedy. Inspect context/foot/right
clays against reference6 early. Preserve sharp geological bedding and reject melted rock.
Keep source lineage, external joins,822 roots, arch/jetty/routes and unchanged geometry,
normal and contact limits. Use finite crossing/scope checks then fresh native28 for any
selected revision. Continue remaining whole-cliff/shore/water/beach/jetty/light/motion/
performance/package work; do not rerun unchanged qualification or tree replacement.

Source40 history:24 clays compared59/unfold/shear/compressed/fine-alternate/fine-collar.
Unfold introduced848 crossings; coarse0.5m fields stayed faceted. Fine0.25m precision
slivers needed33006 link-safe collapses of new endpoints; a1.5m local collar removed
three remaining waterline crossings (max4.7879cm on6500 vertices). No gate weakened.
Actual61 saved via60/save-refined61.py. DO NOT RUN unused60/save-candidate61.py or
review-saved61.py; they target the rejected compressed variant. Source finite screen
excludes shared-vertex neighbours and coplanar containment; no global theorem claimed.

**Previous native checkpoint / AAA-03 source59 qualified in native26; historical base.**
Continues verified559dd22ec5eb63bec20e04aecd8d9dcead267115. Native26 complete: Unreal8416
inspected canonicalV35/C26, imported/previewed59, passed corrected CHECK, captured ten
matched native views, restored full canonical world, archived/removed six trial packages
and closed normally. Final engine/game owners and8000/9876 listeners empty. No Blender
opened this native session. Tree replacement COMPLETE:589 bulky originals replaced,
233 improved retained=822. Do not resume tree replacement or requalify unchanged59.
[Actual native comparison, checks and restoration](../audits/new-island/2026-09-17-broad-limestone-native/README.md).
[Source studies and qualification](../audits/new-island/2026-09-17-broad-limestone-source/README.md).

Saved59 SHAeb6f0024130da0eb5326f9ad65365e8770a1aabdc308fd5462b406bf40b81965.
Parent57 SHA9c5be963590b3e14ea8b8943a01066e7a68c67cc16fb7b919de22aa0b32b4016 exact.
59 is selected as the next art WORKING BASE, not production promotion or final AAA
acceptance. Canonical production remains V35/C26.59/native-decision.json owns selection;
source-only candidate-status/manifest/58 decision are historical. Full NI-AAA active.

59 changes68485/125891 vertexX values in04/05,max1.836380/2.213860m from57. Same topology:
366526/434660triangles=801186,400595 welded used vertices,980 paired edges. Source saved/
reopened scope, roots, normals, precision and finite crossing screen pass. All YZ,
below8m,unused vertices,external caps,UV/roles/stable chart/historical metadata exact;
840 poses,838 other objects,822 plants exact. The finite screen excludes shared-vertex
neighbors and coplanar containment, not a global nonintersection theorem. Immediate57
provenance is broad59_reference_vertices/source_faces; conforming57_* remains historical.

Actual Unreal LOD0 triangles/positions exact. Paired exterior closed/wound,980 shared
edges exact, no unmatched/bad-winding edges.673502 declared smooth faces/2020506 corners
pass; max angular errors04=0.378719917deg,05=0.382227230deg below1deg. All450 first hits
pass,max0.001067396cm. Coverage318distributed/focused,24broad wall,24waterline,24lower,
12right,48shared boundary.822 plant ground controls,7 static routes and16 jetty contacts
pass. Home529actors/1697packages,destination41actors preserved. No C++/Blueprint change.

CHECK1 failed actor identity for04-role0-1: actual03,point error0.000938131cm. Complete
read-only diagnosis found only that discrepancy plus the already-proved05/06 cap tie.
Float64 all18 source intersections found04 then03 separated0.000336882cm; these are
DIFFERENT triangles, not an exact tie. Independent float32-centimetre source calculation
predicts03 first by0.000041455cm. CHECK-precision-2 found both exact quantized triangles
in actual native meshes and passed with ONLY03 allowed for this one unchanged ray.
450 source rays/expected points/export contact hash and2cm position threshold unchanged.
449 unique native owners remain, including this precision-derived owner, plus one exact
05/06 cap tie. Preserve failed CHECK/diagnosis, both proofs and successful CHECK. Do not
turn this into a blanket neighbouring-actor allowance or change source geometry to fit.

Ten fresh before/after views(context,foot,wide,right,detail),three prior57 views(context,
foot,wide) and reference6 actually inspected. Before is canonicalV35/C26, not57. All5
before/after positions/targets exact;4 match prior57 definitions,right is new. FOV not
independently measured. Actual59 middle/upper beds have more irregular overlaps,shorter
recesses and less conspicuous straight grooves than57. Wide improvement modest/local.
Lower8m remains faceted with slit grooves;8..13m blend makes a pronounced shelf. Coarse
right neighbour,soft unworked upper/left panels,repeated scan motifs,vertical cuts,
waterline streaks and unfinished beach remain. Whole lagoon still substantially short
of reference quality. No final user visual approval or whole-island AAA claim.

RESTORE verified full canonical world. Six59 trial packages SHA-archived under59/native-
packages and referencer-checked removed; all2778 previous packages exact. Unreal8416
LogExit and final empty owner/listener proof establish normal shutdown. Close client
ReadError occurred as server exited; not retried. Canonical map/V35/C26,parent57,both
launch selectors and7 unrelated tracked edits exact. Source39/native26 complete, no
live engine ownership. Native26 manifest/raw holds exact helpers/results/failures.

Prior59 next action (source40 now completed above): candidate60 from saved59 addressed lower8m and
pronounced8..13m shelf with coherent overlapping limestone planes that continue into
the middle wall. Inspect full context/foot/right against reference6 early. Preserve
external supports,actual paired topology,822 roots,arch/jetty/route envelopes. Avoid
repeating rejected broad smoothing or crossing-prone lower displacement and avoid
adding more scan detail over the same coarse planes. Use a bounded geometry revision,
then finite crossing/contact/scope checks and fresh native27 for the selected candidate.
Do not rerun unchanged59 qualification. Continue the remaining whole-cliff/shore/water/
beach/jetty/light/motion/performance/package work. User tree replacement remains complete.

58 history retained: broad94%/50x37m/filter0.3m looked melted,140crossings;layered82%/
17x10.5m/filter0.055m had842crossings;8refinements left395lower crossings/814100triangles.
Chosen collared59 preserves below8m,blends8..13,801186triangles and0screened crossings.
Source39 seventeen clays actually viewed,including2 failed black wide captures retained.
Source39 three setup errors before mutation corrected and archived. Do not repeat58.

Prior57 qualification:450contacts,822roots,7routes,16jetty,801186triangles,673502normalfaces,
max0.383020464deg. [57 native audit](../audits/new-island/2026-09-17-conforming-limestone-native/README.md).
Package foreground readiness remains unanswered. No boot retry/selector change,
dynamic water/jetty,moving/VRperformance,playedarrival/headset or final approval claim.

**Previous checkpoint / AAA-03 bounded lower blend51 qualified; art incomplete.**
Continues verified f052c70c. Tree replacement COMPLETE: 589 originals replaced,
233 improved retained, 822 exact. [50 studies and51 Unreal review](../audits/new-island/2026-09-17-bounded-lower-cliff-blend/README.md).

Saved/reopened 51 SHA 548c851efea8941319ba48d943e438893f168da6071cab86363d0d3465a68249; immediate49 SHA
2b7304de60338668106941869f886e57781156d4bd5c0e712e0edf77bce35716.
51 is the next WORKING BASE, not production promotion or final AAA acceptance.
Same 408680 triangles;12976/58756 vertex X changes max 0.593269/0.729336 m. All YZ,
UVs, roles, provenance, paired 6333-face closure,232-face external caps and below 3 m exact.
Shared closure 3 m physical freeze / 5.5 m fade; projected roots 2 m freeze / 4 m fade.
All 822 plants,840 poses and 838 other objects exact. Source scope/roots, geometry, joins,
normals, local delta, closed topology and centimetre precision PASS. Full-precision
FLOAT_VECTOR/CORNER normals; max intended deviation<25 degrees, encoding<0.000003 degrees.

50 failures retained: lower/wider planar and angular charts fold;05 lower boundary
7 crossings. Floor-safe warp 8.30127 m movement rejected. Bounded50 passed 822 roots but
failed 23 crossings (20 shared-cap, 3 nearby wall). Collared50 passes 822 roots and 0 candidate
nonadjacent pairs / 0 crossings after exclusions; not a global nonintersection theorem.
Nine 50 clays, matched 49 foot baseline, two saved 51 clays, two prior 49 native images
and 12 fresh native views actually inspected. Fresh before=canonicalV35/C26, not49.
Actual 51 context/foot shows modest softer lower/right blend. Coarse protected foot,
long dark grooves, straight joints and even panels remain. No broad propagation yet.

Native23/Unreal 14072 INSPECT2/IMPORT/APPLY/CHECK passed.408680 triangles exact;
294121 declared faces / 882363 corners max 0.378437 degrees.244 first-hit contacts,
max0.001356093cm;7 routes clear;16 static jetty contacts pass. Home 529 actors /
1697 packages, destination 41 actors, 822 plants exact. water_valid=false; no dynamic water /
jetty, played arrival, motion/performance/headset, new package boot or final approval claim.

Focus helper initially wrote 144 contacts then MCP rejected None; fresh read-only proof
verified completion, no rerun; copied helpers return fixed. Native LIST1 ConnectError
before startup; LIST2 passed after listener ready. INSPECT1 missed material-inspect.py,
no mutation; helper copied and fresh INSPECT2 passed. Preserve raw failures.
Blender 1948 reopened canonical 26 and closed. Unreal 14072 restored full world; 6 trial packages
archived 51/native-packages then referencer-checked removed; all 2778 prior packages exact.
Final owners / 8000 / 9876 listeners empty. Source33 / native23 complete; use fresh controls / owner.
Canonical map / V35 / C26, parent49, seven unrelated edits and both selectors exact.
Package foreground readiness unanswered; no boot retry or selector switch.

The former51 next step is superseded by the saved53/native queue above. Prior49 evidence: [integrated border](../audits/new-island/2026-09-17-integrated-cliff-border/README.md).

**Previous checkpoint / AAA-03 continuous fractured47 qualified; art incomplete.**
Continues verified3446c1c4. Tree replacement COMPLETE:589 originals replaced,
233 improved retained,822 exact. [46 studies and47 actual Unreal comparisons](../audits/new-island/2026-09-17-continuous-fractured-beds/README.md).

Saved/reopened47 SHA f741542402e94356b694761280c7d5ede184ffa5523d89acdec233413a3417a0;
parent45 SHA d587dd009a6a2d453e521ef4e5f1ecce6db52f0bb1e79489814165c3d323eb7a.
47 is the next technical/art WORKING BASE, not final AAA acceptance or production
promotion.46 is temporary studies only. Six46 clays, three saved47 clays, parent45
detail clay/two native views and ten fresh native images were actually inspected.

Diagnosis:45 Gaussian erosion has nonzero bed endpoints.2700finite edge samples found
jumps up to0.137422m; shallower46 still0.061840m; continuous runouts0.000000519m across
a0.0000002m Z interval. This sampling is not a global theorem. Chosen fractured46 adds
continuous piecewise-planar ledge variation.47 retains45 topology/UV/roles/provenance,
allYZ, old vertices, caps,840poses,822plants and838otherobjects. Only33013/26059 new45
vertexX values change, maximum0.639347/0.544994m.441552triangles unchanged.

Saved-source scope/roots822, geometry, joins, normals, localdelta, closed topology and
centimetreprecision PASS. Finite crossing screen0nonadjacenttestedpairs after exclusions,
not global nonintersection proof. Flat04/05 normals0.033742/0.053582degrees; smooth
intended0.069462/0.065931; final fan deviation<25. Encoder fallback unused (iteration0).
Topology helper wrote its full PASS proof, then MCP rejected its None return. Explicit
return fixed; no geometry/guard change or invented clean initial call. Unchosen46
shallow/runout normal errors exceed0.1; those are unqualified study evidence.

Native21/Unreal19316 LIST/DESCRIBE/INSPECT/IMPORT/APPLY/CHECK passed.441552triangles
exact;218316declaredfaces/654948corners,max0.380965degree<1.0.208first-hitcontacts,
max0.000851cm;7routesclear;16staticjettycontacts pass. Home529actors/1697packages,
destination41,822plants exact. water_valid=false: no dynamicwater/jetty, playedarrival,
motion/performance/headset pass or final user visual approval inferred.

Actual Unreal views show shorter/quieter dark bedding bands and better interior
variation than45. Still defective: triangular serrations in inherited coarse boundary
strips, identifiable rectangular worked perimeter, some continuous grooves, inconsistent
adjoining cliffs. Keep47 as working source; do not propagate unchanged as final art.

Blender18616 reopened canonical26 clean then closed. Unreal19316 restored full world;
six trialpackages archived47/native-packages then referencercheckedremoved. All2778
productionpackages exact. Unrealclosed; final owners/8000/9876listeners empty. Parent45,
canonicalmap/V35/canopy26/parent38, seven unrelated edits and both selectors hash-exact.
Source31/native21 complete; use fresh controls/owner for the next trial. No packageboot
retry or launcher switch. Archive manifest owns exact hashes, images and raw results.

NEXT: From saved47 and its actual Unreal focus/context images, prioritize the inherited
boundary geometry and organic integration into neighbouring rock. Do not spend another
pass only changing interior amplitude. Inspect actual domains and use conforming local
topology;42's failed broad support/projection remains unqualified. A larger treatment
requires newly proved geometry/support, not copying that failed extension. Preserve
accepted tree quality; any deliberately necessary support adjustment must be explicit,
not a falsified exact-preservation pass. Recheck normals, roots, joins, first-hitcontacts,
routes and matched actual views before propagation. Continue water/shore, beach/jetty,
lighting, motion/performance and playable delivery afterward. NI-AAA remains active;
foreground startup readiness unanswered, so no blind packageboot retry.

**Previous checkpoint / AAA-03 layer-aligned45 technically qualified; art incomplete.**
Continues verified4863dd91. Tree replacement COMPLETE:589 bulky originals replaced,
233 improved retained,822 exact. All822 saved-source roots pass; native canopy preserved.
[44 studies and45 actual native review](../audits/new-island/2026-09-17-layer-aligned-strata/README.md).

Saved/reopened45 SHAd587dd009a6a2d453e521ef4e5f1ecce6db52f0bb1e79489814165c3d323eb7a.
Immediate parent43 SHAb62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812.
45 is the validated topology/provenance and bounded-normal WORKING BASE, not final art
or a production-map promotion.44 is temporary studies only, with no saved blend/native.

Ten44 studyimages actually viewed:35/75degree normals, layer-remesh, quieter relief and
bounded normals, each detail/context. Pure smoothing leaves sawteeth;75degree pairwise
fans can swing140degrees from a face and are rejected. Breakthrough: actual43 local
wall disksY170.5..208,Z10..33,X<60 have positive physical(-Y,Z) projection and simple
inclusive boundaries. This does not validate41's failed broad projections. Bed-shoulder
aligned CDT preserves every old boundary edge. Quieter relief uses35percent erosion,
0.045/0.010m medium/fine noise and0.7m boundary blend. Bounded normal fans enforce final
25degree face deviation with35degree edge adjacency, avoiding transitive oversmoothing.

45 keeps every43 vertex, unselected face/corner UV, common/external cap and838otherobjects
exact.840poses/822plants exact. New vertices interpolate43 reference attributes with
explicit remesh45 provenance. Initial vertex-UV collapse failed on real48.05unit seams;
new triangles instead use a coherent physical(-Y,Z) metre chart. Retained originalUVs
exact; production limestone remains world-projected. Failed0.2604degree smooth encoding
was fan merging. Cyclic rotations did not fix it; explicit intended fan edges do. No
rotations in successful45. Sourceflat04/05 errors0.033742/0.053582degrees; smoothintent
0.035324/0.084890, allunder0.1. Intended face deviation<25degrees. No guard weakened.

Source scope/roots822, joins, normals, localprovenance, closed oriented topology and
centimetreprecision PASS.04:311629vertices/194234triangles (97119usedvertices),
05:232496/247318 (123661used). Total441552triangles versus43's624820,29.33percent fewer.
Historical unused bookkeeping retained. Shared6333capfaces/605edges and232external
capfaces each exact. Source finitecrossing screen0nonadjacenttestedpairs afterexclusions;
not a complete globalintersectionproof. Three saved45clays plus43detail actually viewed.

Unreal15476/native20 serial LIST/DESCRIBE/INSPECT/IMPORT/APPLY/CHECK passed. InitialLIST
ConnectError was startup timing; secondLIST succeeded.441552native triangles exact;
218316declaredflat/smoothfaces654948corners matchsource,max0.375707degree<1.0.
208first-hitcontacts(80distributed+64focus04+64focus05),max0.000935cm.7routesclear;
16staticjettycontacts pass. Editor water_valid=false; no dynamicwater/jetty, playedarrival,
performance or VR pass implied. Home529actors/1697packages,destination41,canopy822 exact.

Ten fresh matchednative images actually viewed:before/after focus/detail/context/lagoon/
join. Before=canonicalV35,after=temporary45; materials/light/cameras matched. Interior
faceting and ledge aliasing improve. Majorremaining defects: excessivelycontinuous dark
bands, long shelf/plank profiles, stepped joints/boundary strips, rectangular treatment
perimeter and inconsistent adjoining cliffs. Do NOT propagate this relief unchanged.

Blender13892 reopened canonical26 clean andclosed. Unreal15476 RESTORE passed; sixtrial
packages archived45/native-packages thenreferencercheckedremoved. All2778production
packages/world restoredexact. Unrealclosed normally; checknative20owners/finalcontext
receipts for exit/transport detail. Finalengine/listener inventories empty. Source43,
canonicalmap/V35/canopy26/parent38, sevenunrelatededits andbothselectors hash-exact.
Dispatcher addsCAGE45 routing. No packagebootretry or launcher switch. C30/native20 are
finished controls; use fresh IDs/owner/control directory for the next trial.

NEXT: Resume saved45 with the actual native images and references. Hold material/light
fixed while reducing long unbroken shelves through shallower varied bed relief and
finite runouts. Keep valid aligned topology; constrain narrow fracture edges instead of
hiding aliasing with more smoothing. Integrate organic transitions within the proven
domain; do not widen into42's failed roots/crossings. Recheck source/native normals,
roots/joins, contacts/routes and matched real-material views before propagation. Then
continue water/shore, beach/jetty, integrated lighting, motion/performance and playable
delivery. NI-AAA active, no final visual approval. Foreground startup readiness remains
unanswered; no blind packageboot retry. Strict package and old selectors unchanged.

**Previous checkpoint / AAA-03 coherent strata43 technically qualified; art incomplete.**
Continues verified6b1663cd. Tree replacement COMPLETE:589 bulky originals replaced,
233 improved retained,822 exact. All822 saved-source roots pass, native canopy preserved.
[42 diagnosis and43 actual native review](../audits/new-island/2026-09-17-coherent-strata-native/README.md).
[41 working direction](../audits/new-island/2026-09-17-coherent-strata-study/README.md).
[Previous local base38](../audits/new-island/2026-09-17-broken-limestone-ledges/README.md).

Saved/reopened43 SHAb62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812.
Immediate parent38 SHAc630102e4b180698cc21b704315a722ae594d039f4bd4c7280fe8f5e1c38f143.
Source42 SHAfa7f06228d6cfda0e04f959e32af12e98f575049fb323b555e1a18fd6913548c is rejected
technical evidence, not a base to import. Source43 is retained as a technical working
basis for refinement, NOT final visual acceptance or a production-map promotion.

42 replaced41's unqualified BMesh subdivision with explicit conforming midpoint splits.
The rejected BMesh method retained original IDs but produced43 four-face edges. New
refinement keeps all old vertices/reference attributes and interpolates UVs/provenance;
57585/47139 new vertices on04/05. Five rounds do not prove a global0.22m edge bound.
External caps stay exact. Actual-perimeter common-cap reconstruction uses two convex
interior diagonal flips to remove tiny boundary ears without moving positions. Diagnosed
cyclic corner/UV rotations resolve source normal precision; no tolerance was loosened.

42 saved successfully but failed5root supports (IDs186,334,442,604,607;3–20mm changes)
and1448finite intersection pairs (04:11,05:1437;4wall-cap,1444wall-wall). C28 repair-study
narrows field upperY to209m, Zsupport9..34m and cap collar5..35m. Saved43 uses these
bounds;41's underlying weathered field is unchanged. Three43 and three42clay images,
one38comparison and original-reference2/compact-reference6 were viewed.

43 source delta/reference/UV, roots822, joins, exterior, normals, topology and centimetre
precision PASS. Counts04:278616vertices/219714triangles;05:206437/405106. Used vertices
109859/202555; remainder is preserved historical bookkeeping. Paired caps6333faces,
605boundary edges,232external faces each. Geometry screen reports0nonadjacent tested
pairs after neighbour/coplanar exclusions; not a complete global intersection proof.
Source normal max04/05:0.045635/0.068104degrees, under0.1. Cyclic rotations:04face98159
and05face184879, both1. Source43 retains historical refinement42_* provenance key names.

Unreal8180/native19 serial LIST/DESCRIBE/INSPECT/IMPORT/APPLY/CHECK completed. Two meshes
match624820triangles.399921flat faces/1199763corners match source normals, maximum
0.381968degrees under1.0.207first-hit contacts PASS, max0.001700cm. Seven route sweeps
clear;16static jetty contacts pass. All822plants and home529actors/1697packages preserved.
Static editor results do not prove flight/taxi, dynamic water/jetty, performance or VR.

Ten matched native images were actually viewed (focus/detail/context/lagoon/join).43
adds coherent layers but close views show flat triangle facets, serrated ledge/joint
edges and over-deep continuous black grooves. The safe support boundary reads as a
rectangular patch in lagoon views. Do not propagate this unrefined surface or claimAAA.
Keep43 as a technically validated follow-on source; production was restored exactly.
Six trial packages archived under43/native-packages after referencer checks, then removed
from active Content. All2778production packages/world restored. No saved map change.

Blender14972 reopened clean canonical26 and closed. Unreal8180 closed normally; CLOSE
client got httpx.ReadError during exit, confirmed LogExit: Exiting and empty final process/
8000/9876listener inventories. C28/C29/native19 controls and raw results are archived.
Canonical map/V35/canopy26/parent38, seven unrelated edits and both selectors hash-exact.
Dispatcher adds only two CAGE43 routing lines. No package boot retry or launcher switch.
Prior strict package PASS stands; foreground-startup readiness is still unanswered.

NEXT: Resume from saved43 and actual native images. First separate interior triangulation
faceting from silhouette defects with a controlled split-normal study, preserving real
bedding/fracture creases. Keep explicit geometric-flat faces separate from deliberately
smooth shading, and verify intended source/native normals; never relabel failed normals
as passes. Correct serrated geometry with controlled local topology or a proved valid
surface parameterization;41 physical-Y/Z and stable_chart projections remain unqualified.
Break/soften continuous dark slots and integrate organic transitions within43's proven
safe domain. Do not widen back into42's failing roots/crossings. Compare matched clay
and native real-material focus/detail/context/lagoon/join views before propagation.
Then continue water/shore, beach/jetty, integrated lighting, motion/performance and playable
delivery. Preserve822plants, arch/shore/aircraft/jetty envelopes and home island. NI-AAA
active; no blind boot retry. Native19 is complete and closed; use a fresh owner/control
directory for the next native trial, not repeated completed operation IDs.

**Previous checkpoint / AAA-03 direct bedding surface; native import FAILED.**
Continues verifiedf974f49c (104paths,85source files,13actual images). Tree replacement
remains COMPLETE:589 bulky originals replaced,233 improved retained,822 plants exact.
[Source31,9 viewed images and import diagnosis](../audits/new-island/2026-09-17-bedding-surface/README.md).

Saved/reopened31 SHA5af91b866e7927c02617f02af43d6e03561b92735968ee31635a139b2808c29f.
Immediate art parent29 SHA8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b.
Final X(Y,Z) uses64 irregular bedding triangles/45controls over localY168.8..179.2,
Z13.5..21.3m, with parent-exact boundary fade. Removes old ledge2/etched field inside
the core; no additive volumes. Only04 changes:193483vertices/386448triangles
(+9183/+18366 versus29),05 exact29 at156433/312348. Other839objects/840poses exact29;
838others exact canonical26.26 inserted welds stay20um rendered/60um reference,
no original welded. Ten original UV corners restored. Original29 maxdisplacement1.048519m.

Author1 fails one source corner-normal guard at0.125498degree. Read-only cyclic-order
probe finds rotation2 gives0.001608degree. Author2 rotates face89371 and corresponding
UV corners; positions/connectivity/winding unchanged. Saved maxnormal0.077558degree;
0.1degree guard unchanged. Roots822,joins7853faces/605edges,external232-face caps,
shore,exterior/UVs and source geometry pass. Minareas3.855571e-10/3.646700e-10m2.
Intersection screen excludes adjacent/coplanar cases and tests0nonadjacent pairs;
no global nonintersection proof. High triangle cost/tiny triangles remain.

Native IMPORT fails exact triangle correspondence before any APPLY:386446 triangles
versus386448source. Read-only complete native section comparison proves only faces
38501/38502 missing, no unexpected triangles. Source vertices176205/176206 round to
the same centimetre float32 position; two triangles become zero-area and are removed.
Sector05 import not reached. No31native normal/route/contact/jetty pass, after images
or visual retention.46distributed+37focused source contacts are prepared, NOT native
verified. All37focused use80cm total normal segments against18source meshes.

UNAPPLIED CORRECTION: import-loss-analysis.json proves one float32 X step at vertex176206,
46.90081787109375→46.900814056396484m (3.814697um), makes all04native areas positive
(minimum3.984271e-6cm2). Six incident faces keep winding; allY/Z,indices,UVs,other
positions and shared caps exact. This offline proposal is not an authored/native pass.

Actually viewed2matched source clays,4fresh canonical native baselines and3previous29
native comparisons, plus laterreference6. Source31 removes the old slot in its core,
but broad stripes/abrupt vertical boundary are concerns. No native31 visual verdict.
Keep29 as local ART base;31 may seed32 solely for this numeric correction before
native review. Do not roll31's unreviewed layout across the island.

Five failed unbound packages archived/hash-verified/referencer-checked/removed viaMCP;
full world stayed exact and all2778 original packages exact. Blender14984/source17
closed from clean canonical26; Unreal18064/native10 exited normally. Close-client
ReadError pairs with logExiting and empty owners/listeners. No pending operation.
Canonical map/V35/canopy26,7unrelated edits and both old launch selectors exact.
Two old flat audit folders/107files were hash-verified and redirected toD, recovering
349MB onC; source17/storage-redirect.json journals. Bulk source/audit/controller onD.
Prior strict package PASS stands; foreground startup readiness remains unanswered.
No boot retry/selector switch. Full NI-AAA ACTIVE; no visual/gameplay/performance approval.

NEXT: create fresh32 from exact31 through Blender MCP, apply only the analyzed3.814697um
vertex176206 X correction; preserve face89371 ordering, every other position/UV/index,
822plants/caps/shore and31art layout. Rebuild geometric flat normals; save/reopen and
repeat affected original normal/area/preservation checks. Add centimetre-float32
triangle-area/duplicate-point preflight BEFORE export. Do not recut or weaken gates.
Then serial native exact triangle/normal import, early same focus/detail/wide cameras,
and affected contact/routes. If broad stripes/vertical border remain artificial,
reject layout and use staggered layer ends/irregular widths instead of a rectangular
patch, extra boxes or smoothing. Preserve31failed evidence. Complete broader art,
water/shore/jetty/light,motion/performance,verified startup and user review afterward.

**Previous checkpoint / AAA-03 connected fracture group REJECTED visually.**
Continues verified552a4f2b. Original bulky-tree replacement remains COMPLETE:
589 originals replaced and233 improved plants retained; all822 plants remain exact.
[Audit,13 actual comparisons and construction failures](../audits/new-island/2026-09-17-connected-fracture-group/README.md).

VISUAL DECISION: REJECT30 as an art replacement. Actual Unreal focus/detail show
box-like extrusions, triangular dark pockets and an oversized underside shadow.
Wide lagoon shows the new dark cavity; old etched seams still cross the new shapes.
This is technically qualified diagnostic evidence, not a new visual baseline.
KEEP29 as the local art base; keep30's active-segment cutter as a construction tool.
Production remains canonical V35/canopy26. No rollout or visual approval of30.

Archived source30 saved/reopened SHA
869dfcf3ed2c7a5ffbdb75cf4bac2b37c4ef3bd9b89db40080553cfd1b0354f7.
Exact immediate parent29 SHA
8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b.
Three overlapping positive planar fields and one oblique recess replace old ledge2.
Only04 changes relative29:189495vertices/378472triangles (+5195/+10390);05 exact29.
Other839objects/840poses exact29;838otherobjects exact canonical. Original28ledge3
retained. Maximum extra original29 vertex displacement1.150231m. Final78 inserted
near-corner welds stay within20um rendered/60um reference and200 operations.

Four failed author attempts preserved. Attempt1 stops at bounded-weld assertion,
without diagnostics distinguishing count/distance. Attempt2 uses active intersection
segments and passes geometry but one inserted triangle has0.193244degree normal error.
Attempt3 isolated-normal encoding does not help. Attempt4 finds no valid diagonal
rotation. Attempt5 moves the right upper fracture boundary21.00→20.95m, removes that
intersection layout and passes original normal construction. Zero diagonal rotations;
no rejected normal isolation in final source; no normal/area/weld guard relaxed.
Source30 normal max0.070404degree; minareas7.09958e-10/3.64670e-10m2.822roots,shared
7853faces/605edges,both232-face external caps,shore,exterior/UV and normals PASS.
Finite intersection screen tests0 nonadjacent pairs and excludes adjacency/coplanar
cases; no global nonintersection proof. Thin/redundant triangles remain unoptimized.

Nonmutating export PASS. Native coordinates exact;561291flatfaces/1683873corners match
source normals, max0.383916degree under1degree guard.74contacts (48distributed+26focused)
pass, maxerror0.00170185cm. Two recess contacts use5cm total segments because longer
normal segments hit opposite faces first; all attempted lengths/hits retained.
7route sweeps,822plants/ground controls,jetty static contacts,529homeactors/1697home
packages PASS. These editor checks are not played-arrival,moving-jetty or headset evidence.
13 actual images: two source clays,eight fresh native pairs and three previous29 native
views. Native cameras exact29; fresh before is canonical V35/canopy26,not source29.

Native trial restored exactly; six temporary packages archived/removed; all2778 original
Content packages exact. Blender19960/source16 closed clean from canonical canopy26.
Unreal18420/native9 closed normally; close-client ReadError paired with engine Exiting
and empty final owners/listeners. No pending operation. Canonical map/V35/canopy26,
seven unrelated edits and both old launch selectors exact. Bulk files onD junctions;
C has about43MB free. Prior strict package PASS stands. Startup readiness unanswered;
no boot retry or launcher switch. Full NI-AAA ACTIVE.

NEXT: start from29, NOT30. In the same bounded ledge2 area, replace the final wall
surface with intersecting reference-led bedding planes, rather than adding positive
envelopes on top of the old etched field. Sample the parent boundary for exact joins;
remove the old ledge2 and stamped seams inside that local replacement. Use irregular
broken ends and restrained recess depth, with30's active-segment cutter. Review the
same native focus/detail/wide cameras early. Reject extruded boxes,triangular black
pockets or continuous slots. Preserve822roots,caps,UV provenance,shore and navigation.
Do not roll30 across the lagoon or return to smoothing-only experiments. Optimize
redundant interior triangles before wider rollout. Whole environment,water/shore/jetty,
lighting,motion/performance,current startup and user review remain open.

**Previous checkpoint / AAA-03 varied ridge-aligned group.**
Continues verified checkpoint702d64bb. Original bulky-tree replacement is COMPLETE:
589 originals replaced and233 improved plants retained; all822 plants remain exact.
[Audit, actual comparisons and failure history](../audits/new-island/2026-09-17-varied-outcrop-group/README.md).

Cage29 is saved/reopened from exact immediate parent28. Three more outcrops (1,2,5)
have ridge-aligned edges, varied plane slopes and oblique ends. Existing28ledge3 stays.
Source artifacts/islands/island_02/cliff-cage-v029/DriftwoodCove_CliffCage.blend
SHA8adc6fa0e3af5aeecf290cad8b2a5cdb540584055b980d7711534c762860d82b.
Immediate parent28 SHA9c30cf3616ed4c9e400b8947397abdfdd45936e30b5aedba7d8a8971be5512cc.
04 has184300vertices/368082triangles (+12070/+24140);05 exact28 at312348triangles.
Maximum extra displacement of original28 vertices0.454281m. All839 other objects and
840 poses exact28;838 other objects exact canonical. Original28ledge3 vertices exact.

Author1 caught7 original UV corners changed by BMesh interpolation (max5.72205e-6).
Exact original parent-corner transfer fixed construction. Attempt2 saved/rendered, then
join failed: external cap303faces instead of232, although cap vertices had not moved.
Failed source/code/results/two viewed clays retained under attempt-2 (SHA8bbc7418...).
Author3 explicitly excludes cap faces and their incident vertex ring from cuts and
asserts cap preservation before saving. No guard was relaxed. Final822 roots, both
232-face external caps,7853 shared faces/605 edges, exterior/UV and saved normals PASS.
Minimum areas7.09958e-10/3.64670e-10m2; max source normal error0.070404degree.
Finite intersection screen passes but tests0 nonadjacent candidate pairs and excludes
adjacent/coplanar cases; no global nonintersection claim. Thin triangles need optimization.

Nonmutating FBX conversion PASS. Native coordinates exact;552223 explicit flat faces/
1656669 corners match saved normals, max0.383916degree under unchanged1degree guard.
68 contacts (47distributed+21focused), maxerror0.00170185cm;7routes clear;822 plants/
ground controls, jetty static contacts,529 home actors/1697 home packages PASS. These
are editor checks, not moving jetty, played-arrival or headset-performance evidence.

VISUAL DECISION: KEEP29 AS LOCAL CONSTRUCTION BASE, NOT production-ready cliff art.
15 actual images reviewed: two failed-attempt clays,two final source clays,eight fresh
native views and three separate previous28 views. Fresh native before is canonical
V35/canopy26, not sourceparent28. Focus29 uses a new ledge2 camera; do not pair it with
old focus28. New ledges have cleaner varied planes/ends, but several still form long
dark slots against broad smooth faces. Whole lagoon remains visibly unfinished. Four
outcrops now use the ridge method;15 original fragments remain. No unchanged rollout.

Unsaved native trial restored exactly; six trial packages archived/removed; all2778
original Content packages exact. Blender16040/source15 closed clean from canonical
canopy26. Unreal1096/native8 closed normally; close-client ReadError paired with engine
Exiting and empty final owner/listener inventory. No pending operation or engine owner.
Canonical map/V35/canopy26,seven unrelated edits and both old launch selectors exact.
Bulk source/audit/native content remains onD junctions; C space remains constrained.
Prior strict package PASS stands; foreground startup readiness remains unanswered.
No boot retry, launcher switch or final visual approval. Full NI-AAA ACTIVE.

NEXT: start from29 and build one connected fractured rock group spanning ledge2 and
faces immediately above/below it. Use a few asymmetric intersecting planes and broken
recessed contacts to interrupt broad flat fields and continuous underside shadows.
Retain ridge-aligned topology and explicit cap exclusion. Compare the same focus/detail/
wide Unreal cameras early. Do not simply apply this profile to the other15 fragments,
repeat smoothing-only experiments, or reset to a broad cage redesign. Preserve822 roots,
shared/external closures,UVs,shore and navigation; optimize thin/redundant triangles before
wider rollout. Whole environment coherence,water/shore/jetty finish,motion/performance,
played arrival,current startup and user review remain open.

**Previous checkpoint / AAA-03 ridge-aligned outcrop.**
Previous db2c05c8 is verified PROGRESS. This pass diagnoses shading versus topology,
saves qualified Cage28, and reviews15 actual images: five diagnostic clays, one saved
clay, eight fresh native views and one separate previous26 detail. All822 approved
plants remain exact. Original bulky-tree replacement is COMPLETE; do not restart it.
[Audit, comparisons and failure history](../audits/new-island/2026-09-17-ridge-aligned-outcrop/README.md).

Saved cliff-cage-v028/DriftwoodCove_CliffCage.blend
SHA9c30cf3616ed4c9e400b8947397abdfdd45936e30b5aedba7d8a8971be5512cc.
Immediate parent is exact Cage26, SHA39f9894e0bce9c7092899cc31441bdfa5ed5644b036bcc9af09479b6bb525ce5.
ONE outcrop (ledge3) now uses14 affine profile-ridge cuts and insertion-only bounded
near-corner welding.04 has172230verts/343942tris (+3122/+6244);05 exact26 at312348tris.
All839otherobjects/840poses exact immediate parent;838otherobjects exact canonical.
Original shore/exterior and shared7853capfaces/605edges retained. Root822, join, finite
geometry, exterior/UV and saved flat geometric normals PASS. Minareas1.033397e-9/
3.6466995e-10m2. The intersection screen excludes adjacent/coplanar cases and tested0
nonadjacent candidates: no global nonintersection claim. Initial root-scope failure
caught metadata mixing immediate/canonical baselines; corrected from exact readbacks,
not by modifying source or guards. Actual saved focus clay matches the selected method.

Nonmutating FBX conversion retained. Native coordinates exact;530084flatfaces/
1590252corners match saved normals, max0.383916deg under existing1deg native guard.
Source geometric-normal guard remains0.1deg.54contacts (47distributed+7focused on
front/top/underside) pass, maxerror0.001702cm;7routes clear,822plants/roots,jetty static
contacts and529homeactors/1697homepackages PASS. These are editor checks, not movement
or final performance/played-arrival evidence.

VISUAL DECISION: KEEP28 AS LOCAL AUTHORING FOUNDATION, not production-ready. Actual
Unreal focus/detail show clean selected ledge planes without the earlier sawteeth or
rounded underside. Other18fragments, broad smooth faces, thin etched joints and obvious
trial perimeter remain. Fresh native before is canonical V35/canopy26, not source26;
previous26 native detail is separately labelled. Whole lagoon is still unfinished.

The unsaved cliff-shading-study-v001 isolates the failure: automatic/weighted normals
smooth triangles but leave an oval bulge; angular shape on old triangles makes sawteeth;
topology aligned to ridges removes them. Original27 encoding reproduced0.404995deg
curved/0.676204deg all,37changed sharp flags. Local packed-normal clearing PLUS isolated
fan boundaries reduces max encoding0.038520deg; two factors changed, no single-factor
causal claim. Weighted modifier changes outside normals50.457deg, so not scoped.
Default merge_customdata=True first altered UVs; False preserved them. Initial ridge-cut
zero-area corners resolved by bounded insertion-only welding. All failure files retained.
Historical changed_edge_flags10782 actually counts considered edges; helper now corrected.

Native trial unsaved; exact world restored; all six trial packages archived/removed;
all2778original Content packages exact. Blender9148/source14 closed clean from canonical
canopy-v026. Unreal15592/native7 closed normally; close-client ReadError paired with
engine Exiting and empty final owners/listeners. No pending operation or engine owner.
Canonical map/V35/canopy26,seven unrelated edits and both old launch selectors exact.
C has only about135MB free; keep new bulk source/audits/native trials onD junctions.
Prior strict package PASS stands. Startup readiness unanswered; no blind boot retry.

NEXT: extend the successful28 ridge-aligned method to a small varied group of the
remaining outcrops, then compare actual native focus/detail/wide early. Give ledges
different broken ends and plane directions; reduce broad smooth fields without regular
masonry, continuous rails or another broad cell redesign. Preserve shared closure,
822roots,shore,UVs and routes. Keep existing normal/area guards and targeted contacts
on new planes. Do not repeat shading-only experiments as the next art step. Whole
environment coherence,water/shore/jetty finish,motion/performance,played arrival,current
startup and user review remain open. Full NI-AAA ACTIVE.

**Previous checkpoint / AAA-03 Cage26 shorter outcrops; Cage27 shading failure.**
Previous fe97af69 is verified PROGRESS. Eleven actual images reviewed: two source26
clays, six fresh native views, three previous25 native comparisons. All 822 approved
plants remain exact; replacement of the original bulky trees is COMPLETE. Do not
restart it. [Audit and comparisons](../audits/new-island/2026-09-17-short-outcrops-native/README.md).

Qualified source cliff-cage-v026/DriftwoodCove_CliffCage.blend
SHA39f9894e0bce9c7092899cc31441bdfa5ed5644b036bcc9af09479b6bb525ce5.
Immediate parent is exact Cage24, not stacked25. Nineteen staggered fragments
(16 outcrops,3 recesses), varied widths/dips/ends and quintic asymmetric profiles.
337698/312348 triangles; topology/UV/Y/Z and entire shared cap exact to24; extra
X relief <=0.469819m. Root822/pose840/otherobject838, join7853/605, exterior/UV and
flat geometric normals PASS. Max geometric-normal error0.070404deg.13158 shared
positions exact; no detected proper crossings (finite screen, adjacency/coplanar
containment excluded; not a global theorem). Minimum areas1.13e-9/3.65e-10m2.
Nonmutating FBX conversion retained. Native523840faces/1571520corners match saved
source normals, max0.383916deg.48 contacts maxerror0.001702cm,7 clear routes,
822 plants/roots,jetty and529 homeactors/1697 homepackages PASS.

Actual Unreal26 images reduce25's long dark rails, but triangular outcrop undersides,
broad smooth faces/thin etched joints and obvious study perimeter remain. Visually
REJECT unchanged for production. Fresh before views are canonical V35/canopy26;
previous25 comparisons are separate. Source26 starts24. Do not mislabel baselines.

Cage27 was a fixed-geometry weighted-normal experiment; NO source saved, export,
render or native import. Four failed attempts retained under cliff-cage-v027.
Attempts1/2 reencoded original smooth corners by0.676204deg; attempt3 packed-normal
restoration failed because setter changed sharp flags (its copied treatment JSON is
the earlier report, not a new measurement). Attempt4 explicitly allowed1deg original
smooth drift while preserving0.1deg flat geometry and0.1deg curved requested-normal
guards. It FAILED curved encoding0.40499537deg; flat0.03817264deg. The new contract
change is documented, not an exact untreated-normal pass. Do not relax again to force
a pass or use prepared27 helpers as evidence of a qualified variant.

Trial26 unsaved; exact world restored; all six new native assets archived/removed;
all2778 original Content packages exact. Blender10380/source13 closed clean from
canonical canopy-v026; Unreal7992/native6 closed normally. Close client ReadError
paired with engine Exiting and empty final owners/listeners; no pending operation.
Canonical map/V35/canopy26,seven unrelated edits and both old launch selectors exact.
C: nearly filled during work: seven historical canopy-v001..007 snapshots moved to
known D source storage with verified byte-exact copies and same workspace junction
paths (receipt in raw). No content change. C regained about305MB.
Prior strict package PASS stands; startup readiness unanswered; no blind boot retry.

Historical next action (completed/superseded by Cage28 above): isolate shading visually
on ONE existing Cage26 outcrop before more shape work.
Make an explicitly unsaved flat-versus-crease-preserving automatic-normal diagnostic
render, unchanged geometry and clean rollback; inspect worst custom-encoded corners
to identify fan/encoding cause. This diagnostic is not a qualified saved candidate.
Only author a new saved variant if actual underside appearance improves; preserve
flat geometric guard and independently verify saved/native normal transport. Avoid
another broad cell redesign or repeated ledge-width loop. Whole environment coherence,
moving/performance review, played arrival,current startup and user review remain open.
Full NI-AAA ACTIVE.

**Previous checkpoint / AAA-03 bounded Cage25 ledge pilot.**
Previous426a9277 is verified PROGRESS. This checkpoint saves a checked ledge study and
reviews13 actual images:4 source clays,6 fresh native views and3 previous Cage24 native
comparisons. All822 approved plants remain exact; original bulky-tree replacement is
complete. Do not restart it. [Audit and comparisons](../audits/new-island/2026-09-17-broken-ledge-native/README.md).

Final cliff-cage-v025/DriftwoodCove_CliffCage.blend
SHA367403c9d2b2275f62b3b99d08dd4815bc2630fe3a0ac2871c77395b4b4f4d5c.
Immediate parent is qualified Cage24, not a regenerated control fit. Six X-only ledge
windows and a bounded perimeter return preserve337698/312348triangles, all UV/Y/Z,
original shore, external caps and every approved plant/pose. Max extra relief0.758824m.

Failure history retained: attempt1 harmonic cap changed submerged/shore interior vertices;
attempt2 fixed shoreline constraints but8 root supports shifted because the angular field
included exterior ground; attempt3 restricted the inner-wall domain and passed roots but
found36 wall/cap crossings. Author4 terminates ledges with a2–4m chart-distance fade from
the shared join and preserves the entire Cage24 closure. No vertex-specific repair or
guard relaxation. Failed saved sources live in attempt-2/3; top-level failure JSONs retain
their failing source hashes. Only current manifest and matching reviews qualify author4.

Saved roots(822),poses(840),838otherobjects,7853pairedcapfaces/605edges,exterior/UV and
geometric normals PASS.13158shared positions match, zero detected proper crossings;
finite screen excludes adjacency/coplanar containment and is not a global theorem.
Minimum areas1.10998e-9/3.64670e-10m2; max source geometric-normal error0.045554deg.
Corrected nonmutating FBX conversion retained. Native saved-source normal check matches
523840faces/1571520corners, max0.378524deg.48contacts maxerror0.001189cm,7clear routes,
822plants/roots,jetty,529homeactors/1697homepackages PASS.

Actual Unreal views show stronger depth but long uniform shelves with dark jagged
undersides. Broad smooth slabs/thin etched joints and obvious trial perimeter remain.
VISUALLY REJECT this unchanged for production; no finalAAA approval. Source clays compare
Cage24→25; native before images show canonical V35, with separate parent24 views for
direct comparison. Do not mislabel the baselines.

Trial unsaved, exact world restored, all6new assets archived and removed;2778original
Content packages byte-exact. No retained runtime change or need to rerun the prior strict
package PASS. Blender10740/source12 closed clean from c26; Unreal2572/native5 closed
normally. Initial tool-list connect failed before readiness, then discovery succeeded;
close client ReadError is paired with normal engine Exiting and empty final inventory.
No engine/listener/pending operation remains. Canonicalmap/V35/c26, seven unrelated edits
and both old launch selectors exact. Startup readiness unanswered; no blind boot retry.

NEXT: start a bounded shorter-outcrop pass from qualified Cage24, using Cage25's
inner-wall domain and unchanged shared-cap guard. Replace long shelves with staggered
shorter outcrops, varied thickness/depth/ends and smoother profile transitions to reduce
triangular undersides. Do not stack continuous rails on25. Compare actual native close/
join/wide early; avoid another broad source-only cell redesign. Preserve roots/shore/
routes. Material/weathering follows visible form. Moving/performance, played arrival,
current startup and final user review remain open. Full NI-AAA ACTIVE.

**Previous checkpoint / AAA-03 fitted Cage24 and corrected native normal export.**
Previous e6babe9a is verified PROGRESS. This checkpoint qualifies a fitted source,
corrects the metre-to-centimetre export, and reviews ten actual images (four source
clays, six native limestone views). All822 approved plants remain exact; the original
bulky-tree replacement is complete. Do not restart it.
[Full audit, failures, comparisons and next action](../audits/new-island/2026-09-17-fitted-bedding-native/README.md).

Saved cliff-cage-v024/DriftwoodCove_CliffCage.blend
SHA6b4459ca3cb058f07fe10e1d85d32454469410d985ff9ac2a2d2571bec04d6c5.
Exact Cage23 controls9c581a5a8bcf62230125e2465bda6575c1e2b8a7e8139f5405ac11e416da13b1
fit from canonical c26 using fresh Cage18 refinement/clipping/closure and phased[4,1]
fade. No older control caches or vertex recipes were copied. Author1 exposed three
retained slivers. Author2 canonicalized near-corner intersections at60micrometres in
reference space, keeping the20micrometre render limit. One remaining face required a
fresh position-bound same-parent diagonal flip. Failed attempts/unused plan archived.
Author3 reused only SHA-bound author2 caches. All positions/reference/UV values in the
diagonal repair are exact;200-collapse/1e-10m2/0.1deg guards remain unchanged.

Saved337698/312348triangles are closed, minareas1.13021e-9/3.64670e-10m2, maxcorrected
normal0.04556deg. All822plants/840poses/838otherobjects exact. Join7853oppositecapfaces/
605edges, roots, planes/shading, exterior/UV and finite crossings PASS;13158sharedpositions
match and no detected proper crossings. Finite screen excludes adjacency/coplanar
containment; tiny-face plane-normal outliers remain reported. Not a global theorem.

First native import failed before application: manual100x Blender mesh-data scaling
changed encoded custom normals, including two zero corners at05face276194. Diagnosis
found4415/3629selectedfaces above1degree source/export drift. OldFBXs/exporter archived
under export-v001; six failed native assets archived under failed-native-import.
Do not confuse the old exported-normal expectation with saved-source-normal verification.
Corrected export.py bakes the100x matrix INSIDE FBX without editing Blender mesh data,
asserting every saved source corner normal exact beforehand. Source SHA unchanged.
Native retry verifies all523840selectedfaces/1571520corners; maxdifference0.376806deg.
Keep this corrected exporter for subsequent revisions; do not revert to the Cage18 export.

Native trial CHECK passes48contacts(maxerror0.000581cm),7clear route sweeps,822plant
instances/roots, jetty and529homeactors/1697homepackages. Actual close/join/wide before/
after views show clearer bedding and fewer jagged spikes, BUT broad rock reads too smooth
with thin dark etched-looking joints and a conspicuous trial perimeter. Not finalAAA;
do not promote this unchanged. Trial was unsaved, fully restored and all6trialpackages
archived/removed. All2778originalContentpackages and full observed world restored exact.
Archival retry explicitly validates the known D trial junction; initial path guard failed
before any copy/removal. All failure receipts and helpers are preserved.

Controllers source10(PID19220),native3(18052),source11(15652),native4(1456) all closed.
Both Blender sessions closed clean from canonical c26. Unreal close clients reported
ReadError during shutdown; engine logs confirm normal Exiting and final owner/listener
inventory is empty. No pending MCP, render, unsaved preview or live engine owner.
Canonicalmap/V35/c26, seven unrelated edits and both old launch selectors remain exact.
No retained runtime changes; prior strict package PASS stands without redundant rebuild.
Foreground readiness remains unanswered; no blind startup retry or launcher promotion.

NEXT: use Cage24's qualified fit and corrected export as the foundation for a bounded
ledge/undercut and perimeter art pass. Add selective deeper broken bedding ledges and
irregular outcrops to break broad smooth slabs; integrate the patch edge into surrounding
rock. Review early with matched actual native close/join/wide views and the compact arch
references. Preserve original Z/shore/caps,822plants and measured routes. Rebuild caches
when control geometry changes; do not reuse vertex-specific fixes blindly. Avoid another
long source-only cell redesign loop. Material contrast/weathering follows visible form;
moving/performance, played arrival/current startup and final user visual review remain open.
Full NI-AAA remains ACTIVE. This source/native foundation is progress, not goal completion.

**Previous checkpoint / AAA-03 coherent bedding and corrected macro composition.**
Previous f7fe422e is PROGRESS: Cage19 repaired the six remaining detected crossings,
with 181 scoped paths / 25 LFS paths / 22 objects and eight actual views verified.
This checkpoint saves four control studies and eight new actual close/wide images.
The completed tree replacement and all 822 approved plants remain unchanged.
[Studies, failures and exact evidence](../audits/new-island/2026-09-17-coherent-bedding/README.md).

Cage20 uses coherent formation planes, thinner varied beds and shallow intermittent
joints: 1,087 cells / 57 beds / 65,645 triangles. Both images reduce deep outlines but
still show clean slabs. Cage21 adds a shared continuous stratified erosion field. Four
float32 projected inversions were diagnosed; refinement now protects precision-sensitive
edges globally without moving old vertices or relaxing checks. Saved 973,220 triangles
pass readback, but 1,401 protected long edges mean spacing is not a universal maximum.
Both images add texture without resolving the broad facets. Do not adopt this dense
open control as a runtime mesh on source triangle counts alone.

Cage22 composes common macro depth at each vertex; its two actual views expose diagonal
ridges where unsplit triangles cross macro breakpoints. Geometry readback passes, but
do not fit this visually rejected composition unchanged. Cage23 partitions local and
macro triangles together with canonical feature-identity intersections. Centre-fan
triangulation failed one float32 face; an internal-diagonal retry could not repair it.
Both failures are archived. Boundary-only ears valid in chart AND stored projection
remove the unrepresentable centre point without moving shared boundary vertices.

Latest saved open control: cliff-cage-v023/IrregularBedControl.blend
SHA a064af25dc65ba77ff6ae6e25264d8ba1c71e39c17f50161e897347a59fa0e89.
Control NPZ SHA 9c581a5a8bcf62230125e2465bda6575c1e2b8a7e8139f5405ac11e416da13b1.
49,248 vertices / 97,895 triangles; oriented disk Euler1, no interior holes, no zero or
inverted faces, minimum stored area1.30474e-10m2. Independent readback is exact; maximum
stored triangle-plane residual1.21176e-5m. Cage21/22 have larger reported residuals and
are not exact-plane passes. All four saved control sources independently reload.
Both actual Cage23 views remove the diagonal ridges but retain regular broad macro faces
and some long seams. This is a repaired art foundation, not AAA or native acceptance.
All previews are open rectangles with unfitted shore/top/ends; do not import them as terrain.

Fresh canonical inspection and Cage23 phased-blend coverage pass: 111,553/111,585 finite
samples, zero missing owners, maximum displacement2.22296/3.27634m, shore weights zero.
fit-config.json / fit-evaluator.py / stable-chart.py record the intended [4,1] depth/side
fade, 5m boundary and lower end9m. Coverage is finite and does not qualify fitted topology.

Sole Blender18156/controller gates/mcp/aaa03-cliff-cage-source-9 closed normally from clean
canonical c26. Immediate inventory caught shutdown; owners-final-2 proves no owners or
listeners remain. No pending build/render/MCP, preview or unsaved scene. No Unreal session.
Canonical map, V35/c26, seven unrelated edits and both old selectors remain byte-exact.
Runtime inputs unchanged; prior strict package PASS stands. Foreground readiness remains
unanswered, so no blind boot retry or launcher promotion. Full NI-AAA remains active.

NEXT: fit a fresh source revision from exact canonical c26 using Cage23 controls and the
Cage18/Cage19 refinement, clipping and shared-closure foundation. Supply truthful new
cage-build/fragment-layout provenance; C23 local_parent refers to its preserved local field.
Rebuild caches for the new control hash. Do not blindly copy C18/C19 vertex-specific fixes.
Check original Z/shore/external controls, all822 plants/840 poses, closure, roots, planes,
float32 normals and finite crossings under unchanged 200-collapse/1e-10m2/0.1deg guards.
Review fitted close/wide clays, then a matched serial native limestone-material pilot if
qualified. Evaluate real materials/light before another broad procedural cell redesign.
Use the existing guarded source/native workflow and preserve/restore production unless
comparisons support retention. Resolve visible broad-face regularity, perimeter, material
weathering and cost there; do not mistake the source study or coverage for final quality.
Motion/performance, played arrival/current startup and final user visual review remain open.

**Previous checkpoint / AAA-03 transition crossings repaired in saved Cage19.**
The original bulky-tree replacement is complete:589 remaining originals replaced,
233 improved plants retained. All822plants remain exact. Do not restart tree replacement.
Previous82f39f1d was verified PROGRESS. This checkpoint preserves Cage18+Cage19 and
eight actual matched source images. No Unreal session, export or production rollout.
[Repairs, failures, comparisons and next action](../audits/new-island/2026-09-17-transition-repair/README.md).

Cage18 sourceSHA01619a67a4fa82f6e21e1a3b72ef301bc3c52a81a2a7ee802d96de10417678e6.
Fresh rebuild uses unchanged Cage16 controls,5m boundary fade/lower end9m and independent
X/Y powers[4,1]. Author1 normal failure repaired by a fresh measured same-parent diagonal
flip; author2 saved/reopened. No Cage17 caches/vertex-ID recipe copied. Its700 predecessor
crossings fell to6(04:1,05:5), independently double-confirmed. Source18 is rejected.

Cage19 sourceSHA6e5a2c3b4bf38ad460c537aa4056df3b10ff3c18aa9f73479b45a15bc9f14b33.
Three local fade regions correct253 inserted vertices,max5.92cm; alloriginalvertices/Z/
fullweightcontrols/UVvalues/cappositions remain exact. A coordinate-bound internal cap
diagonal changes onbothsides. Direct double tests include the old intersecting wall with
shared-vertex exclusion disabled. Author1 failed Python tuples vsJSONlists; independent
read-only normalization proves838otherobjects exact. Author19b saves/reopens840objects.
Both failure histories remain preserved; rootauthor-failure.json is historical, notfinal.

SavedCage19 join,822roots,plane/shading,finitegeometry and exterior checks PASS.
267262/256608tris;7766oppositecapfaces/516matchingedges. All822plants/all840poses exact.
Finite propercrossings now0/0; sharedpositions13105 exact. Minarea2.28e-10/3.00e-10m2,
explicitnormalmax0.04041deg. Tinyface/control-normal outliers remain reported; finite
intersection screen excludes coplanar containment/adjacency, not a global theorem.
All eightC18/C19 matched detail/wide before/after clays viewed. Layered cells improve
the jagged canonical surface but still resemble thick stylized slabs and a bounded patch.
The repair is a geometry foundation; noAAA/native/collision/motion/performance acceptance.

SoleBlender10568/controller `gates/mcp/aaa03-cliff-cage-source-8` restoredclean canonicalc26
and closed normally. Fresh owners/listeners empty; no pending author/render/tool orpreview.
Canonicalmap,V35/c26,sevenunrelatedtrackededits andbotholdselectors byte-exact.
Runtimeinputsunchanged; priorstrictcurrent-packagePASS stands without redundant rebuild.
Foregroundreadiness remains unanswered; automaticcontinuation is notreadiness. Bothpublic
launchers remain lagoon-ripples1-1 pending verifiedforegroundboot andactualimage review.

NEXT: retain Cage19 as the repaired source foundation and address visible slab regularity
and rectangular perimeter with a cheap connected control study before another full fit.
Develop less uniform thickness, larger coherent fractured masses and broken, shorter bed
edges; integrate side/lower transitions into the form. Inspect matched close/wide clays,
then full saved source/native lit/plain and motion/cost only for a visible improvement.
Do not repeat unchanged tree replacement, cage clipping, technical import or fade screens.
Coordinate-specific repairs must be rederived if layout/refinement changes. Preserve
originalZ/shore/externalcontrols/822plants/routes,200-collapse/1e-10m2/0.1deg guards.
FullNI-AAA, playedarrival/currentstartup, finalperformance anduservisualreview remain open.

**Previous checkpoint / Cage17 full source saved; transition folds reject native import.**
Previous1710fe76 is PROGRESS:63 scoped paths,17 LFS paths/objects,eight actual source images.
This checkpoint fits byte-exact Cage16 controls to canonical V35/c26. Full saved source:
`artifacts/islands/island_02/cliff-cage-v017/DriftwoodCove_CliffCage.blend`,
SHA992f7b72449731453179fff860a1ed102de4f71b2547f276a7147c4a7e381102.
All822 approved plants,838 untouched object signatures and840 poses are exact. The original
bulky-tree replacement remains complete. No Unreal session, export or production rollout.
[Exact failures, repairs, comparisons and next action](../audits/new-island/2026-09-17-fitted-rock-cells/README.md).

Sole Blender19152/controller`gates/mcp/aaa03-cliff-cage-source-7` passed fresh tools and
inspection. Coverage samples111553/111585 have no missing active owner. Author1..8 failed
guards and are preserved. Repairs: defer fully weighted refinement to exact cage clipping;
retain double reference coordinates; prioritize invalid-area collapses within SAME200 cap;
coherently snap pre-subdivision intersections within10µm reference/20µm evaluated bounds;
use serialized-edge area after independent local-origin BMesh diagnosis; and two guarded
same-parent diagonal flips preserving every vertex/UV value/seam. No acceptance threshold
was loosened. Author6 onward uses SHA-bound author5 precondition caches; these are NOT
valid for changed config/preprocessor inputs. Root author-failure.json is historical8.

Author9 SUCCEEDED and saved/reopened840 objects. Sectors04/05 have318242/306322triangles,
closed positive volumes, min areas2.277735e-10/2.999954e-10m2 and explicit-normal maxima
0.04077/0.04040deg. Saved join7787 matched cap faces/541boundaryedges; external caps,
originalZ/below3m, scope/822roots/840poses, plane/shading and exterior/UV checks pass.
Full finite intersection screen FAILS:04 zero,05 SEVEN HUNDRED crossings. Independent
double ray recheck confirms all700:696surface/surface,4shared-cap. Native export is barred.
Tiny face/control-normal outliers remain reported; no global intersection theorem claimed.

All FOUR matched before/after detail/wide clays were actually viewed; source evidence only.
Layered connected masses replace the old jagged/melted relief, but still read as stylized
slabs with a rectangular patch and abrupt right/bottom edges. Plants hidden only in preview.
Read-only transition screen has byte-exact saved baseline; surface crossings696 at1.3m/7m
fall to39 at8m/9m (boundary width/lower fade end). Every tested option STILL FAILS. It
excludes caps and requires fresh evaluator/refinement/closure; not a qualified source.
First uncalibrated screen had0.44m baseline mismatch and is explicitly rejected/archived.

Blender19152 reopened clean canonicalc26 and closed normally through MCP. Final owners
and ports9876/8000 are empty; NO live job. Seven unrelated tracked edits, canonicalmap,
V35/c26 and both old selectors remain byte-exact. No runtime input changes, so prior strict
current-package PASS stands. Foreground readiness remains unanswered; automatic continuation
is not readiness. Both launchers remain on lagoon-ripples1-1 pending a verified foreground boot.

NEXT: inspect a fresh source revision and repair the transition's displacement derivatives,
including side/lower fades AND shared cap. Do not merely widen a fade, drop crossing faces,
exclude the diagnosed pairs or import this failed trial. Preserve originalZ/lowshore/external
controls/all822plants/840poses and the200-collapse/1e-10m2/0.1deg guards. Rebuild fresh
subdivision when config changes; C17's two explicit sliver recipes are vertex-specific and
must not be copied blindly. Recheck closure, roots, planes, full finite intersections and
four matched clays. Remove rectangular perimeter/slab regularity before matched native
lit/plain evaluation. AAA-03, native/motion/performance, packaged arrival/startup and user
visual review remain open. Active goal is PROGRESS, not complete or blocked.

**Previous source progression / connected rock cells saved.**
Previous77ec3410 is PROGRESS:97scopedpaths/24LFSpaths24objects verified. Its five source
studies/twelve actual views diagnosed endless sheets and isolated pits. This turn changes
the primary layout through Cage13..16 and eight fresh actual matched detail/wide clays.
All822 approved plants and canonical V35/c26/map remain intact. The original bulky-tree
replacement is complete; do not restart it. No new Unreal session or production rollout.
[Current studies, failure, repair and next action](../audits/new-island/2026-09-16-connected-rock-cells/README.md).

Sole Blender16780/controller `gates/mcp/aaa03-cliff-cage-source-6` passed fresh tools,
inspection and exact canonicalc26 open. Compactreference6 and Cage12 detail re-viewed.
Cage13:830 finite staggered cells/48beds/30387tris, planar fronts/shared event boundaries;
both actual views terminate ledges but look like rectangular stacked blocks. Cage14:
anisotropic Voronoi primary cells/correlated bed depth/14556tris; both actual views reduce
bricks but resemble flat tiles. Cage15:shared weathered edge polylines (max0.08994m) plus
two actual intersected front planes per cell/43873tris; both actual views have more broken
edges and relief but remain stylized. Independent reload catches FIVE inverted projected
front triangles. Diagnosis finds identical failures in double/float32: chart-only ears
cross the physical polygon at macro Y-map breakpoints. Failure and all five faces retained.

Cage16 keeps every vertex/chart coordinate and face count; ears must be internal/positive
in BOTH chart and physical projected space. Its43873tris/22149verts form an oriented open
disk with423boundaryedges, nozero or <1e-10m2 faces, minimum savedarea6.19341e-6m2. All
projected faces orient correctly; maximum saved front-plane residual5.63530e-6m. Independent
saved readback exact. Cage13/14 readbacks also pass; Cage15 remains rejected. No face drop,
vertex shift or tolerance weakening was used for the repair. Both fresh Cage16 images
were viewed: finite adjoining masses/broken outlines improve on sheets/bricks, but the
wide view still reads as stylized slab-like rock. This is a control foundation, notAAA.

Latest open object `artifacts/islands/island_02/cliff-cage-v016/IrregularBedControl.blend`
SHA8d93adbf11b01ba00f2025143c2195b63b63421ea00d90afa7ef4d5ae7885bbf;
face-cageSHAe16fa8bd1916e5348e59616ff67a1d7bd3621d4d91df03eae0b2d039ef082782.
All direct previews hide two old sectors and show an UNFITTED OPEN rectangle; they are
not full island solids, fitted shore/top/ends, root/route, native, motion or cost proof.
Do not import the rectangle as a finished cliff. Every preview/readback reopened clean
canonicalc26. Blender16780 closed normally via MCP; immediate inventory saw shutdown in
progress, later `owners-final-2.json` confirms no engines/listeners. No live/pending job.
Seven unrelated tracked edits, canonicalmap/c26 and both selectors remain byte-exact.
Previous strict current-package PASS remains latest; no redundant archive check needed.
Foreground readiness remains unanswered; automatic continuation is not readiness. Both
launchers stay on lagoon-ripples1-1 until the current package has verified foreground boot.

NEXT: create a fresh full-source trial from exact canonicalc26 using Cage16 controls and
Cage7's intersection/conditioning/shared-closure pipeline. Inspect before editing and
bind accurate cage/fragment provenance (old field.py expects cage-build.json and
fragment-layout.json). Verify complete control coverage through blend margins, fit the
shore/top/ends, preserve originalZ/lowshore/external controls/all822plants/840poses, and
check closure/roots/routes plus float32 faces under existing guards. Retain the200-collapse
cap and1e-10m2 minimum; do not loosen them. Inspect full-source close/wide clays before a
matched native lit/plain trial. Preserve/restore production unless actual comparisons
support retention. Remaining stylized slab repetition, material/weathering/perimeter,
motion/performance, played arrival, current startup/promotion and user review remain open.

Earlier Cage8..12 studies and failures remain in the
[bed/fracture audit](../audits/new-island/2026-09-16-bed-fracture-source/README.md).
Cage12 has two serialized zero-area faces; do not use it as a qualified control mesh.

**Previous continuation / AAA-03 connected cage tested; further shape refinement required.**
Cage7 is a preserved geometry/normal foundation, NOT retained production art. Previous
checkpoint9eee00ea prepared its control intersections; this turn completed source authoring,
source checks and nine actual native comparison images. All822 approved plants remain exact;
the original bulky-tree replacement is complete. Do not restart that work.
[Current comparison, repairs and next action](../audits/new-island/2026-09-16-explicit-cage-native/README.md).

Source `artifacts/islands/island_02/cliff-cage-v007/DriftwoodCove_CliffCage.blend` saved/reopened
SHA00100c8e2270803fbc474fac8eba1d20c65766eaa8f504edb5ec985e12926196. Two closed positive
solids/289708triangles;7584opposite shared cap faces/328matched edges. All822plants/840poses,
838otherobjects, external caps, originalZ and below3m exact. Six failed author attempts and
their diagnoses are preserved; attempt7 passes. Exact clipping coordinates retain microscopic
positive intersections; conforming splits close Tjunctions; conditioning retains protected
endpoints and exact seam sets. No tolerance relaxed. ParentUV residual max0.000269403 is not
an exact parent-UV claim.24exteriorfaces below1e-7m2, nonezero. Selected actual shading vs
geometric normals max0.036degrees; finite geometry screen is not a global crossing theorem.
All four actual source clay images were inspected; both FBX and48first-hit rays exported.

Unreal3700/controller `gates/mcp/aaa03-cliff-cage-native-2` passed fresh LIST/DESCRIBE/INSPECT,
IMPORT/APPLY/CHECK, nine captures, exact plain-OFF, RESTORE and ARCHIVE_REMOVE. Both meshes
match source positions exactly; all549549corrected normal corners within0.367992degrees.
All48contacts pass(max0.000614353cm), seven route sweeps clear;822plants, staticjetty,
529homeactors and1697protectedpackages pass. Editorwater_valid=false is not dynamic acceptance.
The actual matched lit/plain detail/lagoon views and litjoin show removed jagged spikes but
large angular/quarry-like panels, long straight beds and unfinished perimeter blends. The
plain engine material is bright and replaces shore masking: its white underwater rectangle
is a diagnostic-material limitation. No gross join hole in the inspected view is not a
global visibility proof. No motion/cost study or final art/gameplay/stereo approval claimed.

Canonical V35/c26 was restored exactly; trial never saved to map. Six owned packages archived
in Cage7/native-packages, checked for external references and removed via serial Unreal MCP.
All2778originalpackages and full observed world remain exact. CanonicalmapSHA
cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1.
Blender17944/sourcecontroller4 and Unreal3700 both closed normally. Native close transport
ReadError is resolved by clean receipt, LogExit and empty fresh owner/listener inventory.
No active owner, pending render/author/MCP operation or unsaved preview remains. No C++/BP
changed. Existing SM5 debug-shader X8000 failure is recorded, not a successful compile.
Strict complete source/cooked/staged/archive review-package check PASS after trial removal;
seven unrelated tracked edits and both launcher selectors remain byte-exact.

Next independent art action: develop a cheap source control-surface prototype from this
connected foundation before another full clipping/native cycle. Break tall broad panels
into adjoining irregular fractured masses, interrupt straight ledge runs with explicit
irregular bed-edge polylines/chipped corners/recessed joints, and design the fixed low/top/
pilot-end blends in that same connected surface. Preserve external controls, roots/routes
and shared closure. Inspect actual detail and lagoon-distance clay views; only a visible
improvement proceeds through the existing full source/native and motion/cost gates.
Do not repeat unchanged blurred/exposure shelf tuning, detached scan strips, independent
vertex noise or triangulation-diagonal patterns. Read current comparison and earlier failures.

New package `new-island-v35-c26-review-1` is current, but foreground-startup readiness remains
unanswered. Reserved startup `new-island-v35-c26-review-2` requires actual readiness;
automatic continuation is not readiness. Both launchers remain on lagoon-ripples1-1. Inspect
the actual startup capture and obtain startup PASS before promotion. FullNI-AAA, played
arrival, motion/performance, user visual review and final delivery remain open.

**Previous continuation / AAA-03 finite ledge trial rejected; V35/c26 canonical.**
Previous goal turn dbe19fe2 is PROGRESS: 107 scoped files / 37 LFS paths / 36 objects verified.
All 822 approved plants / 21 prototypes remain unchanged. Do not restart tree replacement.
Canonical V35/c26 map remains cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1.
V15 keeps the V14 post-composition metric solver, permits exposure to reach zero in
continuous fracture zones, and varies bed-face slopes. The raw field comparison and
final saved cross-section plots were actually viewed. Raw exposure is zero in 35.0%
of samples; strong horizontal run median 4.4 m/max 16.5 m versus V14 45.3/45.3 m.
These are chart diagnostics before blur/fades/composition, not rendered shadow bounds.
Blender9748/controller aaa03-cliff-relief-source-15 saved/reopened source
73116db15add3530715ce6483f298b79cc03d16afce26e86bbebdecc68847c06, then closed cleanly.
Two closed positive-volume solids / 262188 triangles, 283 matching perimeter edges,
8195 opposite-wound identical cap faces; all plants, 840 poses, 838 other objects,
external caps, originalZ and below3m exact. Independent original-vertex depth error
max 0.000006128 m. Finite edge errors 0.041783/0.051369 m are NOT 2cm or global passes.
Join, roots and finite geometry screen pass; no global crossing theorem. Two FBX and
48 first-hit rays exported. No geometry below the fixed shore band changed.
Unreal22496/controller aaa03-cliff-relief-native-15: fresh discovery/INSPECT, import,
apply and check passed. Both native meshes match source positions exactly. All48contacts
pass (max0.001863896cm), seven routes, 822 plants, static jetty, 529homeactors and
1697protected packages pass. Editor water_valid=false is not dynamic-water acceptance.
All eight fresh matched detail/flank/wide/join stills were actually inspected. V15 ends
the long bands but keeps obvious dark shelf stacks on a smooth/melted backdrop. This
remains conspicuous at lagoon distance. No obvious open join in the inspected view;
low wall/external transitions remain unfinished. REJECT_MASKED_SHELF_MODEL; no rollout.
Motion and GPU studies were not run because the four still comparisons reject the shape.
Previous revision motion/timings do not apply. No gameplay/stereo or final art approval.
Read the prior scan studies: 2026-09-14 inner-cliff, 2026-09-10 bedding/cleanup and
2026-09-11 eastern-scan/opposite-cliff. They already cover stretched projections and
attached full scans; do not restart those unchanged methods or alter the home island.
Six saved trial packages were archived outside Content, checked for external references
and removed via Unreal MCP after exact world restoration. All2778 original packages
are byte-exact. Both source/native owners closed normally; fresh owners/listeners empty.
Unreal close transport ReadError resolved by clean receipt and LogExit. Process-only
cache used existing D review-build cache; no global cache/config setting changed.
Existing CustomDepthWorldUnits/FDebugViewModePS SM5 X8000 compile failure appears here
and in V14. It is not a successful compile; no new island material/BP/C++ was changed.
Strict complete source/cooked/staged/archive current package check PASS. Seven unrelated
tracked files and both public launcher selectors remain byte-exact, old lagoon-ripples1-1.
Next independent art step: replace the additive bed-field model with an explicit connected
3D rock-face cage in this same two-section window. Shared control vertices and planar
faces establish several adjoining fractured masses in final island coordinates, rather
than modifying a smooth wall with repeated per-layer profiles. Preserve heights,
external boundaries, shared caps, low shore, all plants and route envelopes. Check actual
saved face planarity and shading normals, then a plain-material source/native comparison
before adding secondary bedding. Do not spend another cycle on exposure/depth tuning.
The source/native and final full AAA gates remain unchanged; this is not an easier goal.
Separate foreground-startup question remains unanswered. Reserved new-island-v35-c26-review-2
requires actual user readiness; automatic continuation is not readiness. Select the new
public package only after startup PASS and actual capture inspection. Art work can continue
independently. Full NI-AAA, played arrival, user visual review and final delivery remain open.
[V15 comparison and next action](../audits/new-island/2026-09-16-finite-ledge-review/README.md).
[V14 metric diagnosis](../audits/new-island/2026-09-16-physical-cliff-review/README.md).

**Previous continuation / AAA-03 matched internal closure; V35/c26 remains canonical.**
Previous turn fe6f94ce is PROGRESS: current review package builds successfully, but its
first owned startup fails the foreground requirement. User readiness is still pending;
do not retry blindly or change Source/Config/Content before the package check finishes.
Independent source-only work remains available. New cliff-closure-v001 diagnoses the
curved shared04/05 cap:234 identical boundary vertices but different old triangulations.
Pure composition projection failed before mutation because existing long perimeter
chords cannot follow the nonlinear warp; the failed attempt and clean c26 readback remain.
Constrained harmonic fill preserves those exact chords and gives both solids the same
8190 cap triangles with opposite winding,3979 interior vertices each. Source saved and
reopened SHA f12e30bfcfef339c7c3a9c215fb97a86467f6538d69d01576d023356269fdda0.
Both solids closed/manifold/positive volume; all old vertices, exterior faces/UV/roles,
822 plants,840 poses and838 other objects exact. BVH screening found zero nonadjacent
candidate overlaps involving the new caps, hence zero narrow-phase crossings tested;
this is not a global intersection proof. The6.647m difference from the unconstrained
warp is explicitly reported, not treated as a curvature-bound pass. This is internal
source preparation only: no exterior deformation, native import or visible art acceptance.
Blender14788/controller aaa03-cliff-closure-source-1 closed normally; fresh owners and
listeners empty. Source README/evidence ZIP preserve the method and failed first attempt.
Next: V11 source joins V10 relief across04/05. Remove only the shared-boundary fade,
split shared perimeter edges identically, exclude cap diagonals from wall refinement,
then rebuild identical constrained caps in the revised stable chart. Verify joints,
winding/UVs, roots/routes/finite crossings and save/reopen/export before native review.
Preserve both external pilot ends and all approved plants. Canonical runtime unchanged.
Native comparison follows the pending package startup so the package remains current.
[Source proof and exact integration queue](../../artifacts/islands/island_02/cliff-closure-v001/README.md).

**Previous continuation / AAA-03 shorter connected bed fronts; V35/c26 remains canonical.**
Previous goal turn ca469354 is PROGRESS: two source/native trials and twelve matched
views remove masonry but establish persistent smooth shelves. All 114 scoped files,
43 LFS paths / 42 objects verified; seven unrelated tracked edits remain untouched.
Fresh owners/listeners empty. Reinspected compact reference6 and original2. New
cliff-relief-v009 replaces global shelf exposure with irregular outcrop faces crossing
several shared beds, each with finite tapered bed exposures and independent face lean.
Neighbouring values join directly; no recessed polygon borders or detached cladding.
Stable chart/refinement and exact plant/cap/Z/shore controls remain. Sole Blender12564,
controller aaa03-cliff-relief-source-8, passed tools/inspection/c26 open/source inspection.
V9 saved/reopened source b4226e079708700d5faa2fcf6688ec9cdaa1b60b71d26af9ad519a979412f5cf.
Two closed solids / 199970 triangles; 32129 added vertices, maximum move 2.32523m.
All 822 plants / 840 poses / 9269 shared controls and cap/Z/low shore exact. Roots,
finite crossings and UV checks pass; two FBXs and 47 contact rays exported. Maximum
final sampled edge error 0.059802m is not a global bound or a 2cm pass. Blender12564
closed normally with a clean source receipt. Fresh owners/listeners empty, then sole
Unreal1676/controller aaa03-cliff-relief-native-9 launched and its loopback listener
was observed before LIST/DESCRIBE. INSPECT passes canonical world/home/822plants.
All six fresh baseline/after images inspected. IMPORT/APPLY/CHECK pass with 47contacts,
7routes,822plants,jetty/home. V9 terminates shelves but makes conspicuous polygon-like
outlines around smooth faces, including at lagoon distance. Reject independent region
offsets; no cost/motion qualification. Complete world/map restored exactly. Unreal1676
closed normally; clean receipt/LogExit and fresh empty owners/listeners verified.
New V10 compares shorter continuous bed fronts against V7 without 2D region boundaries.
Shared bed heights, warp, broad masses and primary amplitude stay fixed; shorter irregular
front support and small bed-correlated erosion change where adjacent fronts cross.
Paired 23-bed/65m field diagnostic reduces longest sampled strong jump run 27.60 to
11.85m, with comparable strong-sample coverage. This precedes fades/composition and is
not rendered coverage or an art pass. Blender17344/controller aaa03-cliff-relief-source-9
saved/reopened V10 source459ed1376ad867bc48c6962f2cc22dd2cb5651e19b5ce7e1590f2f58fa556dc9.
Two closed solids / 212322 triangles,38305 added vertices; maximum move2.29819m and
final sampled edge error0.052698m. All822plants/840poses/9269shared controls/cap/Z/shore
exact. Root/finite crossing/UV checks pass; twoFBXs/47contacts exported. Guarded normal
source closed normally; fresh owners/listeners empty. Unreal14072/controller
aaa03-cliff-relief-native-10 completed discovery/INSPECT/IMPORT/APPLY/CHECK. All six
fresh images inspected: V10 breaks up the long shelves without V9's large polygon
outlines, a useful improvement over V7/V9 and canonical triangular shards. Broad
smooth areas, a pitted/banded read and unchanged perimeter strips remain unfinished;
this is a candidate for qualification, not full AAA acceptance or a saved rollout.
Finite six-stage paired mesh-cost diagnostics PASS at flank and wide views. Added
GPU medians are +0.0871/+0.12745/+0.4309ms flank and +0.1935/+0.1595/+0.15415ms wide.
Only two mesh bindings change; materials/lighting/world stay fixed. Both mesh sets
remain loaded, so unchanged memory counters do not prove zero extra resident memory.
The 26m camera path PASS captures53 sparse native images; frames000/026/052 actually
viewed. Shorter pockets survive perspective changes; broad smooth faces, bands and
boundary fragments still need work. This is mono D3D11 SM5 editor evidence, not stereo,
continuous-motion, played arrival or native90 acceptance. Diagnostics restore camera,
CVars, dirty set, world and all package bytes. RESTORE aaa03-relief10-restore-1 PASS;
Unreal14072 closed normally. Clean receipt/LogExit and empty owners/listeners verified
at2026-09-16T06:14:06Z. Close transport disconnect expected; no retry or active callback.
Decision PRESERVE_V10_QUALIFIED_PILOT_FOR_CONNECTED_WALL_INTEGRATION: useful method,
not a saved partial-map rollout or finished AAA art. Twelve matched stills, selected
motion samples and paired measurements are in the fracture-exposures audit. Production
V35/c26 remains canonical. Checkpoint105a04d1 verified133scopedfiles/46LFSpaths/45objects.
New review package new-island-v35-c26-review-1 BUILD/COOK/STAGE/ARCHIVE PASS, native0,
1187.54s. Build receipt/logs gates/journey-package/build-new-island-v35-c26-review-1;
archive D:/SeaplaneVR-Builds/new-island-v35-c26-review-1/archive/Windows. Strict complete
source/cook/staged/archive correspondence PASS:51files/2810266792bytes/1703packages,
9maps/27inputpackages. Island-specific cooked and IoStore presence PASS for18V35meshes
and all21approved canopy prototypes; prior native count822. Sourcehead105a04d1.
TEMP/TMP/DDC process overrides used D:; existing Binaries/Intermediate/Saved Djunctions.
Reuse that D:cache for later builds where appropriate instead of another cold cache.
Seven unrelated files preserved byte-exact; two cook-generated FileOpenOrder logs archived
then restored from verified backups. Owned build9612 and first boot13012 closed; sessions
57188/43781 terminal. Fresh readback2026-09-16T06:44:51Z has no owners/listeners.
First owned startup boot-new-island-v35-c26-review-1 FAILED its native30s deadline:
1280x720 viewport had focus but foreground=false; native_desktop_prompt and sustained
physics observation false. Map/mode, aircraft, inputs and support/neutral checks pass.
Normal nativeexit0 is not a boot pass; no screenshot was requested. Original failure
retained. Computer-use skill loaded; node_repl @oai/sky initialization failed before
import with 'failed to write kernel assets: The system cannot find the path specified.
(os error3)'; same failure after JS reset. No Windows UI action occurred. Do not substitute
a blind repeated launch or weaken checks. Async user-readiness question pending for
foregrounding one new owned startup run. If ready, use boot ID new-island-v35-c26-review-2
with the existing package receipt, inspect actual screenshot on PASS, then run controller
select-package.ps1 and archive-review.py. They require a successful package-matched boot.
Keep source/config/content unchanged until strict current-package verification finishes.
Both public selectors still choose old lagoon-ripples1-1. Audit:
docs/audits/new-island/2026-09-16-current-review-package/README.md. Build successful;
public delivery/startup/played arrival/headset acceptance remain unclaimed. NI-AAA active.

**Previous continuation / AAA-03 continuous erosion profiles; V35/c26 remains canonical.**
Previous goal turn46446c57 is PROGRESS: conforming refinement removes most sawteeth,
but twelve matched V5/V6 views establish persistent masonry from the rectangular-cell
field.102scoped files/42LFSobjects verified. Fresh owners/listeners empty; seven unrelated
tracked edits preserved. Reinspected compactref6 and V6detail. Newcliff-relief-v007
replaces slab-cell union with continuous radial bed profiles, shared transition surfaces,
broad fracture slopes and sparse finite joints/scars. No perimeter recess around every
fragment. Stablechart/refinement/cap/plants/lowshore controls remain. Sole Blender16768/
aaa03-cliff-relief-source-6 completed discovery/inspection/c26 open and V7author.
Saved/reopened source2a7dd782f95990b2e946f46f4b35a90ed43434855be5452757c0abf0d41f813f.
Added36291vertices/72582triangles;208294total across the two solids. Source/root/finite
crossing checks and twoFBX/48contact exports pass. All822plants/840poses/9269shared
positions and cap/lowshore exact. Blender16768 closed normally. Initial Unreal launch
guard correctly stopped while Blender was exiting; fresh readback confirmed no owners/
listeners and no editor launch, then controller aaa03-cliff-relief-native-7 launched.
Unreal11216/controller aaa03-cliff-relief-native-7 passed INSPECT/IMPORT/APPLY/CHECK,
48contacts/routes/822roots/jetty/home. Six actual matched native views show the masonry
grid removed, but broad faces are too smooth and several long shelf-like ledges remain.
V7 is a connected base study, not a retained final surface. Full world/map restored;
normal close receipt/LogExit and empty owners/listeners verified before source handoff.
Read the existing scan-suitability audit: low scans stretched upright and overlapping
sheets already failed; do not repeat them. New V8 adds finite irregular convex fracture
planes directly into V7's connected strata, breaking ledges across several beds without
detached cladding. Blender18860/controller aaa03-cliff-relief-source-7 saved/reopened
source4ce1ce1cbee449f6f53c195a5484ba429635f752620f18303e6e4d70cd6cc45c.
Added43215vertices/86430triangles;222142total across two closed solids. Source roots/
finite crossings/UV/shared controls pass; twoFBXs/48contacts exported. All822plants/
840poses/capperimeters/lowshore exact.180finite cuts affect23.18%of field samples
over2cm (before source fades/composition, not pixel coverage). Blender closed normally.
Unreal16484/controller aaa03-cliff-relief-native-8 completed discovery/INSPECT/IMPORT/
APPLY/CHECK and six fresh matched views. Exact source/native correspondence,48contacts
(maximum0.000721cm),7routes,822plants/roots,jetty and protected home pass. Actual V8
detail/flank/wide show some shorter angled cuts, but broad smooth faces and long shelf
edges remain dominant. Neither V7 nor V8 is retained: REVISE_CONTINUOUS_BED_EXPOSURE.
Paired field diagnostic samples23bed transitions over65m: longest strong relief-jump
run decreases27.60to17.05m, but66.62%of V7strong transition samples remain unchanged
within2cm. This is pre-composition/fade field evidence, not visible lengths or art
acceptance. Sparse cuts do not change the dominant full-chart bedding exposure model.
Both trials restored the entire canonical world/map exactly; both editors closed
normally with clean receipts/LogExit. Fresh owners/listeners empty. Expected close
transport disconnect independently verified, not retried. No preview/callback/tool
remains. Twelve new saved unbound trial packages; existing package bytes preserved.
All822approved replacement plants remain complete and exact. No new motion/performance/
gameplay/package/user-visual acceptance. Full NI-AAA active.
[Twelve matched views and fracture/exposure diagnosis](../audits/new-island/2026-09-16-continuous-strata/README.md).

**Previous continuation / AAA-03 adaptive edges and weathered beds; V35/c26 remains canonical.**
Previous goal turn2cf14a0b is PROGRESS: V3/V4 native normal comparison and numerical
sampling evidence changed the next action;96scoped files/35LFS objects verified.
Fresh owners/listeners empty; seven unrelated tracked edits preserved. Reinspected
compactref6 and V3 close view. New cliff-relief-v005 keeps V3 depth/42degree creases
and refines only under-resolved inner edges, with conforming triangle splits and
face-local UV interpolation. Original trial vertices and cap perimeters stay fixed.
Blender19660/controller aaa03-cliff-relief-source-4 completed fresh tools/inspection,
canonical c26 open and V5 source author/save/reopen. SHA
e92c0eaf6a6de58299c7cd8a243ca78a6011902a8650989fd9868ac8d7599741. Two solids add61,799
vertices/123,598triangles; every original V3 vertex stays exact. Sampling error maximum
falls0.62841to0.08397m (quarter/mid/three-quarter edge samples, not a global bound).
Original cap perimeters/9269sharedpositions/822plants/840poses/shore exact. Winding,
closed positive-volume solids, UV continuity and finite crossing/root checks pass.
Existing UV seams subdivide into more edges; no new seam locations. TwoFBXs/47contacts
exported. Blender19660 closed normally with fresh empty owners/listeners.
Unreal14840/controller aaa03-cliff-relief-native-5 passed INSPECT/IMPORT/APPLY/CHECK;
47contacts, routes,822roots,jetty and protected home pass. Six actual matched views
show fewer triangular teeth, but long rectangular beds now look like regular masonry.
V5 is a useful refinement method, not an accepted surface. Complete world/map restored;
normal close receipt and LogExit verified; fresh owners/listeners empty before V6.
V6 keeps adaptive refinement but bends bedding at three scales, varies bed thickness
and fragment length, leans/wanders joints and chips edges. Sole Blender15568/controller
aaa03-cliff-relief-source-5 saved/reopened source4053538515e49ac7503ef98246d8c5dc181e8bd7efca7038bc867820edc8b848.
Both solids remain closed; all822plants/840poses/9269sharedpositions/cap perimeters
and low shore exact. Source finite crossing/root checks pass; twoFBXs/47contacts
exported. Added110412vertices/220824triangles (356536total). Final sampled edge error
max0.088946m, not a global bound or2cm pass. Blender15568 cleanly closed normally.
Unreal10420/controller aaa03-cliff-relief-native-6 passed discovery/INSPECT/IMPORT/APPLY/
CHECK. Native/source geometry and roles exact;47contacts(max0.001205cm),7routes,
822roots,jetty,529homeactors/1697protectedpackages pass. Six actual matched native
V6 views show less ruler-straight bedding, but the block grid persists: bent stacked
courses dominate close and wide. V5/V6 both REVISE_RECTANGULAR_CELL_FIELD; do not
promote either or continue a noise/smoothing parameter loop. Conforming refinement
works as a method, but the rectangular-cell field model needs replacing.
V6 preview restored the entire canonical world/map exactly. Unreal10420 closed normally;
clean close receipt/LogExit and empty fresh owners/listeners verified. V5 also restored
and closed normally. Expected HTTP disconnects on close verified, not retried.
No pending tool/callback/preview. Twelve new saved unbound trial packages, all previous
package bytes unchanged. No motion/performance/gameplay/package/user-visual acceptance.
All822approved replacement plants remain exact and complete; fullNI-AAA stays active.
[Twelve matched views and next geological approach](../audits/new-island/2026-09-16-weathered-bedding/README.md).

**Previous continuation / AAA-03 deeper beds and selective creases; V35/c26 remains canonical.**
Previous goal turn7ed42190 is PROGRESS: diagnosed geometric shards, rejected rounded
V2 with matched native evidence, restored all production bytes and committed the study.
Fresh owners/listeners were empty. Reinspected compactref6 and V2 detail. New source
cliff-relief-v003 authored via sole Blender19980, using the stable pre-composition chart,
deeper irregular beds and42degree geometry-derived creases. Complete840-object source
saved/reopened: e4069d292d0e990ae075c8959ff4f6c2cfb302fe3db66249a15efaa3730a2c69.
All822plants/840poses/9269sharedpositions exact; two meshes closed, no detected finite
crossings, maxmove2.53550m; allZ and shoreline below3m exact. Root checks, twoFBX exports
and48sourcecontact rays pass. Blender19980 cleanly closed with empty owners/listeners.
Unreal13064/controller aaa03-cliff-relief-native-3 completed fresh discovery/INSPECT,
IMPORT/APPLY/CHECK and six actual matched views. Source/native geometry,48contacts,
7routes,822roots,jetty and home checks pass; only2mesh references differ. V3 has stronger
bedding than V2 but serrated ledge edges remain. It was restored exactly and the editor
closed normally (clean receipt,LogExit,empty owners/listeners); six trial assets unbound.
For an isolated normal comparison, Blender5860 authored cliff-relief-v004 from the same
canonical parent and identical deformation, clearing revised interior creases only.
Source26ebca7b31309536155bd963114f0f3fb5870c8441528c7f49e7f3528a6e80c2 saved/reopened;
explicit V3 position/topology/role equality, all822plants/840poses, roots and finite
geometry checks pass. TwoFBXs/48contacts exported; Blender closed cleanly. Unreal9760/
aaa03-cliff-relief-native-4 completed fresh discovery/INSPECT,IMPORT/APPLY/CHECK and
COMPARE_NORMALS. Exact native V3/V4 oriented positions/UVs;27,299 changed corner normals
in rock only. Nine actual native stills reviewed across baseline,V3,V4. Smooth V4
reduces hard triangular shading but rounds ledges and retains uneven/scalloped edges.
Neither policy is retained: REVISE_TO_RESOLVE_LEDGE_TESSELLATION. Source sampling
diagnostic reproduces all31,409 changed vertices within7.85micrometres; of93,209 inner
edges,4,569 exceed10cm and488 exceed25cm midpoint error, maximum0.62841m against the
prescribed field. This supports better local tessellation, not another smoothing loop.
It is not a global error bound or proof that geometry explains every visible defect.
Both previews restored the complete canonical world/map exactly; both Unreal owners
closed normally with clean receipts/LogExit and empty fresh owners/listeners. Expected
HTTP disconnects on close were verified, not retried. No pending callback/tool/preview.
Twelve new unbound trial packages; production V35/c26/mapcc4247d... remain unchanged.
No motion/performance/gameplay/package/user-visual/AAA acceptance. ActiveNI-AAA.
[Nine matched views, normal control and sampling evidence](../audits/new-island/2026-09-16-cliff-beds/README.md).

**Previous continuation / AAA-03 cliff relief study; V35/c26 remains canonical.**
Previous goal turn abf8d5bb is PROGRESS: compact shore saved/reopened and all160 committed
files/91 LFS objects verified. This continuation inspected compactref6/original2 and six
fresh lit/neutral Unreal views. The thin shards remain under neutral material, confirming
geometry contributes to the defect. The white diagnostic clips some sunlit detail;
it is not a colour/lighting assessment. Neutral17rockslot preview restored exactly,
Unreal14984 closed normally and all canonical package bytes stayed exact.
Blender23168 inspected the current840-object c26 source. Trial cliff-relief-v001
retains plants/roots but has three finite triangle crossings in sector05; rejected
before export/import. V2 uses the pre-composition angular chart and preserves every
cap perimeter for this two-section pilot. Saved/reopened sourceb8b1276298b34b7f9983d0b8c06995860e21a4875124b7530f910a3a57f17c00;
two closed meshes,31,407 moved vertices,max1.82959m, no detected finite crossings,
all822plants/840poses and9,269 sharedpositions exact. Other16 terrain meshes, arch,
shoreline below3m, Z and roots unchanged. TwoFBXs/48sourcecontactrays exported.
Blender23168 closed normally. Unreal14272/controller aaa03-cliff-relief-native-2 completed
fresh INSPECT, two-mesh IMPORT/APPLY and CHECK: exact source/native geometry,48contacts
(maxerror0.000678cm),7route sweeps,822roots,jetty,529homeactors/1697protectedpackages.
Full observed world differs only by the two mesh references. Six new trial packages.
Ten actual stills reviewed (three lit baseline,three neutral,baseline detail,three V2).
The candidate removes shards but rounds/softens the stone too far; broad planar beds
and overhang shadows are weak. REVISE_NOT_RETAIN_TOO_ROUNDED. Do not promote V2 on
technical passes. Narrow unchanged join bands and transition to other sections also
remain. V1 crossing evidence and both source revisions preserved; no native V1 import.
V2 restored the full canonical world/map exactly. Unreal14272 closed normally; clean
receipt and LogExit verified, fresh owners/listeners empty. No pending preview/callback.
No moving/performance/gameplay/AAA acceptance or new playable package.
[Matched views and diagnosis](../audits/new-island/2026-09-16-cliff-relief/README.md).

**Canonical baseline / compact beach and connected shore saved as V35/c26.**
The qualified shoreline-cove-v001 geometry, matching depth and
ShorelineCoveTransition_V2 are now saved/reopened in the canonical production scene.
Map SHA cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1.
Terrain massing-v035/source7dc7f3866de96e08e4d38410fba739c40ab0351b2010b4fc85f78585b8957d99;
complete canopy-v026/source6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a.
All 822 approved plants/21 prototypes/840 source poses remain exact, with zero moves.
Do not restart the completed bulky-tree replacement or the accepted crown-overlap debate.
V35 retains 18 closed solids/1,981,118 triangles, 9,269 matching shared positions;
15 source passage rays, 9 arch contacts, 19 depths and jetty attachment pass.
16 native changed meshes have bit-exact qualified positions/normals/UV/tangents/handedness;
other 2 are exact V34 exports. All native coordinates/topology match. 22 new canonical
packages imported; private studies and prior source versions remain unchanged.
Matching optical PNG11e2166d.../arraysd1a7a241... carried byte-for-byte from complete
qualified inputs. Shared water uses ShorelineCoveDepth_V1, graphcdbcb316..., unchanged
parameters. Exactly 52 shore roles now bind qualified Transition_V2 (limestone6c5c331d...,
sediment4e14d458...). SurfaceV9 ground coverage is preserved. New recipe scope derives
all52 expected roles from the actual18 native meshes; historic six-role recipes remain supported.
Fresh native CHECK passes geometry/collision, all822 roots/poses, routes, jetty, water,
529home actors/1697protected packages and complete qualified-world equivalence.
shoreline-cove-v002/qualification.json records six paired cost stages per view: close
GPU deltas +0.17655/+0.0347/+0.06955ms; wide +0.2374/+0.3077/+0.3323ms. This local cost
is accepted for the visible correction, not a final VR frame-budget pass. 53 actual mono
frames span26m; samples0/9/18/27/36/45/52 and fresh wide viewed. No conspicuous angular
substrate patch or obvious texture swimming in those samples. Narrow wet-line/reflection
streaks and triangular cliff fragments remain visibly unfinished. Initial unconfined V1
mineral blend stays rejected. No frame-time/headset/full-speed/finalAAA approval claim.
Blender9080 source controller aaa04-cove-retention-source-1 closed normally. Earlier
Unreal5760/controller aaa04-shore-cove-native-2 restored the full baseline and closed.
Unreal7432/controller aaa04-cove-retention-native-1 completed save/reopen and
AUDIT aaa04-cove-retain-audit-1 PASS. Final reopened wide/aerial were visually reviewed;
both preserve the qualified compact shore and all approved vegetation. Unreal7432
closed normally, with its clean receipt and LogExit independently verified. Fresh
closed-readback has no owners or listeners. No preview, callback or tool call remains.
Initial read-only LIST failed before this editor's listener appeared; same live process
was reused after readiness, with fresh LIST/DESCRIBE. Close disconnects were expected
and independently verified. A status filename collision stopped before any MCP call.
Source, saved assets, measured cost, motion samples and reopened comparisons are retained
in the [shoreline audit](../audits/new-island/2026-09-16-shoreline-retained/README.md).
**Next:** finish the prepared review-package startup with a genuinely foreground game
window when user readiness arrives (see current block); source/cook/archive already PASS.
No rebuild or blind retry. Preserve old archive; change public selectors only after
startup passes and its actual image is reviewed. Full AAA remains active.
Continue AAA-03 from the useful V10 connected pilot and its stable chart/refinement;
do not repeat V9 independent region offsets (polygon outlines). Solve curved shared
closures and matched adjacent boundary refinement before removing fades and integrating
the whole wall. Then improve broad faces, fracture hierarchy and material variation.
Keep plants/top/Z/shore/gameplay controls; do not rebuild already accepted vegetation.
Judge actual detail/flank/wide and camera-path views. V10 cost/motion evidence is a
bounded two-sector pilot, not a full-wall, stereo or performance acceptance. Native
section-count checks derive from exported roles; preserve exact correspondence.
Moving/gameplay/package checks remain required for final delivery.
Pale crests, outer-coast streaks, lighting/reflections, jetty/camp detail, broader performance,
public playable delivery and final user review remain open. Public launcher still
lagoon-ripples1-1; new review archive built, foreground startup pending. Seven unrelated
dirty files untouched. Full NI-AAA active.

**Previous continuation / wooded ground retained as SurfaceV9.**
Previous goal turn4215e75 is PROGRESS: canonicalV34/c25/map7dc203c... saved/reopened,
152scoped files/89LFS objects verified. Fresh state confirms seven unrelated dirty files
only and no owners/listeners. Relevant compactrefs4/6 and retained aerial reinspected.
GroundFeather_V2 still derives from older rimV24/groundV25 footprints; connectedV34 XY
deformation has not regenerated that mask. Its existing litter shader also attenuates
soil at normalZ.86..97. Inspect actual current ground footprints and slope capacity first.
Blender16052/controller aaa05-ground-shape-source-1 authored all17current footprints
(96962groundtriangles) into ground-feather-v003 onD. Exact EDT/grid/readback and packed
texture-only source save/reopen pass. Source7e2bf185...,PNG57adbee0...,proof5fec706c...;
65595coveragepixels and179665encodedpixels differ. Estimated soil mask capacity after
the existing slope cutoff grows6847to7244m2; not pixel coverage or final visual approval.
Blender cleanly closed. Sole Unreal15356/controller aaa05-ground-shape-native-1 now
owns editor; fresh tools/describe/INSPECT pass, all17SurfaceV8groundslots and graph
880971b6... confirmed against full canonical retained world. GroundFeatherV3(textureonly)
and GroundCoverageV1(normalZ.62..90;edge.65..3m) compared in seven actual native views.
Coverage improves wooded soil while preserving steep rock. Both CHECKs preserve full
world after material-path normalization,all822plants/home. Preview restored cleanly.
Six-stage cost PASS: pairedGPUdelta+.0032,+.0334,-.06725ms; same2106PS/354VS/13samplers.
52native motion captures/25.38m path;frames0/17/34/51viewed,no conspicuoussoil swim in
these sparse samples. Runtime restored cleanly; not full-speed/VR qualification.
qualification.json retains bounded improvement. SurfaceV9 APPLY pass: twoMIcopies,
only correspondingrock/groundpaths change; exact822plants/terrain/water/jetty/home.
SAVE/reopen/AUDIT PASS; settingsSurfaceV9 now active. MapSHA
44979cc7a4d89646e0f89ff453a65d1c0e23273641f5a79d31f1cadd6477ce50.
All822approvedplants,18terrainmeshes,water/jetty/home exact after material-path
normalization;105contacts/19depths/7routes,jetty,canopy/water,529homeactors and1697home
packages pass. Reopened aerial/close viewed and preserve qualifiedappearance.
Unreal15356 closed normally; authoritative close receipt precedes expected HTTP
disconnect. Fresh owners/listeners empty. No pendingpreview/callback/toolcall.
Blender source unchangedc25; boundaryderivative7e2bf185... retained; GroundCoverageV1
graph6ccec4e8... usesPNG57adbee0.... Sevennewnativepackages only plusmap. No C++/BP edits.
[Nine views,52motionframes and limitedcost](../audits/new-island/2026-09-16-wooded-ground/README.md).
Next prioritize bright near-continuous pale lagoon shoreline band against compactrefs1/6
and original1/3/6: inspect actual role/material/depth at waterline, then make a bounded
reference-led wet stone/beach contact improvement with matched flank/wide views.
Retain SurfaceV9 and all approvedtrees. Existing outer-coast streaks,thin/regularcliff
layers,exposedcrestshapes,lighting/reflections,jetty/camp and delivery remain open.
Publiclauncher still lagoon-ripples1-1; newislandpackage notdelivered. FullAAA staysactive.

**Retained baseline / qualified island shape, fuller canopy and matching depth.**
PROGRESS: previous18384024 qualified the composition; this continuation integrates it
as canonical terrainV34/canopyc25 after ten matching-depth and seven retention views.
Do not restart the already completed bulky-tree replacement. All822approved plant
instances/21prototype meshes/materials retained,703qualifiedpose changes,119exact;
589small-tree crowns widen1.28x/height1.12x. No new tree species/material edits.
Terrain source: massing-v034/DriftwoodCove_Massing.blend SHA
0b9b34374a3cd55b82ebd79cf32c73e2cb50e82177f3f73c2e2db6645972b9ec
Complete840-object source: canopy-v025/DriftwoodCove_Canopy.blend SHA
2c8366d30b597341eb7d6ef7d6122e5f4fdcb655f16ac74ea6387599be1dfbc6
Saved/reopened map SHA7dc203c121e117ada80702ef9053c004df45fc897179c4f4425c7001255e7115.
Canonical selectors now V34/c25; shared water LagoonShapeDepth_V1, matching
PNG86786dc3.../arrays4050fa39..., graph544aceff.... Old V33/c24/map8d20a618... preserved.
Sources saved/reopened exactly:18closed solids/1,981,118triangles,9269sharedpositions,
all822roots,15passagerays,9archcontacts,19depths/shorehinge. Canonical optical18mesh inputs
equal qualifiedV2. Native22newterrain packages saved; all14changed shading fingerprints
bit-exact to qualified meshes. Only18mesh paths/tags,703poses and depth binding change;
normalized whole world equals prior qualified combined preview. CHECK/SAVE/reopen/AUDIT
PASS:822roots/bounds,96contacts,7routes,16jettycontacts,6shorebindings,water chain,
529homeactors/1697homepackages. Full saved world/packages exact; reopened composition preserved.
86crown pairs below old scatter heuristic explicitly documented in c25/DECISIONS.md;
not reported as spacing PASS, original root/prism thresholds unchanged.
Blender11712 then Unreal3916 closed normally. Controllers aaa02-shape-retention-source-1,
aaa02-shape-retention-native-1; depth controller aaa04-shape-depth-native-1. Native close
receipts precede expected HTTP disconnects; fresh owners/listeners empty. No pending
preview/call. No Blueprint/C++ edits. Public launcher stays lagoon-ripples1-1.
[Retained baseline and seven views](../audits/new-island/2026-09-16-lagoon-shape-retained/README.md).
[Ten matching-depth views](../audits/new-island/2026-09-16-lagoon-shape-depth/README.md).
**Next art action:** inspect savedV34/c25 against compactrefs1,4,6 and original4,6,7;
diagnose the dominant pale rim/shore read with actual source material assignments and
prior ground-feather/shore-transition history. Make a bounded regional improvement with
matched aerial/waterline views, preserving all approved trees and clear arch/taxi/jetty.
Pale ground/bright shore band,regular far wall,thin fragments,canopy transitions and
existing vertical outer-coast streaks remain open. Later integrated reflection/lighting,
jetty/camp,moving/performance,current package and user visual review remain. No final
AAA,artifact-free,moving,performance,package or headset claim. Full goal stays active.

**Previous continuation / connected lagoon shape qualified; canonical scene restored.**
PROGRESS: following47038701's large-form diagnosis, source/native comparisons qualify
a narrower asymmetric east coast, stronger inward headland, sheltered west beach pocket
and fuller approved small-tree crowns. Do not restart the rejected relief-only studies.
Complete source lagoon-shape-v002/DriftwoodCove_LagoonShape.blend SHA
971b0f2b849881e7445f0485278fb85164a300ea7d0b2946957dbe460bcdbe7e saved/reopened exactly:
840objects,18terrain meshes,822plants;14terrain meshes and703plant transforms change.
All21approved plant prototypes/materials,119poses,arch and low central taxi/jetty strip
remain exact. Small-tree crowns widen1.28x/height1.12x. All822roots/18closed meshes/
9269shared controls and14changed-mesh finite crossing checks pass. Two mixed-resolution
boundaries aligned; cap normals remain separate from exterior shading.
Failed V1 source3639bf08... and proposals/diagnostics preserved: first field compressed
too far; wrong unchanged-support assumption corrected; four roots need6m search with
unchanged support criteria. V1 cap crossings and13new roof crossings led to constrained
cap triangulation and removal of the northern displacement field inV2. No tolerances relaxed.
Fourteen FBXs and378first-hit contacts exported. Blender12612 closed cleanly before
Unreal17480 opened. Native INSPECT passes. IMPORT1 stopped at an incorrect assumption
that unused source material slots survive import; read-only recovery proves both native
floors have one seabed slot/31488exact triangles and the complete world is unchanged.
IMPORT2 validates/reuses that sole inspected mesh and imports13fresh ones;18private
packages saved. APPLY/CHECK PASS:14mesh substitutions/703declaredposes only,822roots
(max0.00493722cm),378terraincontacts(max0.00165710cm),7routes,16jettycontacts,
529homeactors/1697homepackages. No controls, Blueprint or C++ changes.
Ten actual matched native images reviewed: lit aerial/wide/flank, plain aerial/wide.
**Qualified for matching-depth review and canonical integration, not yet retained.**
The stronger headland, irregular outline and fuller tree crowns improve composition.
Pale ground, broad beach band, regular far wall and repetitive/thin cliff fragments
remain deferred art work. Do not reject this improvement solely because these remain.
Submerged Z exact but XY changes. Complete18mesh/1,981,118triangle optical inputs rebuilt:
PNG86786dc34d18abb57d0562a1c0d13db69dbe620f723263b77e86032316d8a670;
arrays4050fa3931d4887446156c70740af2fea17563668b562e42b5c2eca388507d9f.
No matching native texture bound yet; shape comparisons use baseline ShoreDepth_V1.
Candidate LIT restores exact production materials without map reload; RESTORE proves
the full canonical V33/c24 world/map8d20a618... exact. Final baseline plain review also
restores/reopens cleanly. All822saved bulky-tree replacements remain intact.
Unreal17480 closes normally; native close receipt precedes expectedHTTPReadError.
Fresh owners and8000/9876listeners empty; no pending calls/previews. Canonical selectors
and public lagoon-ripples1-1 package unchanged. No moving/performance/package/headset claim.
[Source failures, repaired candidate and ten comparisons](../audits/new-island/2026-09-16-lagoon-shape/README.md).
Controllers aaa02-shape-source-1 and aaa02-shape-native-1; private runtime meshes
/Game/SeaplaneVR/Islands/Island02/LagoonShape_V2 remain saved unbound. Full AAA stays active.

**Previous continuation / named buttress study reviewed; canonical scene restored.**
PROGRESS: source/native comparison changes the next art action; no new art retained.
lagoon-buttress-v001 source395debb92f43f1b8c37b380c65ee7529aa05f6e3b550918e0b324064427f1a6a
contains six named asymmetric shoulders,three broad recesses and seven ending ledges;
no rectangle fragment grid or closed polygon fractures. Fine strata deliberately deferred.
Blender3912 saved/reopened the complete840-object source. Twelve closed changed meshes,
9269shared positions,finite crossing checks,828otherobjects/840poses and822roots pass.
AllZ and submerged exterior positions/connectivity exact. Twelve FBXs and288contacts
exported; Blender closed normally before fresh Unreal9308 launched. Native INSPECT,
IMPORT/APPLY/CHECK pass: twelve exact mesh substitutions,288contacts(max0.00170280cm),
822roots,7routes,16jettycontacts,529homeactors/1697packages. Sixteen private packages saved.
Eight actual matched images reviewed: production wide/flank/aerial and plain wide.
Named forms reduce repetitive noise, but the ledges read as long projecting lips and
the faces are overly smooth. The aerial bowl, pale rim/beach and canopy composition
remain essentially unchanged. These are large-form defects, not just deferred fine detail.
Do not retain this study or repeat its triangular ledge ridges with smaller amplitudes.
First candidate LIT incorrectly used package dirtiness to distinguish baseline from
geometry preview, and loaded the saved canonical map. Recovery verified the complete
canonical world/packages before clearing only stale helper records. Corrected helper
tracks the owned geometry preview explicitly; fresh APPLY/NEUTRAL/LIT passes without
map reload. Baseline plain restoration also passed. Final RESTORE verifies exact complete
V33/c24 world and map8d20a618... . All822approved replacement plants remain intact.
Unreal9308 closed normally; native close receipt precedes expectedHTTPReadError. Fresh
owners and8000/9876listeners empty; no pending calls/callbacks. No new playable package,
motion/performance or headset claim. [Source, failed helper call and eight comparisons](../audits/new-island/2026-09-16-lagoon-buttresses/README.md).

**Previous continuation / broader lagoon composition rejected; saved island restored.**
Canonical V33/c24 and all822 approved replacement plants remain unchanged. Source study
lagoon-composition-v00134d9231f changes the twelve main inner-wall sectors02..13. First
alignment assertion stopped before mutation; only05/06 and09/10 need coarse/refined edge
alignment, while internal refined joins share detailed positions. V1's four affected
roots156/456/513/565 failed and it was never exported. V2 source2c9a5d14 preserves small
rooted areas. All822roots,12closed meshes,9269shared controls,finite crossing checks,
other828objects and840poses pass; no tolerance relaxed. Both full sources saved/reopened.
Twelve V2 FBXs and288first-hit contacts exported. Blender6044 closed normally.
Unreal21492/controller aaa02-lagoon-composition-native-1 INSPECT/IMPORT/APPLY/CHECK pass:
12exact mesh substitutions,288contacts(max0.00145792cm),822roots,7routes,16jettycontacts,
529homeactors/1697packages. Sixteen private packages saved; all other world values exact.
Eight actual matched close/flank/whole-lagoon/aerial images reviewed. **Reject V2:** dark
slot-like bedding, brick-like central courses and large closed polygon fracture outlines.
The broad method reproduces artificial structure despite physical correctness. Regular
aerial bowl, pale rim/beach and canopy distribution remain unresolved. No water changes.
RESTORE verifies the exact complete V33/c24 world and map8d20a618... . Study packages remain
unbound. Unreal21492 closed normally; native close receipt precedes expectedHTTPReadError.
Fresh owners and8000/9876listeners empty; no pending calls/callbacks. No package/performance/
moving/headset claim. [Source, failed attempts and comparisons](../audits/new-island/2026-09-16-lagoon-composition/README.md).

**Previous continuation / V33/c24 retained. PROGRESS.**
Previous goal turn d0769361 qualified the corrected inner wall and changed the next action
to retention. Blender3776/controller aaa02-inner-retention-source-1 saved/reopened complete
V33 terrain a180d643a1035dace9a59c24f3e4224af1d3c1e3374432fb9662de99d9fcb2c1 and c24 canopy
dabdc1180c4144ec8874b89126b108939223cada7fb3feb1ee9f969f4a8d4a81. All18 closed meshes/
1,981,118triangles,9269shared controls,15passage rays,9arch contacts,19depths and822roots pass.
Exact qualified geometry/shading and all840poses retained; other16 FBXs/arrays V32-exact.
All18 canonical optical coordinates/triangles match regenerated V3 input exactly; qualified
PNG/arrays carried byte-for-byte. Source owner closed normally; no Blender remains.
Unreal15716/controller aaa02-inner-retention-native-1 is sole owner. INSPECT/IMPORT18 pass;
22new native packages saved. APPLY proves modified02/03 oriented positions, normals, UVs,
tangents and handedness bit-exact to V3. Full world matches qualified preview except18
canonical mesh paths/tags and inspected white Color memory address. No material/plant moves.
CHECK PASS:105cliff contacts(max0.0004665cm),19depths,7routes,822roots(max0.0055664cm),16jetty
contacts,6local material bindings,full water chain,529homeactors/1697packages. Three actual
close/flank/aerial views reviewed: qualified appearance retained; first close textures coarse
while later flank resolves. Remaining soft masses/jagged repetition/pale slopes unchanged.
SAVE/reopen PASS, map8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8.
Active selectors V33/c24, existing ShoreDepth_V1 and six ShoreTransition_V1 bindings retained.
AUDIT aaa02-retention-audit-1 PASS35shore/seabed and34cliff/ground bindings plus physical/
water/home checks. Fourth actual image (reopened close) reviewed: details and repaired join
retained. Unreal15716 closed normally; native close receipt precedes expected HTTPReadError.
Fresh inventory has no owners or8000/9876listeners; no pending operation or callback remains.
Evidence: [retained source and images](../audits/new-island/2026-09-16-inner-fragments-retained/README.md).
No new playable package, continuous motion/performance or headset claim.

**Previous continuation / corrected inner cliff fragments qualified. PROGRESS.**
Complete inner-face-v002 source63a3c704 changes sectors02/03 to thinner interrupted
beds, staggered joints and mixed projection/recession; shared232-triangle caps rebuilt.
AllZ, submerged exterior,9269coincident controls,838otherobjects/840poses and822plants
remain exact. Initial lower-fade failure inspected and fixed at3m with unchanged guard.
Native V2 comparison found a thin join:14controls show max122.588149deg normal mismatch
versus original12.548802deg. The cap rebuild had cleared119boundary sharp edges per mesh.
V3 source6c524f73588c8572dd79afec1d132ad53d68c00e5e26cc2273a4d037556a7365 restores exactly
those flags. Geometry/UV/roles/allplants exact toV2; normals unchanged outside711incident
corners per mesh. Saved/reopened source, finite crossing and822root checks pass.
Fresh Unreal10556/controller aaa02-inner-face-native-3 IMPORT/APPLY/CHECK/JOIN pass:
48wall contacts(max0.0008961cm),822roots,7routes,16jetty contacts,529homeactors/1697packages.
The corrected maximum boundary angle is20.400336deg, not zero. All9actual matched images
reviewed: V3 removes the pronounced line and improves interrupted bedding without V1's
raised rectangular badge. Broad soft masses, neighbouring jagged repetition, pale slopes
and regular aerial bowl remain open art defects. This is a qualified LOCAL improvement.
Full18-mesh/1,981,118triangle optical raster regenerated: raw/filtered depth, coverage and
PNG exact to V32/ShoreDepth_V1 (image0b907e3b...). Two optical schema-assumption failures
preserved; explicit source conversion/fingerprint checks pass with unchanged rasterizer.
Both previews restored exact V32/c23 world and map db8db749... . Twelve saved private
InnerFace_V2/V3 packages remain unbound. Blender17684/19236 and Unreal15036/10556 closed
normally; fresh owners/listeners empty, no pending callbacks or editor operations.
Canonical source, active selectors,822 replacement plants and public package unchanged.
Evidence: [comparisons and qualification](../audits/new-island/2026-09-16-inner-fragments-study/README.md).

**Previous continuation / inner cliff study rejected; saved scene restored.**
Blender19004/controller aaa02-inner-face-source-1 created inner-face-v001 from c23.
Complete840-object source5d8a4631 saved/reopened;838objects/all840poses exact.
Changed15552+12126 vertices, max2.9911m. AllZ/UV/roles/connectivity,9269shared controls,
all submerged triangles,822roots and finite crossing checks pass. Initial author call
stopped before mutation at duplicate-column sorting; clean readback preceded scalar-key
fix. Failed source/receipt preserved. Source editor closed normally.
Unreal15200/controller aaa02-inner-face-native-1 imported/saved six private InnerFace_V1
packages and previewed two mesh references. CHECK passes48distributed cliff contacts
(max0.000585cm),822roots,7routes,16jetty contacts and529homeactors/1697homepackages.
Six actual matched flank/close/aerial images reviewed. **Do not retain this geometry:**
regular dark grooves, broad pillow-like columns and a common lower projection produce
an obvious rectangular patch. The physical checks do not make it reference-quality art.
RESTORE PASS: full V32/c23 world and map db8db749... exact; six study packages unbound.
Unreal15200 closed normally; native CLOSE receipt precedes expected HTTPReadError.
Fresh owners/listeners inventory is empty; no editor operation or callback remains.
No water/material graph/plant changes or new package. Baseline captures log an engine
CustomDepthWorldUnits/FDebugViewModePS D3D11 diagnostic shader error; production lit
views complete and raw logs are preserved. No continuous motion/performance/VR claim.
Evidence: [rejected face study](../audits/new-island/2026-09-16-inner-face-study/README.md).

**Previous continuation / qualified shoreline retained as V32/c23. PROGRESS.**
Previous turn c0b32ac8 is PROGRESS: local pale strip resolved in qualified preview.
Blender23240 saved/reopened complete V32 terrain ed77ddc0 and c23 canopy7ba68c31.
All18 closed terrain meshes/1,981,118tri, qualified two repaired sectors, other16 V31-exact;
9269shared controls,15passage rays,9arch contacts,19depths and all822 unchanged plants/roots
pass. Full V32 optical raster regenerated: all arrays and PNG exact to ShoreDepth_V1.
Blender closed cleanly. Controller aaa04-shore-retention-source-1 owns exact receipts.
System C drive recovered from550MB to2.87GB by moving only historical build-cliff-entrance23-1
to D:/SeaplaneVR-Authoring/storage with all58files/SHA verified and original-path junction.
No file discarded. New source/native folders and controller remain onD through junctions.
Fresh Unreal8648/controller aaa04-shore-retention-native-1 now owns integration.
Prepared helpers add strict complete water-chain and six explicit local-material checks.
Fresh assets inspected; all18 V32 native meshes plus4embedded materials imported/saved.
First APPLY stopped before mutation at an added shading guard: sector04 has one packed
tangent-X step (.4015747905 to .3937007785) at eight corners of one underwater vertex.
Read-only inspection proves every position, normal, UV, winding and other tangent exact.
This exact finite delta is pinned, with no global/source normal tolerance change.
APPLY2 PASS: active selectors now V32/c23/ShoreDepth_V1/six ShoreTransition_V1 slots.
Complete observed world matches qualified preview except18canonical paths/tags, and
matches prior map after normalizing only18paths/tags/six material slots/one water slot.
CHECK PASS all18geometry, collision/routes,822roots, jetty, full water chain and home.
Four actual images inspected (flank,beach,aerial,home): qualified appearance retained;
remaining broad panels/repeated beds/pale banks still need art work. SAVE/reopen PASS,
map db8db7491f01c1b7de67e9d9ea932b27ef776a9b0714d76a3cc3053ebfe2ca1a.
All world observations/package hashes exact after reopen; only saved map package changed.
Generic AUDIT aaa04-retention-audit-1 PASS35shore/seabed +34cliff/ground bindings,
105cliff contacts(max0.000467cm),19depths,7routes,822roots(max0.005567cm),16jetty contacts
and full water/home protection. Reopened flank image viewed: transition retained.
Unreal8648 closed normally; native CLOSE receipt precedes expected HTTPReadError.
Fresh inventory: no owners, no8000/9876listeners. Closed disk readback verifies all2549
packages, map/source hashes. No callbacks or pending editor operations remain.
Evidence: [complete retained revision](../audits/new-island/2026-09-16-shore-retained/README.md).
Scoped checkpoint includes complete source/native/recipe/helper/evidence files; its exact
commit verification lives in controller aaa04-shore-retention-native-1/checkpoint-head-verified.json.

**Next concrete art action:** integrate the qualified lagoon-shape-v002 composition
with its matching optical depth. Canonical saved start is still V33/c24; the candidate
source/14private meshes/703plant transforms are already qualified in ten native views.
Reuse the checked SHAPE2 preview after a fresh inventory/discovery; do not rerun IMPORT
against existing assets (its recovery branch was specific to the one interrupted floor).
Inspect the existing ShoreDepth_V1 parent/instance/texture and version a private copy
before SHAPE2_APPLY, so its package snapshot includes the prepared optical assets.
Substitute only the regenerated86786dc3... depth image in that copy. Preserve scalar/vector
parameters, water height/motion and shared home-water behavior. Existing shore-depth-v001
native-pilot-depth-comparison.py provides the exact graph/texture workflow; adapt ownership
and candidate canopy verification to SHAPE2 rather than copying old source assumptions.
Review matching-depth wide/flank/aerial plus home scope, then retain the qualified combined
geometry/canopy/water in new canonical source/runtime revisions with save/reopen verification.
No further broad shape restart merely to address deferred fine detail. Carry forward shared
edges, closed caps/exterior normal separation, supported roots and physical route checks.
After integration, replace thin repeated cliff fragments with short broken ledges and
irregular faces/returns; improve pale ground, wooded masses and the beach relationship.
Do not repeat rectangular fragment grids or closed polygon fracture patterns. Preserve the
completed822 tree replacements. Full AAA still needs close beach/jetty/camp work,
moving/played arrival, measured performance, current package and user visual review.

**Previous continuation / local submerged transition qualified. PROGRESS.**
ShoreTransition_V1 removes the long pale straight-edged strip in the east-flank preview.
Four saved unbound packages add one shared mineral-bed treatment to six sector03/04
material slots. Original dry graph nodes/settings/parameters remain exact. Limestone
uses world normals; sediment retains tangent normals with an explicit conversion for
the added layer. No geometry, source positions, plants, lighting or collision change.
The qualified ShoreCap_V2 meshes and matching ShoreDepth_V1 stay constant in comparisons.

All11 actual images reviewed: matched flank/beach/aerial, hidden-water flank, four sparse
camera frames from3.0..25.3s. The hard underwater join is removed locally, including with
water hidden. Broad smooth faces, repeated beds and uniform banks remain unresolved.
This four-frame traversal is not continuous footage or played/stereo acceptance.
Two six-stage240-frame cost comparisons pass exact restoration: candidate GPU9.665..9.725ms
close and9.805..9.828ms aerial. Paired delta+.084..+.169ms close,-.035..+.065ms aerial.
MonoD3D11SM5 evidence only; both material sets resident, no added-memory/VR claim.

Original inspection caught differing normal spaces. First sediment compile exceeded16
samplers; inspected partial assets then changed only added samples to reuse existing
gravel texture samplers. Both compile clean (11/16samplers). Failed receipts preserved.
First depth replay failed its1024px extent check during initial load; the private helper
now finishes async texture compilation before the unchanged exact check. Saved depth
assets/image/graph are unchanged. Helper SHA4f6a3a3e431de0349ad0ce6d6c097ce3ef3d85219fefc4df09834725c96a08ef.

Native1388/controller aaa04-shore-transition-native-1: full retained inspection,48shore
contacts,822roots,7routes,16jetty contacts and home/package protection pass. Six local
bindings restored, depthOLD restored, then capRESTORE proves exact full world/mapa3c1...
and822roots. NormalQUIT_EDITOR receipt followed by expectedHTTPReadError; lognormalexit
and fresh owners/8000/9876listeners[] confirm closed. No source editor or callback remains.
CanonicalV31/c22 and public package stay unchanged. The combined repaired geometry,
matching depth and new transition are now a qualified candidate for coherent integration.
[Visuals, scope, failures and measured cost](../audits/new-island/2026-09-16-shore-transition-study/README.md).

**Previous continuation / matching depth qualified; submerged transition located. PROGRESS.**
Previous checkpoint d889a3d3. Private shore-depth-v001 comparison completed under Unreal21720,
controller aaa04-shore-depth-native-1. Three saved ShoreDepth_V1 assets replace exactly one
optical texture in the copied WaterV5 graph. Compile clean; graph/settings/parameters exact.
Source/atlas remain shore-cap-v00210c1... /0b907e3b... . Same two terrain mesh substitutions;
48shore contacts,822roots,7routes and16jetty contacts pass. All other world fields/packages
exact.10actual images reviewed: old/new flank,beach,aerial,home; repeat warm home; hidden water.

The pale straight-edged strip persists with corrected depth AND with water hidden. Native
read-only extraction of13084low triangles/material graphs locates207level rock/sand edges
totalling27.98m atZ=-1.65m. Existing limestone already has submerged irradiance/wetting;
sand uses separate absorption/mineral shading. This is a new lowered rock/sand interface,
distinct from the earlier resolved sand/seabed bindings. Do not repeat depth-only tuning.
The first home baseline had unfinished aircraft/branch/foreground texture streaming;
repeat old-home-2 matches resolved new-home assets, with no evident water regression.
Full moving/VR/performance/package/user acceptance is not established by these stills.

Water visibility restored, original WaterV5 binding restored, then full terrain/world/map
RESTORE passed exacta3c1ad55... and822roots. No candidate map saved; ShoreDepth_V1 and
ShoreCap_V2 remain unbound. Unreal21720 closed normally with native receipt before expected
HTTP ReadError; fresh inventory has no owners/8000/9876listeners or pending operations.
[Depth comparison and substrate evidence](../audits/new-island/2026-09-16-shore-depth-study/README.md).

**Previous continuation / cliff join and derived optical source qualified.**
Saved game remains V31/c22; all822 natural plants retained. New shore-cap-v002 complete
source saved/reopened SHA10c1e2a8e480c4591fdd9b5a962789e357fcf440017ee847dde168c425d7760f.
Both213-triangle regions of the sector03/04 internal join now follow the true outline.
All840positions/poses, exterior geometry/UV/materials and822plants exact to shore-rock-v001.
Generated normals corrected in declared659-face incident fans per sector; error0 outside
those fans, original1e-5 guard unchanged. No custom normals. Source crossing review,
9269shared controls and822roots pass. The prior46-face/140-face failures remain preserved.

Unreal12440 serial IMPORT/APPLY/CHECK passed: two exact meshes/connectivity,48shore contacts
max.000535263cm,822roots max.005566361cm,7clear routes,16jetty contacts and529homeactors/
1697packages. Three matched before/after native views actually reviewed. Rock reaches
water more naturally in the trial; a straight-edged pale underwater strip, smooth broad
faces and repeated beds remain. Candidate NOT retained as a standalone shoreline finish.
RESTORE proves exact full world and mapa3c1ad55...; the six fresh ShoreCap_V2 packages remain
unbound. No native water edits. Blender8464 and Unreal12440 closed normally, no owners or
8000/9876listeners. QUIT_EDITOR wrote its receipt before HTTP ReadError; normal exit verified.
Controllers aaa04-shore-cap-source-1 and aaa04-shore-cap-native-1; no pending operations.

Complete18-mesh derived optical study in shore-cap-v002/depth-inputs-v2 and depth-optics:
16verified V31 arrays +2candidate arrays, checked against exact native coordinates and
triangle fingerprints. Existing rasterizer unchanged.1178depth samples differ(max16.459m),
1796filtered samples differ, coverage exact;1273encoded pixels change. New atlas SHA
0b907e3bc8829f411287cdf5f2eb73f21a355db6179616911bcc290fa114132f. Not imported. This proves
the currentV25/V5 atlas is stale for the trial, not that it causes the visible strip.
First read-only preparation hit different NPZ coordinate fields and stopped before
rasterization; corrected exporter-identical conversion passed. Failed script/partial data
preserved. [Qualified join and actual comparisons](../audits/new-island/2026-09-16-shore-cap-study/README.md).

**Previous continuation / connected rock-waterline study: source-only; NOT retained.**
The approved822plant replacement remains complete. V31/c22 is still the saved game.
Source shore-rock-v001 extends the existing rock through waterZ0 on sectors03/04;
9,269shared controls,838unaffected objects,840poses and822roots pass. Its finite-crossing
check fails:199pairs,188inherited and11new. No export, Unreal import or map mutation.
Neutral before/after images reviewed; broad smooth lower faces remain. Exact failing
cap triangles and repair probes are preserved. Blender12164 reopened exact c22 and
closed normally; fresh process/listener inventory confirms no owners. Unreal not launched.
[Study evidence and next repair](../audits/new-island/2026-09-16-shore-rock-study/README.md).

**Current saved checkpoint / AAA-04: V31/canopy-v022/SurfaceV8 + continuous ShoreDetailV1 substrate retained.**
All822 original bulky plants are replaced with the approved natural models. This retained
checkpoint is prior PROGRESS within NI-AAA; final quality/package/played/user review remain open.
The32 local closing-triangle repair removes the thin black lagoon-bank slivers. Complete
18-mesh terrain and840-object canopy sources saved/reopened. All visible vertex positions,
plant models/poses, materials, water and jetty remain exact. Canonical18 mesh paths/tags
replace the qualified preview paths. New22 native packages saved; only the map changed
among pre-existing packages. Source/native triangle connectivity now explicitly checked.
The prior V30 unequal outer shoulders, supported canopy and continuous substrate remain.
Unreal7776 saved/reopened mapa3c1ad55...; final retention/lagoon audits passed and a fresh
retained aerial was reviewed. Blender4792 and Unreal7776 closed normally; fresh process
and8000/9876listener inventory confirms no owners or pending callbacks. Nativecontroller
aaa04-shore-integration-native-1 onD.
[Current integration evidence](../audits/new-island/2026-09-15-shore-integrated/README.md).

**Current pins:** mapa3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e;
terrain269aa6f35621cfac27445d14ff4181bfa9393f853c1afaf20432eb57e6460348;
canopyf6f221bcfd4129b13932e0033562b17cf575c080bfe13351157c3915c3330468.
Sources artifacts/islands/island_02/massing-v031 and canopy-v022. Native Massing_V31;
SurfaceV8/ShoreDetailV1/LagoonV1/WaterV5. Pipeline previousmassing-v030/candidatemassing-v031; canopy
CONFIGc22/authoring-config; lagoon terrainV31. Runtime expectations
ff21cfd04a58c6866399e216d8dbf0069e40502802702c047c8b6487cbe7d7dd; traces
39fd689b97e385f9ef3c10859b2c3fd833afd3aaa8bf6c34fb82219527a541c9.
Dry footprint260.37x258.01m; height79.31m; arch16x8m; actual plane/jetty dimensions retained.
Terrain1981118tris;18closed solids;840source objects822plants/21prototypes. Full1024px
depth/filtereddepth/coverage/PNG exactV31→V25; WaterV5 source provenance staysV25.
Map storage D:/SeaplaneVR-Authoring/new-island/runtime-maps-v28 remains unchanged.
Latest sand rollback mapdfe4a6b702d3f9427a402080290893cb8b2fd3233819c24729cdaf370082de6e
is preserved in art-native/aaa04-shore-save-1/L_IslandJourney_V1-before.umap onD.
Shore source recipe/asset pins: artifacts/islands/island_02/shore-detail-v001/.
Latest map/world/package retention: artifacts/islands/island_02/massing-v031/retention.json,
retained-world.json.gz and retained-packages.json. art-native/aaa04-v31-apply-1 holds
map853fad484... rollback. Keep V30/c21 as the preceding canonical source rollback.
Previous substrate retention: artifacts/islands/island_02/water-boundary-v001/;
its asset verifier still owns the unchanged ShoreDetailV1 material binding.
Lagoon pipeline now applies the same verified shore material to all 35 sand/seabed slots.
Keep previous V29/c20 and mapcf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c rollback.

**Previous V30 qualification:** rim-v025 combines exactV24 geometry/30poses and17GroundFeatherV2bindings.
Two native camera passes54/55PNGs;0/20/40/final frames reviewed. Corrected rock caps and
supported canopy read consistently; broad pale facets, straight ledge outlines, gaps,
regular lower beds and abrupt shore contacts remain. Sparse mono sequence only.
Fresh cost-close-3/aerial-1 six240-frame stages/view PASS and exact restoration. GPU close
medians10.739..10.938ms, delta+.010..+.079ms; aerial9.661..10.373ms, delta-.171..+.283ms.
No VR/current-package or memory acceptance. Earlier cost-close-1/2 failed on redundant
native transform hashes; RECOVERY_RECOVER restored exact scene. Verified-controls recipe
keeps existing1e-6 numeric tolerance and candidate exact world/digest restoration.
Failed recipes/receipts preserved; do not repeat these failures or claim threshold changes.

**Previous V30 integration:** controller aaa03-outcrop-integration-1; sourcecontroller
aaa03-outcrop-integration-source-1; freshcontroller aaa03-outcrop-integration-fresh-1 onD.
822roots,9269shared source controls,15passage/9arch/19depth source checks pass; native
18exact meshes, full terrain/canopy/jetty/water/home checks pass. Canonical world equals
the qualified combined preview except asset paths/tags; baseline differs only by declared
18bindings/tags,30poses and34canonical surface instance bindings. Save/reopen verified.
Scoped checkpoint verification: D:/SeaplaneVR-Authoring/new-island/aaa03-outcrop-checkpoint-1/.

**Next action:** coherently integrate the qualified ShoreCap_V2 + ShoreDepth_V1 +
ShoreTransition_V1 combination as a complete versioned terrain/canopy/water checkpoint.
No editor is live. Read shore-transition-v001/integration-notes.md,prepared.json,
visual-review.json,cost-analysis.json and the linked audit. Fresh replay verifies saved
assets before canonical selector changes; do not BUILD/PREPARE/import existing studies.
Complete840-object source is shore-cap-v002/DriftwoodCove_ShoreCap.blend SHA10c1e2a8...
with18terrain and822approvedplants. Preserve16unaffected meshes and all plant poses/models;
keep exact source/native triangle connectivity and declared659-face normal fans per sector.
Source positions are exact to shore-rock-v001, notV31. Use Blender MCP for complete versioned
source/export and serial Unreal MCP for native integration. Save/reopen, update all canonical
terrain/canopy/water/binding/trace/retention recipes coherently, then inspect the retained view.
Do not merely save the temporary map against staleV31/V5 recipes. Replay order: inspect
cap/depth/transition, capAPPLY/CHECK, depthNEW, transitionAPPLY. Restore transition first,
depthOLD second, capRESTORE last. Do not repeat the now-resolved pale-strip/depth-only studies.

Then replace the uniform0.35-to-2.4m bank with connected natural limestone feet at the
flanks and an intimate, gently graded sandy rear crescent. The low32-triangle closure
repair remains retained; do not repeat its completed integration. Keep the connectivity
guard. Geometry may change for art with actual shared-edge/water/jetty/root checks;
exact positions were a local repair constraint, not a freeze on future art.
[Retained closure repair](../audits/new-island/2026-09-15-shore-contact/README.md).
The completed beach-profile-v001 native
comparison is not retained: it reduces the tall sand collar but leaves the uniform bank,
pale fringe and dark slivers. Do not repeat this role-only trial or integrate its twelve
meshes as a standalone solution. [Study and exact evidence](../audits/new-island/2026-09-15-rocky-shore/README.md).
The angular dark region
near the beach was a substrate material boundary: water-hidden and previous-sand
comparisons isolated it; sharing the retained sand shader across 18 adjoining seabed
slots removes it. Do not repeat water/refraction/shadow tuning for this resolved seam.
Improve the hard physical shore contact using waterZ0 and actual geometry while keeping
the retained fine beach finish and continuous substrate shading.
Remaining geology priorities are inner repeating beds/vertical joins(NI-AAA-INNER01),
blurred arch faces(NI-AAA-ARCH01), uniform cliff feet(NI-AAA-SHORE01) and pale caps/gaps
(NI-AAA-CANOPY01). Coherent whole faces are needed; avoid the rejected smoothing/scan-strip
loops. Preserve all822natural plants and compactarch; then continue jetty/camp and lighting.
Do not rerun completed bulky-tree replacement, V24 atlas correction or unchanged cost loop.
Public launcher still selects D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows;
current package, played arrival and final user visual review remain outstanding.

**Latest continuation / substrate continuity:** PROGRESS. Saved/reopened map853fad484...
differs only by 18 seabed bindings (36 material/override fields); all 822 plants and
18 terrain meshes remain exact. Source/recipes/retention in water-boundary-v001.
Matched close/aerial/overhead pairs were actually reviewed. Thirteen native moving-camera
captures; frames 0/6/12 reviewed, roughly 2.3s between samples, not full-rate motion proof.
Eight 240-frame stages pass: close GPU medians previous11.535/11.571ms,
candidate11.797/11.795ms (delta+.243ms); overhead delta-.055ms. No VR budget acceptance.
LAGOON_AUDIT passes 35 substrates, 34 cliff/ground bindings, 105 cliff contacts, 19 depths,
7 clear routes, 16 jetty contacts and all 822 ground controls(max.005566cm). Exact full
world/packages audit passes. Original water/depth assets and 529 home/1697 packages exact.
Cost1 Windows writer-lock failure and motion1 missing CaptureViewport camera default
both restored exactly; corrected cost2/motion2 passed. QUIT_EDITOR wrote its clean-close
receipt before ending the HTTP session; host absence verified, no forced termination.
Retain the fine beach and continuous substrate; physical bank grading, geology, pale
caps/gaps, jetty/camp, current package and full NI-AAA remain open. No C++/Blueprint edits.

**Latest continuation / rocky flank shore study:** PROGRESS; candidate not retained.
Previous checkpoint HEAD11c8378f. Controllers/gates aaa04-beach-profile-source-1 and
aaa04-rocky-shore-native-1 on D. Reopened exact c21 and measured all 16 beach profiles.
Narrow flank strips rise 2.05m across about .96m (65deg); the rear beach is much wider.
Reference6 concentrates sand in the rear crescent and exposes rock at the flank waterline.
Source beach-profile-v001 saved/reopened SHA90a6604af5bf653ec8070d160589060a38737a701e348e89c8db580a57543133:
3,020 dry steep-bank faces across 12 meshes reassigned sand to existing limestone role.
All 840 geometries/UVs/normals/poses, 822 plants and submerged roles remain exact.
Twelve FBXs and native expectations exported. Native INSPECT/IMPORT/APPLY/CHECK passed:
12 exact meshes plus 4 source materials saved under RockyShore_V1; all section triangle
counts match. Preview changed only 12 mesh references; 822 roots (max .005566cm), 7 routes,
16 jetty contacts (max .0000805cm), 529 home actors and 1697 protected packages passed.
Three matched native before/after pairs actually reviewed. The role change reduces the
sand collar but leaves straight banks, a pale fringe and dark slivers; wide improvement
is small. Preserve the rock/sand direction for geometry work; no standalone integration,
motion/cost run or package/user AAA acceptance. All 16 new packages are now unbound.
RESTORE verified the exact full world and map853fad484.../V30/c21; fresh restored aerial
actually viewed. Blender4640 and Unreal18312 are closed; fresh inventory confirms no
authoring owners. Unreal's clean-close receipt precedes normal LogExit; HTTP ReadError
was the session ending with the editor. No forced termination or ongoing callback.
Blender's first quit operator was explicitly rejected (recommended bpy.app.quit absent).
The public MCP server-stop API returned normally and the background CLI exited; the
first quit receipt was only a request. No sandbox changes. Initial Unreal discovery
preceded readiness; the same owner became ready and LIST/DESCRIBE succeeded before any
mutations. Source, native, visual and closure receipts are in the linked study archive.

**Previous continuation / shore closure integration:** previous turn PROGRESS, HEAD
2d6bc2716cac5d2e8db75687a86bf3f72d7d0d7a. Complete V31 terrain source saved/reopened:
269aa6f35621cfac27445d14ff4181bfa9393f853c1afaf20432eb57e6460348; c22 complete840object
source saved/reopened:f6f221bcfd4129b13932e0033562b17cf575c080bfe13351157c3915c3330468.
Sourcecontroller aaa04-shore-integration-source-1 onD.18closed meshes1981118triangles;
exact qualified closure geometry;10canonical FBXs re-exported,8copied exactV30.
All822 natural plants and poses exact; allroot/spacing/protected-prism checks pass.
9269 shared source controls,15 passage rays,9 arch contacts and19 depths pass.
Full1024px depth/filtereddepth/coverage and encodedPNG are exactV30 (stillV25water).
All18 canonical records now pin actual triangle connectivity; native verify_mesh checks
this optional proof before the coordinate-set fast path, preventing old folded closures
from passing solely because all vertices and triangle counts are unchanged.
Blender4792 stopped normally; fresh absence verified. Unreal7776 inspected/imported all18
meshes with exact coordinates and connectivity;22new packages explicitly saved. The
baseline regression check correctly rejects all10 old folded meshes despite identical
vertex/count data. Its client timed out after5min; native result subsequently completed
PASS in the same live editor, which was not restarted. WCT read-only inspection reported
no cycle; no deadlock claimed. Long concurrent DDC maintenance is logged, not proven as
the cause. Added bounded --read-timeout-seconds to official MCP client (default300s,
this controller900s); help/actual subsequent calls pass. Timeout never means native stop.
APPLY/CHECK normalize only18mesh paths/tags and match the full qualified scene exactly.
Native105cliff contacts(max .000466cm),19depths,7routes,16jetty contacts(max .0000805cm),
822roots(max .005566cm),water/home/1697packages pass. Fresh flank/beach/aerial views
actually reviewed: low black slivers gone, wider composition exact; uniform bank, pale
fringe and upper cliff flaws remain. SAVE updated pipeline/lagoon/canopy selectors,
saved/reopened mapa3c1ad55... and verified exact full world/packages. AUDIT then passed
35substrates/34cliff-ground bindings and all terrain/canopy/jetty/water/home checks.
Fresh retained aerial reviewed; Unreal7776 clean-close receipt, LogExit and fresh
owner/listener absence verified. No forced termination or callbacks. Map853fad484...
and V30/c21 remain rollback; latest retention is under massing-v031. No new motion,
cost, package, played arrival or final user AAA approval claimed for this integration.

**Previous continuation / shore closure geometry:** previous goal turn PROGRESS, HEAD
b2fb5c3988c7b84d28fcae517134c65cdf551421. Source controller/gates
aaa04-shore-contact-source-1 on D. Reopened exact c21. Read-only
shore-contact-v001/join-inspection.json proves all low bank guide joins are exact, but
internal closure triangles protrude past the concave visible outline. At visible joins
02/03 and03/04 the maximum dry-bank intrusion is .2671/.2035m; some higher sections reach
1.2087m. This is distinct from the already fixed beach/seabed shader boundary.
The first inspection assumed every plane cut had a hit and failed read-only; the
corrected report explicitly records missing cuts rather than manufacturing a value.
Full-cap author/author-2 failed the unchanged-face normal guard (sector03 max component
error .38522, then .00004661 with packed custom normals); no candidate was saved. Both
were restored by reopening exact c21. Unchanged-mesh round-trip control was exact, while
forced-direction INT16_2D controls were not; do not broaden the normal tolerance or
adopt that full-cap approach. The original 1e-5 component guard is unchanged.
Intruding-faces.json identifies the precise folded triangle from inner deep closure
vertex to the 2.4m bank, passing across the .35m shore break. Local diagonal-flip author
now saved/reopened source bd6a2e2b42e1a5849470501a2aaa4e271a13130bac4711a7659646d802b77cc3.
Only32 low closing triangles changed across10 meshes (00..04 and11..15). All vertices,
exterior topology/UV/materials,840poses and822plants exact. Upper caps/front entrance
ends untouched. Unchanged face normal max component error .000008927 passes original
1e-5 guard; no custom normals or tolerance change. All affected meshes remain closed.
Candidate inspection passes all30 internal low-bank closure cuts, eliminating the
protrusions at/below2.4m. Higher-cap protrusions remain for later cliff geometry work.
Ten FBXs exported, with a triangle-coordinate connectivity digest that differs from
the original and matches native import exactly. Native INSPECT/IMPORT/APPLY/CHECK passed
in Unreal14152, controller/gates aaa04-shore-contact-native-1 on D:10 exact meshes and4
source materials explicitly saved in ShoreContact_V1. Preview changed only10mesh paths.
All822 roots (max .005566cm),7 clear route sweeps,16 jetty contacts(max .0000805cm),529
home actors and1697 protected packages passed. Actual close flank and beach before/after
pairs show the thin black slivers removed; candidate/restored aerial pair shows no
material wider change. The uniform bank/pale fringe and upper-cliff defects remain.
This local repair is qualified for canonical integration, which has NOT happened yet.
RESTORE verified the exact full retained world and map853fad484...; fresh restored
aerial actually viewed. All14 new packages are saved but unbound. No motion, cost,
package or user AAA approval claimed. Blender1464 stopped normally via public server
API. Unreal14152 clean-close receipt, normal LogExit and fresh process/listener inventory
verify both owners closed. HTTP ReadError was the session ending with the editor; no
forced termination or pending callback. The list-return wrapper on intruding-faces failed after
writing its read-only JSON; data inspected directly and return shape corrected. One
host inline quoting failure issued no MCP call; preserved work unaffected.
Retained map/V30/c21 unchanged; full AAA remains open.

**Previous continuation / NI-AAA-INNER01:** previous turn PROGRESS (HEAD2d7612c091007a72bdfeb4262202322fce979edf);
source/native investigation also PROGRESS but V3 is NOT RETAINED. Canonical
V30/c21/SurfaceV8 remains exact. [Native wall study](../audits/new-island/2026-09-15-inner-wall-native/README.md).
V3 fixes coarse/dense joins05/06 and09/10 by projecting226 inserted samples per dense
edge onto the adjacent coarse outline; closures rebuilt, shared guides/allZ exact.
Geometry source56a8161fc05467412becd2b409a34625165fc71b516d214fe65a5ffed7ab78c5;
supported source6b546edbbc46de03abc556fb2efef3993150ecf0745e9f81fcf31e4f340421a9.
Both saved/reopened. Actual join gaps now.004532/.004982m (V2.149155/.253449m;
retained.007157/.007996m), nine rear joins<.01m;9269shared original positions exact.
840objects, ten changed terrains03..12,830unchanged represented geometries;65plant
translations max4.692422m/maxhorizontal2.561250m, all822full support/spacing/prisms pass.
All models/orientation/scale exact. Closed/area/finite-crossing checks pass;10FBXs and
160contacts exported. Sourcecontroller aaa03-inner-continuity-source-1 onD.
Blender16444 closed; Unreal8456 INSPECT/IMPORT/APPLY/CHECK pass.14newLagoonWall_V3
packages now unbound. Native ten meshes0coordinate error,822roots max.008397cm,
160contacts max.001829cm,7routes,16jettycontacts,529home/1697packages preserved.
Three matched native before/after pairs actually reviewed. V3 reduces some noise, but
repeated bands, vertical shading joins and artificial lower ledges remain prominent;
the visual gain is too small to retain ten meshes/65moves. No motion/cost run for rejectedV3.
RESTORE confirms exact saved mapdfe4a6b... and822retained plants. Unreal8456 clean-closed;
fresh owner/8000/9876absence verified, no callbacks. Nativecontroller aaa03-inner-continuity-native-1.
**Current continuation / NI-AAA-SHORE01:** PROGRESS; cliff-foot-v001 technically checked,
not retained. [Lower-cliff study](../audits/new-island/2026-09-15-cliff-foot-study/README.md).
Blender9128 and Unreal15308 clean-closed; no owners/8000/9876 or callbacks remain.
Controllers aaa03-cliff-foot-source-1 and aaa03-cliff-foot-native-1 onD. Source saved/reopened
8da620865e50ff37c3a4a1a8b1b8c7088c01ebeba873a0a844aaf8b7dac6b54d.
Only0.35..10m rear cliff feet reshaped; entire jetty-facing strip/840poses preserved.
Matched CPU and two matched native foot/inner pairs actually viewed: lower beach slope
and varied outline improve, but smooth collars/rectangular ledges and sharper sunlit facets
remain. Whole-ring radial/height adjustment alone does not fix the defect. All822roots/830unchanged
represented geometries,9269shared controls,18closed solids,area/finitecrossing checks pass.
Nine rear joins measured from0.4m throughwallheight, maximum.008988m. Export PASS:
ten FBXs and160low-wall contacts, source reopened/exact before clean owner close.
Native INSPECT/IMPORT/APPLY/CHECK passed:14CliffFoot_V1packages saved, tenexactmeshes,
822roots max.005567cm,160contacts max.001611cm,7routes/16jettycontacts,529homeactors/
1697protectedpackages preserved. RESTORE exact full world/map/822plants; fresh restored
aerial reviewed. All14newpackages now unbound. No motion/cost run for unretainedstudy.
Next art action: from retained V30/c21 inspect actual lower faces around Sector08/local
X -28..-9m,Z0.35..6m away from jetty attachment. Identify the smooth collar/rectangular
recess faces and reshape a bounded fractured rock-to-beach transition, then compare actual
source/native close views before extending it. Use V1 as a beach-grading reference only.
Preserve actual jetty hinge/contact, underwater/route geometry,822plants and compactarch.
Do not repeat whole-ring height/radius studies, retain/recostwallV3 or repeatV1 smoothing.
Scoped checkpoint aaa03-cliff-foot-checkpoint-1/HEAD01cbb117665c674b9fc1eac671fa01136fe1f176.
New continuation: PROGRESS in diagnosis; cliff-foot-v002/v003 are source-only and NOT
retained. [Bounded study and next method](../audits/new-island/2026-09-15-cliff-local-study/README.md).
Controller aaa03-cliff-local-source-1 onD. Blender9140 saved/reopened and clean-closed;
fresh inventory confirms no owners/8000/9876. No callbacks, export or new native assets.
Actual Sector08 lower patch has202large smoothsand faces and1076mostly smoothrock faces
immediately above. Bounded columns35..140,0.35..7m refined by8839vertices/+17678triangles.
Triangulation-before-deformation and protected outside vertex fans fix initial closure
and normal failures without relaxing any tolerance. Both final sources253034triangles,
closed/positivearea, outside-normalerror0,839otherobjects/840poses exact, saved/reopened.
V00209a63d2f81f358e7f515fe93f015ec3a0fec2bb07f53a86eef3510495bafdd38:
actual close/wide CPUviews show swollen synthetic beds and repeated grooves; rejected.
V00390acc482b703d1333ee82c7834cf6e26ee995cd72ec1e198db48379acc816485:
unique native-scale existingCC0scan crop removes grooves but leaves smooth featureless
swells and abrupt upper transition. Both afterCPUviews actually inspected; rejected.
Final read-only saved-signature check first failed tuple/list metadata comparison;
JSON representation normalization then verifies all840saved signatures exactly.
Independent geometry/root scripts prepared but not run; no native/motion/cost claims.
Next art action: inspect a small intact donor-mesh crop with its actual UV/normal material
at aircraft distance; use finite fractured faces if it visibly improves the reference
match. Do not repeat radial-field smoothing, stretched donor strips or synthetic beds.
Keep development bounded and require an actual source/native gain before extending it.
Preserve jetty hinge, route/depth geometry, compactarch and all822naturalplants.
Retained V30/c21/SurfaceV8/map pins unchanged; actual retained aerial reviewed again.
The user's bulky-tree replacement is complete in the saved Unreal scene. Standalone
launcher still uses lagoon-ripples1-1; package/played arrival/performance/user review and
the full NI-AAA goal remain open. Detailed failures and all raw receipts are in the audit.

Current continuation after checkpoint1aca086: previous turn PROGRESS (bounded studies
reviewed/rejected, retained scene preserved). Controller aaa03-cliff-donor-patch-1 onD.
Blender16008 saved/reopened, final841signatures exact and clean-closed;9876 absent.
OriginalCC0donor bedc41d... and native-scale PBR close view inspected: intact mesh retains
undercuts that the scalar field loses. Finite9.1m crop cliff-patch-v001 authored/saved
404817304e743a231d94f2f06b62f94789605dacd4970575eddd0a55b3be7f28;162146tris,
closed147.45m3. Initial nonplanar hole-fill triangulation failed; explicit buried backing
fans fix topology. All1933capfaces/1935capverts behind retained wall (nearest.5995m).
Separate841object context0eab6f4d1f644efadf069defb5eaf2622f918dd1e6af09cbd1b26acc62f26ec6
preserves all840originalobjects/822plants. Actual matchedlocal and wideclay views show
two attached slabs with different geological character: rejected; noexport/nativeimport.
Do not append more scan strips. Further cliff work needs coherent whole-face geology.
Current independent art action AAA04: Unreal15552 completed; tools listed/described and
actual sand/seabed graph inspected. Controller/gates aaa04-shore-detail-native-1 onD.
ShoreDetail_V1 contains five explicitly saved new assets (three2k-limit textures, parent,
instance). Source damp-beach-sand-source is the public CC0 Poly Haven Damp Beach Sand,
2m tile; original downloads verified against publisher bytes/MD5 and archived SHA256.
Only17existing island sand bindings were changed. Full observed world differs only in
each slot's materials/override_materials
fields (34serialised fields). Initial APPLY counted17fields incorrectly; read-only
inspection plus exact declared-path comparison recovered the preview without further
scene mutations. All geometry/poses/trees/water/seabed bindings exact.
Native matched views reviewed. First colour was too dark/brown; Tune2 uses75%desaturation,
brightness2.8 and pale warm tint. Desaturation's unnamed input was inspected and the
existing two unconnected nodes reused. Strict slope mask produced bright ground strips;
final broad slope transition(.55..85normalZ) is limited to the rear beach around[0,232]m,
ellipse radii75x55m with broad fade. Fine sand improves close appearance; rough banks remain.
Retained configf424c9276f14babed3512afc6764c946311291cc9fc507da2053c5c2907f7dee.
SAVE/reopen PASS: mapdc54c48010805a6311b8033dcec48a897c2da311d9e4a3c4c03a025f3cd7442d.
Exact source/native asset pins and world in shore-detail-v001/retention.json. Updated
new_island_lagoon.json selects this finish; final LAGOON_AUDIT passes35shore/seabed,
34cliff/ground bindings, all822roots,105cliff contacts,19depth samples,7routes and16jetty
contacts plus source meshes/water/canopy. First pipeline check rejected a valid D junction;
checking the configured island_02 relative path fixes this, with failed receipt preserved.
Final cost four240-frame stages PASS/exactrestoration: candidateGPU9.90415/10.11945ms,
previous9.94150/9.85500ms, median delta+.11355ms. GPU p95~13.5ms; no VR acceptance.
Two camera sweeps each captured only4PNGs due screenshot stalls. All4finalframes and
fresh saved aerial reviewed; sparse positions do not establish smooth moving footage.
Five newassets retained; geometry/collision/poses/water/seabed and529home/1697packages exact.
Retained audit: [shore detail](../audits/new-island/2026-09-15-shore-detail/README.md).
Full cliff defects, current package/played arrival/user review and NI-AAA remain open.
Disk recovery: oldpreV28map backup, MCPvenv and oldbuild-cliff-join27-1 moved toD with full
hash checks and original-path junctions. Last move freed~2.3GB; no discarded files.
No C++ or Blueprint changes. Do not redo completed822tree replacements.

**Previous study / 2026-09-15 outer shoulder study (next correction superseded above):** previous retained turn was PROGRESS,
not full NI-AAA completion. Fresh V29 aerial/arch and compact references inspected.
All822 bulky-plant replacements are complete. Next bounded study is adjoining terrain
sectors08/09: fractured ground ledges and unequal outer buttresses below the canopy.
Preserve sector07, shared edges, lower coast/bathymetry and the full arch/taxi envelope.
Temporary source revisionsrim-v021..023; controller
D:/SeaplaneVR-Authoring/new-island/aaa03-outer-shoulder-source-1/. Blender15880 saved/reopened
and closed; fresh owner/port absence confirmed after its short termination interval.
Unreal9124 comparison finished and clean-closed; controller/gates aaa03-outer-shoulder-native-1.
No scene owners, listeners or callbacks remain. Current retained scene is stillV29/canopy20.
Starting from exact clean canopy-v020; source/native retention not yet
changed. V21 continuous scarps and V22 fragmented scarps rejected visually for long smooth
curtain-like faces. V23 uses six unequal inclined outcrops with finite side beds, fractured
ground and varied outer buttresses; matched outer/close source views inspected. Both
changed meshes235356triangles each (+72588combined); closed, outside UV/material/normals
preserved,9269shared positions exact, other16meshes exact, no proper crossings/zero areas.
6901steep interior shoulder triangles assigned the existing rock slot; four slots retained.
V24 source82fe070079750cfea65101dd283d05028263f41db493ac8ed915eb64858d92a7 saved/reopened:
840objects,822supported plants;30declared translations(max2.000092m), spacing/prisms pass.
Independent source/root/geometry readback passes:838unchanged object signatures,16unchanged
terrain meshes,9269shared controls. Two FBXs and142source contact rays exported; actual
saved-pose context viewed. Native import/comparison/contact checks completed below;
cost/motion deliberately deferred because the candidate needs a visible material correction.
All studies remain unretained; V29/canopy20 saved pins above still authoritative.
Unreal9124 INSPECT passes822plants/18terrain/529home/1697protected packages; three native
before views(close/outer/aerial) captured and actually viewed. IMPORT saved6Rim_V24assets,
two meshes exactly235356triangles and0coordinate error with original bounds. APPLY changes
only2mesh references+30plant poses during the now-restored preview. CHECK
aaa03-rim-v24-check-1 PASS:822roots,142contacts(max.00195831cm),7routes,16jettycontacts,
529home/1697packages preserved. All three matched native after views actually inspected.
Visual finding: stronger outer buttresses, but hard brown caps make the new outcrops read
as artificial platforms. V24 NOT retained; defer cost/motion until this cap material
transition is corrected. RESTORE aaa03-rim-v24-restore-1 verifies exact mapcf7b83bf...,
full world and822canopy. aaa03-rim-v24-close-1 confirms clean close and empty8000/9876.
Next: derive a new bounded material-role correction from the saved V24 study. Newly
exposed outcrop tops should read as weathered limestone with restrained natural soil
pockets, avoiding the hard brown polygons seen in native close view. Inspect source
face roles before edits, preserve geometry/822poses, compare corrected native close/outer
views, and only then run motion/cost and consider canonical retention. Do not repeat
V21/V22 continuous-scarp trials or claim this study completes NI-AAA.
[Restored study audit and exact next correction](../audits/new-island/2026-09-15-outer-shoulder-study/README.md)
pins the candidate sources/assets and205-member raw archive. V24 remains unretained;
the actual tree-replacement request is fulfilled in the retained V29/canopy20 scene.

**Retained foundation / previous AAA-04 change:** restore offshore seabed depth mistakenly compressed by V8's global below6.4m
compression(.12). V25 deepens44574vertices only, retaining allXY, allZ>=-6.4m, inner85m
vertices and entireLagoonFloor. Bottom returns from-11.632m to-50m; exact18mesh topology,
1351828triangles,8588shared controls, closed volumes, full16x8m passage and19depths pass.
WaterV5 replaces exactly one existing bathymetry texture with depth-v002 derived from V25.
Actual represented shader graph/settings/connections/code/parameters otherwise exactWaterV4;
original WaterV1..4 chain verified. Compileerrors[],13samplers/2862pixelinstructions;
static statistics, not GPU/performance acceptance. No physical water/renderer edits.

**Visual finding:** matched aerial shows the broad exposed offshore shelf and most of its
bright outline receding below deeper water. Small view-dependent bright lines remain, plus
coarse canopy/shadows and abrupt near-shore transitions. Front/passage reviewed; lagoon
shape/colour retained. Do not claim the entire water seam or AAA quality resolved.
Initial cold home capture had incomplete texture loading; two warmed WaterV5/WaterV4 home
views then reviewed. Temporary WaterV4 binding restoredWaterV5, no dirty packages/errors,
separate EDGE_STATUS inactive. Treat all no-foam/opacity1/MSAA1 trials as diagnostics only.

**Historical saved pins (V29/canopy-v020; superseded above):**
Mapcf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c;
terrain883d7db87e27571f05c0b4b3c22f6af692327e8126b4fdcb89ee0730352b4de6;
canopyf8ca53f8efc190112d9f5c9b7a689b68a0386df8722a36c65834397d09dc4fec.
Runtime artifacts/islands/island_02/massing-v029/runtime-config.json;
pipeline previousmassing-v028/candidatemassing-v029; canopyCONFIG c20/authoring-config.json
through full artifacts relative path; lagoon terrain resolves sameV29. NativeMassing_V29;
SurfaceV7/LagoonV1/WaterV5. Expectationsd600a20c21ea2052373ed2f7a7bcd37efbb8966ef1fcd247dbba8b746c69917e;
traces1af9b0d17820632ab5e8a563cf14f3f8c33db272eacdfb5393e2ff875886111a.
DepthPNG a74a4bfe0c77efdde661b9ebb11a25c03324b998bc8d722220ca45e025a7886f:
full1024px V29 depth/filtereddepth/coverage/PNG exactV28, which was exactV25. Water provenance
staysV25. Logical map path and D:/SeaplaneVR-Authoring/new-island/runtime-maps-v28 storage
unchanged. Keep V28/c19 and .runtime_logs/island02-maps-before-v28 rollback.
EarlierV25/V28 receipts below are historical; current full audit aaa03-v29-fresh-audit-1.

**Verification:** aaa04-coast-v25-import-1 PASS, firstpreview-1 changed native bindings but
stopped at missing compact-audit.json. Added independent source-array revalidation of all9
retained arch contact segments in prepare_new_island_coast_contacts.py; no tolerance changes.
Then check-1/save-1 PASS:18exact native meshes,105contacts max.0004664436cm,19depths,
7route sweeps,16jettycontacts,822roots max.0055663613cm, bounds/spatial queries;529homeactors/
1697protectedpackages and41destinationactors. Source atlas comparison against inheritedV11
changes texels under dry land as well as offshore; central exposed basin core and every
in-atlas route sample exact. Radius85m is NOT an all-texel optical preservation claim.
One changed coverage pixel and old/new numerical differences recorded in comparison.json.
No C++/Blueprint changes; existing engine warnings/performance gaps remain.

**Fresh readback/motion:** Unreal24236 fresh-audit-1 failed while the inherited, now
unassigned V2 depth texture was still compiling. Verification now finishes texture loading
before unchanged dimension/settings/package checks. Fresh-audit-2 PASS and fresh-aerial-1
pixels match the retained deeper offshore coast. All geometry/material/home checks above
pass after reopen. Motion-1 PASS:60nativePNGs,41.3661855s,2653camera samples;000/029/059
reviewed offshore, lagoon and jetty. Restore_errors/dirty_after empty; STATUS/CANCEL inactive.
Sparse mono camera footage, not played aircraft, smooth video, stereo or performance proof.

**Current AAA-05 retained pilot: bough colour balance V6 saved and reopened.**
All owned scene processes closed. Unreal15904 fresh audit/capture/clean-close PASS;
Unreal23996 saved mapfdf8a39... then closed clean; exit/listener absence verified.
Unreal20820 closed clean, Blender25116 source saved/reopened/clean then closed; ports verified.
Blender23932/3568 and Unreal6624/24408 closed, ports verified absent before each handoff.
Fresh aaa05-bough2-inspect-2 PASS. COST_CLOSE-1 six balanced240-frame stages passed bounds/
restoration/reload, all822visible and17targets. Paired GPU deltas +.25750/-.08565/+.52785ms;
basepass +.094.. .098ms, shadows +.200.. .212ms,9drawcalls. First memory delta is transient
allocation, not a stable per-tree estimate. Limited desktop sample, not all-canopy/VR approval.
Motion-1 captured64nativeframes with60degree angular travel at35..65m and raised24..25m.
Reload verified map062284... unchanged,2174packages exact and no dirty packages. Frames
000/016/032/048/057/060/062/063 reviewed: finer silhouettes, but apparent darkening at the
last distance transition requires diagnosis. Do not mark motion qualified yet.
Runtime helper now supports bounded forced-LOD diagnostic views with exact CVar restoration;
aaa05-bough2-lod-diagnostic-1 completed five candidate images; restored/reloaded clean.
Darkening is visible from geometricLOD0 to cardLOD1. Native BoughCrown_V3 tests only a
TwoSidedSign normal correction (native/runtime-v4 recipes), five assets saved/host verified,
three matched views: NOT a fix; remains unassigned. V2 shadow-diagnostic-1 and unlit-diagnostic-1
each two fixedLOD0/1 views restored/reloaded clean. Darkening persists with no target shadows
and with ShowFlag.Lighting0: colour/atlas path, not primarily self-shadowing or normals.
Both global diagnostic CVars and target cast-shadow flags restore exactly. Investigate RGB
bleed/mipmap handling: atlas has black transparent margins and dark partial-alpha pixels.
Blender3568 authored bough-atlas-v002, source593fffa3bb430ff940fa8850f130b4ac1f8decad1269b91cab47d153dc244aba.
Per-tile16px RGB padding changed3,895,069transparent PNG pixels; alpha and every nonzero-alpha
RGB pixel exact, normalPNG exact. Source save/reopen and allfour geometry/UV/normal signatures
match original bough-crown-v001. Initial inspection response failed only at class-level Image.save
documentation access; source opened clean, then instance documentation/readback succeeded.
BoughCrown_V4/native5 INSPECT/IMPORT/host proof passed; four unlit/litLOD0/1 views show
padding alone is NOT the fix. Restored/reloaded clean. Fresh colour-inspect-1 confirms
identity brightness/saturation/curve settings; original16bitPNG and baked8bitPNG differ.
COLOUR HYPOTHESIS (not a complete root-cause proof): Engine/Source/Runtime/ImageCore/Public/ImageCore.h95 states16/32bit formats
are always linear, regardless GammaSpace. Original RGBA16 PNG lacks gamma metadata;
the atlas is RGBA8 with sRGB/gamma. Blender sampled original as sRGB. This prompted a
linear-input rebake, but that overshoots native near colour; do not claim gamma alone resolved it.
Blender23932 rebuilt atlas colour from actual16bit source interpreted linear (Non-Color),
emission bake to sRGB8; preserved original alpha and normal map exactly,16px transparent
padding. bough-atlas-v003 source96452e02894aaf2fb5bc0b30f12a1c69df84f911c63d7e86fd7752f4c7f1315d;
atlas source7a0cc55220177b6b773a984a7ca19a37feed7a2c17e2b0cac7fabdcaa1ee1f8c;
albedo9db1298fbcfb7d8bdaef3332810da77a9d824ab15b33fcf00112b55ef2f66dfc.
Allfour source geometry/UV/normal signatures exact original; saved/reopened/clean proof.
native6 INSPECT/IMPORT BoughCrown_V5 and host fourLOD proof PASS; four unlit/litLOD0/1
frames reviewed. Dark transition becomes a conspicuous bright/yellow transition: NOT qualified.
Exact memory/saved-map reload PASS, dirty[]. Native7/BoughCrown_V6 now tests an explicit
artist LOD colour balance using cluster tint[.15,.1632,.1925,1], near tint[.30,.34,.25,1].
Derived from two matched unlit crown ROIs; empirical appearance compensation, not an
encoding theorem. Corrected/padded V5 atlas reused, no geometry/alpha/normal/pose changes.
aaa05-bough6-inspect-1/import-1 and host fourLOD proof PASS. Four matched unlit/litLOD0/1
views reviewed: closer palette, small residual shading/coverage differences. Motion-1
66nativeframes,000/022/044/060/065 reviewed: no repeated abrupt dark transition; finite
mono review only. Both exact memory/saved-map RELOAD PASS, dirty[]. COST_CLOSE-1 balanced
6x240frames, all822visible, bounds/102face probes per stage and reload PASS. GPU deltas
+.15305/+.50475/+.04200ms; basepass+.096.. .099ms, shadow+.215ms, prepass+.051.. .055ms,
9drawcalls. Candidate7.98105/8.10275/8.1557ms. Limited desktop pilot, not whole-canopy/VR.
qualification.json in raw aaa05-bough-qualification-1 now BOUGH_PILOT_QUALIFIED for17only.
Blender25116 retained17A01 meshes in full canopy-v014 source, SHA
ec522c4ccf35e3ce43c0669a0526f85452c45e852faa7be0e869bd53b43f1f36; save/reopen/clean PASS.
822poses/805otherplants/18terrainobjects unchanged; old12natural crowns preserved.
author_new_island_bough_canopy.py/new_island_bough_retention_v1.json executed. Draft native
new_island_bough_retention_native.py INSPECT/APPLY PASS in23996; exact17target poses,
whole represented world outside that component unchanged. Canonical canopy switchedv14.
Separate aaa05-bough-retain-check-1 and save-1 PASS:105contacts/19depths/7sweeps/16jettycontacts,
822roots/bounds/poses;529homeactors/1697protectedpackages/41destinationactors intact.
Saved mapfdf8a39...;12previousnatural+17bough=29natural crowns,793coarseplants remain.
aaa05-bough-retain-aerial-1 reviewed: compact enclosed lagoon retained; broad coarse crowns,
hard shadows, cliff/shore transitions and bright edge artifacts still visible. No AAA claim.
Fresh ART_CANOPY_AUDIT aaa05-bough-retain-fresh-audit-1 PASS in15904, same map/source pins;
fresh entrance_taxi image reviewed: real navigable roofed arch remains, water and coarse
surrounding foliage still need work. Finalclose aaa05-bough-final-close-1 clean and owner/
8000/9876 absence verified. No callbacks or scenes remain active.

**Retained continuation / AAA-05 bough family:** all owned scene processes closed.
Blender25860 and25256 saved/reopened/clean and closed; Unreal24200 restored/reloaded/closed.
Unreal26092 retained/saved then closed; fresh Unreal14216 audited/captured/closed clean.
final-ownership.json verifies all scene owners/ports8000/9876 absent. Original donor
bough-atlas-v003 inspected clean with fourLODs. New new_island_bough_family_v1.json fits
four A02..A05 variants into their original envelopes,50coarse trees; all29 retained natural
crowns and all822poses stay unchanged. New bough-family-v001 and native BoughFamily_V1
directories are verified new D-drive junctions. Generic author_new_island_crown_family.py
now accepts an explicit recipe/variant count and preview tints. First build completed
16geometry/normal/UV/bounds checks but failed before save at a D/C texture relpath.
Source output remained empty, immutable original hash verified and own temporary16objects
reloaded from original. repo_texture_roots now maps known texture files back to project
aliases before relative paths. Second build PASS, source SHA
3299758703b908d25a7c4b4a4c9fa79ee76e108352a0d5ca011069399783405b,16LODs saved/reopened.
XYscale.7392/1.0011/.9003/.9486; above-root Zscale.7684/.8392/.8486/.8395. Full evaluated
topology/UV/material-role preservation, transformed normals and original-envelope tests PASS.
Exporter16LODs and host FBX/source proof PASS. All10 image paths resolve within project
aliases after reopen. Raw export-result.json and clean-result.json own receipts.
Native aaa05-bough-family-inspect-1/import-1 PASS:8saved native assets (4meshes/4materials),
16LODs258676/10122/8347/8347 each. All16 host source/native correspondence PASS.
aaa05-bough-family-views-1 completed six baseline/candidate whole-island/inner-wall/distance
views with all822plants visible:50 finer branched crowns improve changed rim areas;
coarse neighbours, ground joins and cliff/water defects remain. Separate RELOAD PASS.
motion-1 completed68nativePNGs,35..65m/60degree angular travel;000/023/046/067 reviewed.
No conspicuous distant darkening recurrence in those frames; neighbour occlusion remains.
Finite sparse mono evidence, not smooth/stereo acceptance. Restore and separate RELOAD PASS.
cost-aerial-1 six balanced240frame stages/all822visible PASS,50bounds/300face-box queries
per stage and exact reload. Paired GPU deltas-.17390/+.12490/+.11625ms; candidate medians
7.89725/8.11005/8.14120ms, basepass+.0635.. .0696ms, prepass+.038.. .0399ms,
shadows-.2222..-.16735ms and23..24drawcalls. Limited aerial editor cost, not VR/all822rollout.
qualification.json qualifies ONLY these50, in addition to29 retained natural crowns.
Blender25256 authored canopy-v015 complete840object source:50data bindings replaced,
all822poses and other772plants/18terrain unchanged, saved/reopened/clean proof PASS.
Source SHA6aa9f977a0c02eb369f58fbe4d79cc0a480e9f4b80120f2ee76d17404311fbf3.
aaa05-bough-family-retain-inspect-1/apply-1 PASS in26092: exact four HISM groups/50trees;
poses roundtrip max1.78e-15, every represented actor/component outside those4 unchanged.
CanopyCONFIG switchedv15 only after apply. Separate check-1/save-1 PASS105contacts,
19depths/7sweeps/16jettycontacts/822roots+bounds+poses. Map2109acfbb8d58fecde429f2bef058028c8d3aadf219c512902a192c9f7ed1836.
Fresh14216 retain-fresh-audit-1 PASS with same map/source pins,529homeactors/1697packages/
41destinationactors. Saved aerial and fresh arch images reviewed: compact enclosure and
real rock roof retained;743coarse plants, overly regular bowl/cliff detail, ground joins,
water-edge artifacts and lighting still need work. No AAA completion or package claim.
Native/runtime new_island_bough_family_*_v1 recipes target50trees, reuse exact V6 material
graphs and V5 atlas textures. Those trial recipes pin ORIGINAL coarse baseline/mapfdf8a39...;
they are historical after retention and must not be replayed blindly against map2109acf....
Raw: D:/SeaplaneVR-Authoring/new-island/aaa05-bough-family-source-1.

**Retained broad-family continuation:** Blender556 built/exported24LODs, saved/reopened/clean
and closed. Unreal9988 imported/reviewed/restored/reloaded/closed; Blender6688 authored
V2, exported/saved/reopened/clean and closed. Unreal23656 imported/reviewed/restored and
closed via aaa05-bough-broad-source-close-1. Initial startup inspection for both earlier owners was too early (transport
unavailable); live process/listener revalidation and same-owner retry succeeded, no restart.
New bough-broad-v001 sourceSHAa219dee240a3093a0fbede2ebd2d248c69de86e1c00b6d152a4b4b50c959b720.
Six B00..05 upper-branch spread/twist/lean shapes use the same smooth deformation across
allLODs; original root/below-ground coordinates preserved before original-envelope fitting.
Analytic Jacobians finite-difference errors<8.1e-11, determinant>=1; source displacements
.992..1.433m before fitting.24 topology/UV/material-role/normal/bounds checks PASS;
24FBX/source correspondence PASS. All image paths resolve after source reopen.
new_island_crown_shape.py and optional author_new_island_crown_family shape path implement
the shape family; native/runtime new_island_bough_broad_*_v1 target91 original coarse B
trees, current map2109acf.../canopyv15. New BoughBroad_V1 destination is a D junction.
Source/raw receipts D:/SeaplaneVR-Authoring/new-island/aaa05-bough-broad-source-1.
V1 INSPECT/IMPORT and all24 host source/native correspondence PASS; six native VIEWS
reviewed. Finer silhouette, but visibly thinner aerial canopy/exposed ground: NOT retained.
Runtime restore and exact RELOAD PASS; no V1 motion/cost/qualification, since its appearance
needs revision first. BoughBroad_V1 remains unassigned. Map2109acf... unchanged.
new_island_crown_fill.py/author_new_island_crown_fill.py create V2 upper-crown expansion
and offset within original B envelopes, lower quarter/trunk/root exactly unchanged.
Fits gains1.3622/1.1131/1.1064/1.0500/1.2252/1.0806; offset<=.7056m. Derivative finite
difference error<6e-11, Jacobian determinant>=1;24 topology/UV/material-role/normal/bounds
checks PASS. Saved/reopened bough-broad-v002 SHA
08b3aadbcd9a7306198ae859f467d4266f170e4299ffb8c0f5af3820702fa695.
V2 export24LODs and host FBX proof PASS; clean receipt/sourceSHA/images verified before
handoff. Native/runtime v2 recipes, BoughBroad_V2 new D junction and CROWN_BOUGH_BROAD2_
route ready. V2 aaa05-bough-broad2-inspect-1 PASS6groups91trees/emptydestination in23656;
aaa05-bough-broad2-import-1 PASS24LODs/10savedpackages; host24LOD source/native proof PASS,
runtimev2 pins10package hashes. V2 six matched VIEWS reviewed: finer lagoon-rim silhouettes
and fuller coverage than V1; exposed pale ground and coarse neighbours remain. Separate
RELOAD PASS. motion-1 captured60nativePNGs;000/020/040/057/059 reviewed, no conspicuous
distant darkening recurrence in those finite samples. Exact restore/RELOAD PASS, dirty[].
cost-aerial-1 six balanced240frame stages/all822visible,91bounds/546facequeries per stage
and exact RELOAD PASS. GPU deltas+.48795/+.28960/+.29390ms; candidate8.1935/8.17235/
8.23175ms, basepass+.1802.. .1813ms, prepass+.0891.. .08965ms, shadows-.4721..-.53765ms,
18drawcalls. Memory allocation varies, not a stable per-tree saving. Limited aerial desktop
cost/motion, not VR or full-canopy approval. qualification.json qualifies ONLY these91.
Unreal23656 clean-close aaa05-bough-broad-source-close-1. Blender26572 inspected840object
canopy-v015; retained91 bindings in canopy-v016, all822poses/731otherplants/18terrain
unchanged. Saved/reopened sourceSHA0134bde8acf24e482bb18de194817a13e22c581e7028177f1f272896516c18e2,
all image files resolve; clean/closed before Unreal23808 started via broad-retention-editor-1.
Native retain-inspect-1/apply-1 PASS6groups91, pose roundtrip max2.67e-15, all other
represented world preserved. CanonicalCONFIGv16 then separate CANOPY_CHECK/SAVE PASS:
105contacts/19depths/7route sweeps/16jettycontacts/822roots+bounds+poses,
529homeactors/1697protectedpackages/41destinationactors. Map8441ff6fa98b923240e61378bf8b205597e9ff6259cdef5f3f83523f196cf15f.
Retained aerial reviewed,23808 closed clean. Fresh22324 via broad-retention-reopen-1:
CANOPY_AUDIT retain-fresh-audit-1 PASS with same map/source pins and full checks above.
Fresh entrance_taxi reviewed: actual roofed arch remains; rock/shores/coarse foliage still
need work. final-close-1 clean; final-ownership.json confirms all owned scenes/8000/9876
absent. Verified archive389payloads,362431458bytes, SHA
393efeeb91dbdf5a80fe3e6b3b27f939bb11f3ea0612de71c6857d617091be33.
Scoped checkpoint verification PASS167files/136assetpins/130LFSobjects, all130new cache
objects onD. Raw aaa05-bough-broad-checkpoint-1 owns staging and committed-head proof.
Next art scope below. Goal active. No existing storage cleanup or unrelated work staged.

**Live rim continuation:** Blender20264 saved/reopened/clean and closed. Original bough-atlas-v003 source
inspected clean, fourLODs258676/10122/8347/8347. Six remaining rim envelopes/counts63
inspected from savedcanopyv16. New source/native/runtime new_island_bough_rim_*_v1
recipes pin map8441ff6f.../canopyv16, preserve170retained crowns and all822poses.
Source bough-rim-v001 and native BoughRim_V1 are verified new D junctions. Generic
author_new_island_crown_family now optionally applies the qualified upper-crown fill
after original-envelope fitting; same smooth fields and Jacobian normals across allLODs.
R00..R05 have new spread/lean/twist shapes; root/lower-trunk protection remains.
Raw D:/SeaplaneVR-Authoring/new-island/aaa05-bough-rim-source-1. Build/source save/reopen
PASS24LODs, SHA f95fc35a0957526dbed72e67e1dcaae595810dfb137774eabcef5c3fc08c29e9;
source shape/fill normal Jacobians finite-difference errors<7.7e-11, determinant>=1.
Upper fills1.04376..1.15381, offsets<=.4001m. Export24LODs/host FBX PASS; original topology,
UV/material roles, normals and envelope checks PASS. All10 images resolve after reopen.
Initial host verifier used native recipe by mistake and stopped before checks; rerun with
source recipe passed. Read-only small_tree_02 source inventory also captured:12objects,
full near2,062,487tris/LOD1 495,533tris, three roles and four separate leaf templates;
all texture files exist. Needs dedicated efficient small-plant authoring, not direct589
rollout. Original sourceSHA3c28e4eb... unchanged; clean20264 closed. Unreal23796 sole owner
via gates/new-island/aaa05-bough-rim-editor-1. Native INSPECT PASS6groups63/emptydestination;
IMPORT PASS24LODs/10savedpackages and all24 host source/native checks PASS. Runtime pins
10packages. aaa05-bough-rim-views-1 six matched all822-visible comparisons reviewed:
finer uneven rim branches replace large faceted silhouettes; bare ground, brown streaks,
repetitive cliffs and small coarse neighbours remain. STATUS inactive/RELOAD PASS, dirty[].
aaa05-bough-rim-motion-1 finished57frames;000/019/038/055/056 reviewed, branch/palette
persist; limited sparse mono evidence. STATUS inactive/RELOAD PASS, dirty[]. Aerial cost
six balanced240-frame stages PASS, all822visible,63targets; GPU deltas+.28815/+.41955/
+.44740ms, candidate medians8.9404/8.64565/8.67730ms. Bounds/restoration/exact RELOAD PASS.
Limited63-tree retention qualified in raw qualification.json; not90Hz/headset acceptance.
Unreal23796 clean-close exited; first Blender launch guard stopped while that process was
still exiting, then absence verified before successful new9508. Blender9508 saved/reopened
canopy-v017 SHA85ebe137956f356b7d5f138b0171aa998262949588218cfeb162758bfb1353d0:
63mesh changes,822exactposes,759otherplants and18terrain preserved;840objects clean.
9508 closed after proof; listeners absent. Unreal19948 via retention-editor-1 completed
same-editor INSPECT/APPLY, canonicalv17, separate CHECK/SAVE and retained aerial review.
63bindings changed in six existing HISM groups; all822poses preserved, error<1.8e-15.
Full SAVE PASS105contacts/19depths/7sweeps/16jettycontacts/822root+bounds+poses;529homeactors,
1697protectedpackages and41destinationactors preserved. Saved mape0ae7e08... above.
19948 clean-close exited, ports absent. Fresh11384 via retention-reopen-1 AUDIT PASS exact
source/map pins and all full checks; entrance_taxi.png reviewed, real roofed passage intact.
11384 clean-close exited; final-ownership.json confirms all scene owners/listeners absent.
First prepare request
mistakenly retained old broad config filename; existing-folder guard stopped before writes.
Corrected both generated request and generator; exact new rim config now verified.
CROWN_BOUGH_RIM / BOUGH_RIM_RETAIN routes and motion -Rim added to existing helpers.

**Retained ground transition continuation:** previous rim turn PROGRESS, committed and verified
e826f4946d4f860afc9ee98f9601e41d37a3de7f. Original map e0ae7e08... is rollback. Unreal3848
was sole inspection owner via gates/new-island/aaa05-ground-streak-editor-1. New bounded helper
new_island_ground_streak_native.py/config_v1 routes ART_GROUND_STREAK_* through existing
tool, no new toolset/UFUNCTION. INSPECT-1 stopped at incorrect recipe path comparison
before any asset mutation; corrected bare filename check. INSPECT-2 PASS17groundsections/
17724tris/currentSurfaceV6 graph2434e354.../all protected world. Host analysis shows no
groundfaces belowZ.62; minfaceZ>.7 reflects source steep_ground_to_rock_normal_z=.7.
Near-vertical litter leak via smoothed normals is unsupported by this survey.
Fresh baseline aaa05-ground-streak-baseline-1 cliff_crown_transition reviewed.
GroundDiagnostic_V1 four saved unassigned assets on new verifiedDjunction, prepare-1 PASS
only mask-expression edits/compileerrors[]. NO_LITTER diagnostic removes visible brown
streaks; NO_SLOPE exposes stronger sharp white/brown stripes. Both actual captures reviewed,
STATUS inactive/GROUND_DIAGNOSTIC_RESTORED, all packages/world/map restored exactly.
These are diagnostics only; do not retain either. Inspection-3 additionally captures rock
triangles touching ground vertices, all17groundsections/boundaries; host analysis saved.
Hard material-slot boundaries and normal differences accompany the streaks; direct
normal comparisons include legitimate hard cliff edges, so not all differences are defects.
Next prototype: physically based soft litter fade near actual ground/rock boundaries,
preserving interior soil and existing limestone/water/geometry. Derive a world-XY distance
field from the inspected ground triangles and compare a versioned local shader candidate.
Do not substitute an all-rock/no-soil or no-slope diagnostic as the final visual fix.
Raw art-native/aaa05-ground-streak-* owns evidence.3848 clean-close exited, ports absent.
Blender2512 authored ground-feather-v001 throughMCP from17,724native ground triangles:
1024px/26.89354cm samples, exact Euclidean distance to rasterized ground footprint,
16m encoded range, fade2..7m. Brute-force EDT prooferror0, PNG readback7.44e-8.
First savedblend451a0b75... lost its zero-user packed image on reopen; clean inspection
caught it. Preserved that unqualified file/manifest in raw, added explicit fake-user
retention and source reopen assertion. Repaired saved source7c646106e7629633708a5fc0edc18746008785f633142abfcea5933dde45fe3f;
PNG50e9f2222e4a41824b6f4e9184301d352ccb1fe9f21b86439030cac8f7889ae8 unchanged;
packed image/fake-user/reopen/clean PASS.2512 closed afterproof, listenerabsence verified.
Unreal10076 was sole preparation/retention owner via gates/new-island/aaa05-ground-feather-editor-1.
Fresh INSPECT-4 PASS; GroundFeather_V1 three assets preparedUNASSIGNED onnewDjunction.
Exact original graph preserved except two added nodes and one distance-maskinput/code;
graph599ff29f88fc9afc8b8e2c735f953a0fa9a2bb16e5db5f66636536bbeb8d0e72;
compileerrors[],13samplers/2106pixelinstructions. Native close and whole-island before/
candidate views reviewed: long brown stripes recede; interiorsoil remains; broadbarepale
shoulders, repetitivecliffs/coarsesmallplants/wateredges stillneedwork. Both comparisons
restoredexactworld/packages/map, STATUSinactive. COST-1 sixbalancedtime-based4swarmup/
6scapturestages PASS/restoredclean; candidate GPU8.9108/8.43965/8.47555ms, paireddeltas
+.4756/-.35125/+.03875ms, basepass-.0113..-.0195ms, drawcalls/memoryallocationdelta0.
No reliable overallGPU improvementclaim; limitedmono, notheadset/fullgoalperformance.
MOTION-1 PASS56sparsePNGs along28mlateralpath;000/018/036/055 reviewed: no conspicuous
soil swimming/newseam inthoseframes, original stripesreduced; sparsemono notsmoothvideo.
shore_cost_motion now optionally accepts explicitmaterialslots and motioncandidate,
retainingdefaultslot0/unchangedmotion foroldcallers. Groundwrapper uses17groundslot2
bindings; allworld/packages/CVars restoredexact anddirty[]. No active callback/session.
qualification-1 pins99source/evidence files and eight actually reviewed images; qualifies
ONLY this ground boundary fade. RETAIN_INSPECT-1 verifies sourcepackages/graphs/parameters
and all current terrain bindings. SurfaceV7 is a new verifiedDjunction, with twoMI packages
inheriting unchangedSurfaceV6 rock graph7cf165e3... and qualifiedGroundFeatherV1 graph599ff29f....
surface_parent now checks declared sourcepackages/graph before its existing-parent return;
retained effectiveparameters also equal the inspected candidate. Canonical surfacesV7.
PREVIEW-1 changes34role slots (17rock visually unchanged,17ground). SAVE-1 PASS in10076:
105contacts/19depths/7sweeps/16jettycontacts/822roots+bounds+poses,529homeactors/1697protected
packages/41destinationactors. Saved mapf874f63d533c536298679150d13e0ec0f7fdcd1d50be0f517df78951c5521db6.
Retained close/aerial pixels reviewed: soil stripes recede, compact enclosed lagoon intact;
pale shoulders, repeated cliffs and water edges still prominent.10076 clean-closed; owner/
listeners absent before fresh26036. Fresh CANOPY_AUDIT-1 PASS same map/source pins and all
layer checks. Fresh entrance_taxi reviewed: real roofed passage persists, but arch geology,
shore/water colour joins and lighting need further work.26036 clean-close and final-ownership
verify all scene owners/ports8000/9876 absent. No active callbacks or exec sessions.
Neither NO_LITTER nor NO_SLOPE is retained. Source blend1 backup is unqualified and archived
only in raw evidence; final packed image source7c646106... owns the retained mask.
Final generator review added packed_image_reopen_verified to future successful generator
receipts; retained manifest already has that verified flag from actualMCP repair. Script
and source-recipe copy updated; sourceblend/PNG/native/map unchanged. Earlier uncommitted
archive preserved in checkpoint/raw-before-generator-receipt-field.zip before final archive.

**Live small-plant continuation:** previous turn PROGRESS, committed/verified
b3fcfdddd2389ab16254f9257ff85c4914f15ea0. Saved mapf874f63d... and SurfaceV7 unchanged.
Unreal19008 was the inspection/review owner via gates/new-island/aaa05-small-plants-editor-1.
Blender4472 clean-saved/exported and closed after fresh source readback; handoff/closed-owner
receipts exist. SmallPlants_V1 assets are saved UNASSIGNED; map/canopyv17 unchanged.
Raw aaa05-small-plants-source-1 owns fresh read-only source inspection. tree_small_02
source3c28e4eb... remains untouched. Host analyze_new_island_small_sprigs.py recovered
all2437sprig transforms (a465/b841/c469/d662), exact source UVs, maxcoordinateerror
3.93618e-7m. 60tile4096atlas authored viaMCP:12sprig views+48views of16actual bough groups.
All near/distant foliage uses one sRGB8 colour source; transparent RGB padding preserves
alpha/nonzero-alpha RGB in memory. Atlas source a615e927ad37368d642bbbeb9d71c9dad3a8bc13c7a399b18ea57b495ae7eed9
saved/reopened clean. New small-plants-v001 is a verifiedDjunction. Baked images actually
viewed; their data appearance is not native qualification.
First build stopped on104zero averaged corner normals in simplified branch geometry;
wood-diagnostic.json records positive-area faces with opposing normal cancellation. Reloaded
only own temporary mesh from unchanged source; valid geometric face normals now replace
only invalid corners. Repair counts104/94/92/88 byLOD; no zero-area faces removed.
Build2 saved12meshes/3variants/4LODs, source
0a169d7e709a46fc6284cc23f1038221ab45dec4a37c2dd7cf72d8326ea5dd46;
triangles31907/22874/3513/1587 each;2437near sprigs/16far bough groups with simplified wood.
All original bounds pass, analytic shape Jacobians validated, root preserved before fitting,
all normals/triangles nondegenerate; original source still exact. Source saved/reopenedclean.
Three supporting Blender previews reviewed: finer natural branching and foliage than coarse
lobes, consistent broad silhouette acrossLODs; far foliage differs in coverage. Old source
comparison has placeholder white materials, so this is geometry evidence only, not native
colour comparison. preview-result reports wrapper list-type error AFTER all3renders finished;
separate preview-readback PASS confirms all images/source12objects/clean. No rerender needed.
Generic preview helper now accepts explicit small-plant spacing/framing defaults, preserving
old settings for other callers. Export12FBX/12NPZ and host FBX proof PASS. Native INSPECT-1
and IMPORT-1 PASS3groups/589poses/14saved assets (3meshes,3materials,8textures), all12LODs
read back. Source tree wood textures have separate destination materials with pinned
2048source images, correct sRGB/normal-green settings. No map binding changed.
Initial host normal proof failed on branch corners in LOD0/1; preserve that result as
host-verification-sorted-corners.json. Per-role diagnosis and full oriented triangle proof
show ambiguous individual-corner ordering, not an import defect: all36sections match
positions exactly, UVerror<=2.981e-8, normalerror<.382deg, preserved winding/no ambiguous
triangle matches. New opt-in generic triangle verifier preserves tolerances/multiplicity;
five counterexample tests PASS (reordered opposing faces, actual flipped normals, missing
duplicates, mixed winding, UV corruption). Full source/FBX/native proof rerun is active
host session58736. No review callback yet. Next pin14packages, run matched native VIEWS
aaa05-small-plants-views-1, STATUS then RELOAD on same run, review all8images. Only after
visual evidence, finite movement and balanced affected cost consider retention. Current
files uncommitted; no native rollout yet. Keep NI-AAA active.
Latest user steering: "Yes these are much better, please replace all of the original low
poly bulky trees". Approved rollout scope is all589remaining coarse small_tree_00..02 on
the new island, preserving233already improved crowns and all822poses. Carry through saved
source/native retention after the current visual/motion/cost checks; no further permission
needed. Full generic12LOD source/native proof PASS;14native package hashes pinned.
Matched VIEWS aaa05-small-plants-views-1 complete8images, all reviewed; candidate finer
branching/foliage removes low-poly lobes. MOTION-1 complete56sparse native frames;000/018/
036/055 reviewed, broadly consistent foliage colour/branching across12..80m angular path.
Thinner silhouettes expose more ground. Both runs STATUSinactive and RELOADverifiedclean.
COST_AERIAL-1 sixbalanced240frame captures, boundsqualified, restored/reloadclean. GPU
candidate8.87855/8.80025/8.8159ms; paireddelta+.40915/+.29/+.3136ms;drawcalls-26.5..-27,
memoryallocationdelta0. Limiteddesktopmono, notheadset90Hz or fullAAA acceptance.
qualification.json pins36files/12actuallyreviewed images and latestuserapproval. All589
replacement qualified.19008 clean-close requested via aaa05-small-plants-review-close-1;
handoff to Blender for complete canopy-v018 source, then freshUnreal retentionINSPECT/APPLY,
canonicalv18 CHECK/SAVE and fresh audit. Current mapf874f63d...stillrollback; no rolloutyet.
Source author helper now accepts opt-in3material/tint-check settings; old4role defaults
unchanged. New small retention recipe/route preserves233crowns/all822poses/18terrain.
Blender20504 authored complete840object canopy-v018; source
e06793dc2d783242582ccec896a9ac065e64e4fceed8f047aa4bcd3df6d61b75 saved/reopenedclean,
allimagesresolve; all589changed meshes/all822poses/233otherplants/18terrain verified.
Clean20504 close requested after readback; startup guard stopped whileowner still exiting.
20504 subsequently exited/listenersabsent; Unreal4112 started via retention-editor-1.
Fresh RETAIN_INSPECT-1 PASS; APPLY-1 replaced all589 in3groups,233others andall822poses
unchanged. Canonical canopy nowv18. CHECK-1 PASS21groups/822roots+bounds; SAVE-1 fullPASS
105contacts/19depths/7clearances/16jettycontacts;529homeactors/1697packages/41destination
actors preserved. Saved map77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386.
All822destinationplants now natural:233priorcrowns+589smallplants, zero remaining coarse
CanopyNormals mesh bindings on the new island. Retained aerial/close reviewed;4112closed.
Fresh13112 AUDIT-1 fullPASS same source/map andalllayerchecks; archview reviewed, roofed
passage intact.13112clean-close andfinal-ownership confirmowners/ports8000/9876absent.
Sourcee06793dc...owns completev18. No active callback/execsceneowner. Earlier native/runtime
recipes pin rollbackmapf874f63d... andv17. Scoped durable checkpoint archived315payloads,
246416215bytes, SHA5a4426ba02c9d43edd0e0cc19f176bfc76c83f1902ec58d9fe33d55db8ff1be2;
55trackedassetpins. All53LFSobjects/808408606bytes verified usingD storage,zero newCpayload.
Initial mixed-storage reserve guard stopped before writes despiteC_required0; finalhelper
uses stricterD-onlypayload rule (C_required mustequal0); no existingcache moved/deleted.
Scoped91file checkpoint verified against workingfiles,315archivepayloads/helper snapshots,
55assetpins andall53LFScacheobjects. Commit identity/final proof lives in raw checkpoint
head-verification.json. Unrelateddirtyscripts/FileOpenOrderlogs remain untouched.

**Live cliff-form continuation — complete study, no retained art change:** preceding tree
checkpoint9f0c731c... remains the accepted all-natural population. TerrainV25/canopyv18/
SurfaceV7/map77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386 remain authoritative.
[Cliff-form audit](../audits/new-island/2026-09-15-cliff-form/README.md) records rejected
V26/V27 source/native comparisons and recovery. Raw aaa03-cliff-form-source-1. V26
source d28ee4df5b9c054be76a5a881c4fa10768e36ed9dcf724f6215d9643adbdc610 rejected: stretched
vertical fluting and upper face over plant456; preserve both failed source audits.
V27source792ea61029be12051c8a3b4da5390af7f766a1daa6fec080ccfed3d264986525 protects fullplant
columns and uses finer measured erosion. SourcePASS18closedmeshes/167142changedvertices/
max5.409847mXY; allZ/nonrock/shore exact, entirearch/floor/sectors00+15exact;
8588sharedcoordinates/maxgap0;822five-pointroots pass unchanged criteria. Native24360
IMPORT_PASS26isolatedpackages/18meshes exactcoords. APPLY_PASS105contacts/19depths/
7clearances/16jettycontacts/822plants;529homeactors/1697protectedpackages intact.
Matched before/candidate wall+aerial reviewed. V27 REJECTED VISUALLY: patchy smooth zones
between original repeated strips; no convincing coherent large-form improvement. No
motion/cost/retention/package work for this rejected version. Do not promote V26/V27.
FirstRESTORE crashed24360: dirty list held UPackage wrappers across LoadMap; fatalworldGC
leak in FPyReferenceCollector. Map bytes stayed exact. Helper now stores package names
only and collects Python garbage; failures require separateRESTORE to release applyframes.
Fresh16260 RECOVERY_AUDIT_PASS matched complete prepreviewworld/packages and allgeometry/
plant/collisionchecks. SecondAPPLY_PASS and correctedRESTORE_PASS (rollback-fixed-1)
verified exactworld/packages/map, then CLEAN_EDITOR_CLOSE_REQUESTED. Owners/8000/9876
confirmed absent. No activeexec/callback. Allnewsource/native/audit storage onD viafresh
junctions; no existingstorage moved/deleted. Archive87payloads/56917058bytes,
SHA8ca7c5f7b8ed24341cec6d05cdcafe9c700ac58b435e52337dd00dc53ee6378c;116source/native
assetpins.112LFSobjects/480538555bytes verified withzero newCpayload. Scoped helper/config/
source/candidate/audit checkpoint: raw aaa03-cliff-form-checkpoint-1 owns commit verification.

**Live scan continuation — source studies rejected, canonical island preserved:** cliff-form
checkpoint a0955b75d3651e0723a87d4221b2e4a53ee0e90f verified. Blender25588 source work complete;
canonical840object canopy-v018 reopened clean/exact, then process closed. Scene owners and
8000/9876 listeners verified absent. No active exec/callback. No Unreal operations this turn.
CC0 CoastalCliff04 donor bedc41d93fc9d7e621a3ffe8bea24ffd5db96a5fadfc96e85e4d24f5985fd28d
surveyed through BlenderMCP: actual width86.772m, height11m, front toward-Y; original
UVs/materials preserved. Sourcefront/back/top reviewed. Raw aaa03-cliff-scan-source-1.
scan-wall-v001 source a0a3359d05bf5154bb39c0dadbe882af360c43b6de010fd0b0de90cea51db76f
stretches LOD1 around rear237degrees. Inner-wall source view has large upper gap: detached
scan boulders distort front datum and push upper wall beyond outer-ridge crop.
scan-wall-v002 source822f262695264692723cc6f5b848776871314c6d1366a9a41d822fe0408e0790
uses largest connected component only and depthscale2.2:346541vertices/690774triangles,
all main-component faces retained, exact saved/reopened vertex/UV readback. Source inner
wall reviewed: more continuous actual rock masses, but exposed rim join and vertical stretch.
Original UV colour/tangent normal reviewed in temporary Cycles daylight; V2 REJECTED:
tall rounded slabs lose required horizontal bedding. Source image8231ab20caa12b48f1c35891c670bac217f31d54c02481369144cd039ba27736.
Do not promote either scan fit or spend native/motion/cost work on these rejected forms.
All822plants retained as reference;
they are NOT reprojected. Both studies cut old inner faces in12sectors and are OPEN visual
prototypes, explicitly retention_ready=false. Do not promote to runtime/collision assets.
All new source/raw storage uses fresh D junctions; canonical V25/canopyv18/map unchanged.
Read-only local donor survey: Coastal02 long/low proportions, Namaqualand02 angular but
sparse bedding, RockFace02 actual4.870x4.734m face has closer horizontal ledges. FirstNama
previewblank becauseLOD1 layerexcluded; correctedvisiblepreview reviewed. Original16donor
file/texture hashes pass. Preserve home scanned-wall campaign's failure history: enlarged,
overlapping/partly buried sheets left visible modular seams; do not repeat that assembly.
[Scan study audit](../audits/new-island/2026-09-15-cliff-scan/README.md) and raw
aaa03-cliff-scan-source-1 own58archivedpayloads/72675146bytes,14studyassetpins/16donorpins.
ArchiveSHA ae043f70c1d434fcc77ca2f9ed315c1ae8161d814098aca2d356419c0f7f7415.
Scoped commit/final verification lives in aaa03-cliff-scan-checkpoint-1/head-verification.json.

**Live AAA-03: V28/canopy-v019 RETAINED, fresh-verified.**
V12 panels rejected; V13 physical-height beds/V14 supportedplants qualified and now
integrated as completeV28. 18meshes/822plants/105cliffcontacts/19depths/7routes/
16jettycontacts/529homeactors/1697packages/41destinationactors PASS. 35lagoon and
34surface bindings pass after reopen. Normalized world exact qualifiedV14; reuse its
three comparison pairs,56sparse motionframes and two six-stage cost studies.
Inner GPUdelta+.367..+.475ms; aerial+.464..+.525ms. Monoeditor, not VR acceptance.
Blender23416/Unreal24352/8784 closed; ports absent; no callback/unsaved preview.
[Retention audit](../audits/new-island/2026-09-15-physical-bedding-retained/README.md).
Keep approved trees. Next NI-AAA03-RIM: bare rim/cliff-ground transitions; then OUTER
coarse joins and FOOT uniform shore. Water/jetty/camp/light/package/review remain.
Goal ACTIVE; retained environment improvement, not final AAA acceptance.

**Git recovery and scoped checkpoint completed.**
C: space became available. The exact original 2,054,856-byte Git index was restored
and SHA256-verified (c86e119e0797c35a03e38bc46ff743a532e06de7ad8233c477a42ee7d054bd1a).
Ordinary Git status and HEAD readback pass. The rejected metadata-relocation action
was not retried; .git remains on C and existing object/LFS stores remain untouched.
Original index backups and map rollback remain intact. See the
[recovery/checkpoint audit](../audits/new-island/2026-09-15-retained-checkpoint/README.md).
Fresh scoped staging covers hero-wall V1..V14 studies, complete V28/canopy19,
owned native assets, five qualification/retention audits, active helpers and this state.
The old 74-file staging proof is superseded; preserve unrelated dirty work.
Control: D:/SeaplaneVR-Authoring/new-island/aaa03-index-restored-checkpoint-1/.
Commit 5caee751c4c4e6dbc0b01e2ee89b87a4d4b25649 verified: 373 scoped files, 213 LFS
payloads, five archives, exact retained source/native pins and working-file equality.
Readback is in head-verification.json. Ordinary Git is usable again.
The canopy selector now uses ../../artifacts/islands/island_02/canopy-v019/authoring-config.json,
verified to resolve exactly the same recipe; it no longer requires the c19 alias.
No source geometry, plants, map or native assets changed during this recovery.

Integration control:
D:/SeaplaneVR-Authoring/new-island/aaa03-physical-bedding-integration-1/INTEGRATION-STATE.json.
RETAINED/FRESH_AUDIT_PASS. Map46da8664..., no owner or callback. Raw/state/source/native
pins and verified archive remain in the retention audit. Its C-full/Git notices are
historical; use the recovery/checkpoint audit and current state above.

**RIM source method proved; V2/V3/V4 art held.**
This goal turn is PROGRESS: source boundary preservation, complete saved trials,
matched visual diagnosis and bilinear surface correction. NI-AAA remains ACTIVE.
[Source study audit](../audits/new-island/2026-09-15-rim-collar/README.md) owns the
recipes, actual before/after views, diagnostic variants and verified archive.
Source checkpoint b59c559bf1c05fd73fbf2610d0f0010d058450ac verified48scopedfiles; LFS payloads present.
Final receipts: aaa03-rim-collar-checkpoint-1/head-verification.json.
Control D:/SeaplaneVR-Authoring/new-island/aaa03-rim-collar-source-1/STUDY-STATE.json.
Blender4672 closed after clean exactcanopy19 readback; fresh processes/9876/8000 empty.
Prior13824 exited during full-scene preview; cause unknown. Terrain-only renders succeeded.
Do not repeat V1 custom-normal encoding compensation. Coplanar collar keeps original
smooth fans/auto normals;07/08 outsideerrors0.0000328422/0.0000309944 < unchanged0.0002.
V2 contour terraces held. V3 planes/grain held: zero-relief remesh reproduced strips;
macro-only/no-shadow views confirmed the defect; near-point merge/beautification did
not remove it. Bilinear sampling of original warped quads corrects most interior strips
with at most0.026025/0.026875m reprojection, preserving the coplanar boundary.
V4 full840objects saved/reopened exact;822plants/16other terrain unchanged; both edited
sectors228732tris (+59340total). SHA07b21829fb7ddd5501d3dc692b970208aa2a12eec316a96600dfba9b8b5a33d1.
Actual V4 pair still shows broad smooth shoulders and scooped inset patches. Art HELD;
no root movement, native import, motion/cost qualification or retention of these trials.
Next: temporary medium-scale connected rock-plate/joint prototype using the proved
collar/bilinear method; introduce unequal positive/negative relief and break smooth
shoulder/cliff-top transition. Avoid contour bands, sunken panels and grain-only passes.
Inspect actual source views before saving another full candidate or reprojecting roots.
AcceptedV28/canopy19/map46da8664... and all822 approved natural plants remain unchanged.
Current package/final played arrival/user AAA review still outstanding.

**RIM V5–V8 source/native study finished; V8 art HELD.**
This turn is PROGRESS. [Study audit](../audits/new-island/2026-09-15-rim-plates/README.md)
owns four actual native pairs, source/context studies, native checks and the next remedy.
V5 undersampled fractures held; V6 larger plates held as quarry-like platforms.
V7 smaller fragments/bent contacts improved the local101plant source context and saved
full840object source SHA26003f5e34bcdb2de23769400ea3f047354561355a1bf8e7b51c084b0eefe293.
V8 source SHA86184af547ce92fb60686a528c7e3a066572eb5bd39c9b5d1d1b5885bcb4cd7c
translates38plants, max1.66643m. All822 support/spacing/prisms pass; models unchanged.
Two321612tri sectors (+245100); other16 exact. Outside normal errors0.0001085401/
0.0001271367 <0.0002;9269shared positions exact. No proper nonadjacent crossings found.
Fresh independent scope/root check and complete clean source save/reopen passed.

Unreal19444 inspected acceptedV28/c19, imported two exact native meshes plus four
importer materials into isolatedRim_V8, then previewed only two meshrefs/38plant moves.
Native checks PASS:822roots/40contacts/7routes/16jettycontacts/529home/1697packages/
41destination. Four matched pairs inspected: aerial, inner wall, oblique rim, closer rim.
Small local fracture improvement; broad smooth shoulders and collar still dominate.
V8 HELD at native visual review; no motion/cost study or retention. Six trial packages
remain saved and unbound. RIM_ diagnostic dispatcher selects heldV8 only on explicit use.
HERO_/INTEGRATE_ selectors and all active terrain/canopy selectors remain preserved.

RESTORE verified exact saved world and822 original plant poses. Map still46da8664a...
Blender944 andUnreal19444 closed clean; fresh owner/listener8000/9876 arrays empty.
No callback or dirty preview. QUIT_EDITOR interrupted the client HTTP reply; native
close receipt, normal exit log and fresh absence prove clean shutdown. No C++/BP change.
Controls: aaa03-rim-plates-source-1 and aaa03-rim-native-1/STUDY-STATE.json onD.
Scoped commit4b8b31587fe5cb66055b05f30ce45ac25d78070c verified71files/28LFS payloads.
Raw105members/32703456bytes SHA6efe7fd9a35208a0badd706e03345977787e1722ace05020ac586c6d37e42c7d.
Checkpoint aaa03-rim-plates-checkpoint-1/head-verification.json and audit receipt.
Unreal toolsets listed/described and calls serial via scripts/mcp/unreal_client.py.

Next follow the study audit's next-art-plan.md: reshape medium-scale shoulder forms
and their cliff-top connection before more fine detail or density. Inspect the actual
cross-section, prototype unequal connected outcrops/short ledges/soil pockets across
the relevant transition at moderate density. Define any expanded interior edit scope
explicitly; keep genuinely unchanged borders/normals and the full822 plant contract.
Do not repeat V8 imports/qualification unchanged or another three-row grain field.
AcceptedV28/c19/SurfaceV7/WaterV5 remain. FullNI-AAA active, current package still old.

**RIM wider forms: V9–V13 study complete; V13 art HELD, exact baseline restored.**
Previous turn PROGRESS: V8 native visual hold changed next action. Current turn adds
visible medium-scale shoulder scarps and fixes an observed upper-lip fold.
Blender21416 started2026-09-15T12:21:42+10 with the isolated MCP profile and is now closed.
Initial3096 exited without the profile; corrected launch followed confirmed absence.
Unreal21304 started2026-09-15T12:57:08.9179059+10 and closed normally13:13:44; Blender closed.
Control aaa03-rim-forms-source-1/STUDY-STATE.json and aaa03-rim-forms-native-1.
Fresh MCP list_toolsets/describeNewIslandTools and INSPECT passed baseline18meshes,
822plantcontrols,529homeactors/1697packages/41destination. Four baseline captures complete.
No pending native operation, dirty preview or live callback. Fresh owner/listener arrays empty.
V9 expanded rows126..141/columns14..130, connected scarps at15cuts, +41580totaltris;
long smooth terraces held. V10 interrupts/weatherers ledges at47cuts, two264204tri
sectors (+130284), outsideerrors0.00001990795/0.00003337860 <0.0002. Matched source
rim/context101plants/wide terrain views inspected. V10 complete840object source saved/
reopened exact SHA6fb2cd4bf3a3b7b1d8ac1441885a8a30d5c37c734a6ddac8b2356933c8c6a746.
V11 source f23fbf6b02ca7a1a155f1bf4f8503abd9b19c0e31d926bdf93541faee94177b4
fits48plants; full822 support/spacing/prisms pass. Geometry found3propercrossings in
Sector07 cols114/115 rows131/132; V11 HELD, must not import. Ground overhang had folded
across upper cliff. V12 reduces inward lip projection0.9→0.2m; temporary full geometry
proof has0propercrossings,9269sharedpositions exact and unchanged outside bounds/normals.
Corrected source view inspected; subsequent native visual hold is recorded below.
V13 complete supported source SHA3862d96410c9a52b26d0c3eba01d28146d8bd32ff67039837b3b47ac5d6ed4ac
uses acceptedc19 plus the pinned V12 recipe and verified geometry. Independent scope/root
and geometry checks pass:840objects,822supportedplants,48translations(max3.74724m),
other838object geometry signatures unchanged; no proper crossings,9269sharedpositions exact.
Two FBXs and136contactrays exported and hash-pinned. Actual saved101plant context viewed.
Source reopened clean before documented PID/command/start-verified host lifecycle shutdown.
Connector quit operator was blocked and its suggested bpy.app.quit API absent; no policy
patch or unsaved work. Fresh closed-readback-2.json owns absence evidence. No pending MCP.
Native isolated Rim_V13 import exact:two264204tri meshes plus4importer materials saved.
Only2meshrefs/48plants changed in preview. CHECK822roots/136contacts(max0.00478112cm)/
7routes/16jettycontacts/529home/1697packages/41destination PASS. All4matched view pairs
actually inspected. Larger ledges visible, but close crest/shoulder still rounded pale
mounds; aerial improvement insufficient. Inspected temporary cliff-material substitution
on only groundslot2 of07/08 did not remove shape softness. Its close image inspected;
SLOT_RESTORE and full RESTORE proved exact original material/world and822plant poses.
V13 HELD, no motion/cost or retention. Six trial assets remain saved unbound; RIM_FORM_
dispatcher routes only this explicit diagnostic. AcceptedV28/c19/map46da8664... intact.
QUIT_EDITOR interrupted HTTP response; native close receipt, normal exit log and fresh
closed-readback.json prove shutdown. Current turn PROGRESS: medium-form and material
diagnosis changes next source method. [Wider rim audit](../audits/new-island/2026-09-15-rim-forms/README.md)
and next-art-plan.md own source attempts, nine native views, checks and exact remedy.
Scoped commitf2d9277206251d9befd319380da2aed83be490ba verified95files/36LFS payloads
(1086917745bytes). Raw186members/35326447bytes,
SHA1abe2faedb5fb6e16f9e5a9727d10f82b91bac5f4e3ee34966bfa3c2e9a8fcd3.
Checkpoint aaa03-rim-forms-checkpoint-1/head-verification.json; audit copy owns the proof.
Controls aaa03-rim-forms-source-1 / aaa03-rim-forms-native-1. Resume angular crest prototype.

**Angular crest V14–V18: local visual/motion improvement, cost measured; restored/closed.**
Previous turn PROGRESS: wider-form/material evidence changed the source method.
Fresh owner absence verified before Blender16496 launch2026-09-15T13:25:10.4299291+10,
isolated profile/loopback9876; source work finished and16496 closed. Controls
aaa03-angular-crest-source-1 / aaa03-angular-crest-native-1. Unreal14984 started
2026-09-15T13:50:43.479811+10 and closed normally14:16:26. No editor/Blender owner remains.
MCP discovery and initial inspection passed, then exact acceptedcanopy19 opened840objects.
V14 rays trace190visible terrain hits,47selected ground hits; the close camera's exposed
ground chiefly spans rows132–134. Source previews now match native90degree horizontal
FOV(18mm/36mm sensor), correcting prior narrow40mm prototype framing.
V14 temporary Sector07 uses six connected piecewise-planar caps and recessed soil,
two baseline/candidate close images viewed. Closed264204tris, outside normalerror0.00001990795,
outsideUV/materials/positions preserved. Shape has useful facets but six separated caps
look like cut blocks; source HELD at form stage, no full blend/root fitting/native export.
Baseline840objects reopened clean after each preview. V15 reduced six caps to three lower,
asymmetric inclined outcrops. V16 added chipped perimeter/scanned micro-relief, but two
straight fissures and unbedded extruded sides looked too schematic. V17 adds finite uneven
side beds and irregular small plate contacts. Actual90degree close bare/context and oblique
context images viewed against fresh baseline101plant context: local outcrops worth native
comparison; broader shoulder remains unfinished. Temporary tree alignment is not qualified.
V17 independent geometry proof PASS:only07differs/17others exact,132104verts264204tris,
0propercrossings/0zeroareas,9269sharedpositions exact. No full V14–V17 blend copies.
V18 complete source SHA7e0a58096350a297b6cf3bc5e9843097571ef0c63dce6c7225e32b49df549749
built directly from acceptedc19 and pinned V17 recipe/checked arrays. Independent geometry
and full scope/root readback pass:840objects,839unchangedgeometry signatures,822supported
plants,27translations(max2.575955m),spacingmargin0.0359811m,protectedprisms clear.
Source saved/reopened exact. One FBX and83collision rays exported; actual saved101plant
context viewed at matching90degree camera. Clean source handoff readback passed840/822/
SHA/dirtyfalse; documented PID/command/start-verified host lifecycle stopped Blender.
Immediate post-stop CIM briefly retained terminating PID; closed-readback-2.json confirms
absence, and the Unreal launch independently checked no prior editor/Blender owner.
Fresh Unreal discovery/INSPECT passed. Rim_V18 import saved one264204tri mesh and four
importer materials. Preview changes only07meshref and27declared plant translations.
Deferred CHECK passed822roots,83surfacecontacts(max0.00224949cm),7routes,16jettycontacts,
529homeactors/1697protectedpackages/41destination. Four matched native pairs inspected:
local inclined outcrops and broken ledges improve the exposed07opening; most of the
island remains unchanged and needs further work. No finalAAA/userapproval.
Close oblique motion aaa03-rim-v18-motion-1 PASS:51sparse native frames/1922engine poses,
32.99m captured camera path. Frames0,10,15,25,35,40,45,50 actually viewed; local ledges/crowns
coherent in those samples. Exact camera/settings/world/package restoration passes.
Not continuous-frame flicker, played flight, stereo or90Hz acceptance.
Close/aerial cost completed six balanced240frame stages each;230samples/stage analyzed.
Close GPU deltas +0.17205/+0.15465/+0.09685ms, basepass +0.0902/+0.1024/+0.0942ms.
Aerial GPU +0.10145/+0.07365/+0.54220ms; basepass +0.0204/+0.0246/+0.0266ms.
The larger third aerial total has measurement variation; no headset-budget claim.
Decision: preserve the angular design but compare23versus47subdivision cuts before
production retention/expansion. Current one-patch topology adds65142tris; this is a
deliberate optimization choice, not an invented failed automatic threshold.
RESTORE proved exact accepted world/all822poses/map46da8664...; five Rim_V18 assets remain
saved unbound. All callbacks finished. Clean CLOSE wrote its receipt then QUIT_EDITOR
interrupted HTTP response; normal exit log and fresh closed-readback.json prove absence.
The saved source/native selectors remain V28/c19/SurfaceV7/WaterV5. No pending operation.
Motion/cost helpers are in rim-v018; initial executed native helper preserved in
aaa03-angular-crest-native-1/helper-snapshots/native-initial.py. Host preparation hit a
CRLF marker assertion before editing the native helper; finish-qualification-preparation.py
completed the explicit dispatcher and visual-review receipt. No asset mutation failed.
This continuation is PROGRESS: new angular design, corrected source/native FOV,
full source/native/movement evidence and measured cost determine the next action.
[Angular crest audit](../audits/new-island/2026-09-15-angular-crest/README.md) owns all
attempts, eleven native images, motion/cost limitations and next-art-plan.md.
Raw312members/220919510bytes SHA04d1e47bba1b92df57a48e8d698c7f99fad20bef2ca40c1ab0d9c7e73a2532df.
Scoped checkpoint verification is in aaa03-angular-crest-checkpoint-1 onD.

**Lighter angular rim retained — all owners closed; this continuation is PROGRESS.**
Previous goal turn PROGRESS. Current23-cut V19 source preserves the47-cut V18 forms in
matched source/native views;07 is230940triangles,33264fewer thanV18,31878more thanV28.
V20 source dc1645370d2606a99b94e0edcbdc89a1784b41b6deab6d0fa72a4f0af12e498b;
840objects822naturalplants,27translations(max2.575815605m),fullsupport/spacing/prisms.
Geometry/scope checks pass:0crossings,0zeroareas,9269sharedpositions,other17exact.
CompleteV29 terrain883d7db87e27571f05c0b4b3c22f6af692327e8126b4fdcb89ee0730352b4de6,
18closedmeshes1908530tris; completec20 f8ca53f8efc190112d9f5c9b7a689b68a0386df8722a36c65834397d09dc4fec,
840objects822plants. Both saved/reopened with15passage/9arch/19depth checks. Full1024px
V28/V29depth/filtereddepth/coverage/PNG exact; WaterV5 unchanged.
Blender14152 closed after saved/clean handoff; closed-readback-2 confirms absence.
Unreal23284 started2026-09-15T14:45:25.2558375+10. Fresh list/describe/INSPECT passed.
Rim_V20import/apply/CHECK passed83contacts(max.002175166cm),822roots,7routes,16jetty,
529homeactors/1697protectedpackages/41destination. Four matched native pairs and V18
close/detail compared: useful cap/bed forms retained with less geometry; other bare slopes,
outer joins, wall repetition and shore/jetty finish remain. Actual51motionframes/1970poses,
32.9923m path,frames0/10/20/25/35/45/50viewed; exactrestoration passed. Sparsemono only.
Balanced6x240frame cost per view: closeGPU+.14870/+.16845/+.00620ms,
basepass+.06345/+.06350/+.05940ms. AerialGPU-.01605/-.06455/+.11570ms,
basepass+.01530/+.01130/+.01640ms. Prior47-cut basepass deltas larger, but cross-session
totalGPU variation prevents a precise tessellation speedup claim. NoVR/90Hz acceptance.
qualification-decision.json qualifies this one patch; trial RESTORE exactV28/c19 passed.
Canonical V29 INSPECT/IMPORT/APPLY passed:26saved nativeassets,18terrainreferences/tags
and27plantposes; deferred CHECK proved exact equivalence to the reviewed RimV20 world.
Explicit SAVE passed, mapcf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c.
Selectors now previousmassing-v028/candidatemassing-v029, canopy-v020, lagoonV29.
Unreal23284 closed clean; ports absent. Fresh15448 reopened and passed fullAUDIT with
all822roots,105terraincontacts,19depths,7routes,16jettycontacts and home preservation.
Fresh aerial and arch images actually reviewed; same local forms/compact enclosure.
Fresh15448 then closed clean; final owner/listener arrays empty. No pending MCP/callback.
Source/native controls aaa03-angular-density-source-1 / aaa03-angular-density-native-1;
integration aaa03-angular-integration-1 onD. Audit archive and scoped commit verification
live in aaa03-angular-density-checkpoint-1/head-verification.json. Do not redo qualification.
No C++/Blueprint changes. Existing baseline D3D11 debug-view shader compiler errors and
CPU-access/navigation warnings occur in editor logs; no normal material compile change.

**Next art scope:** retainedV29/canopy-v020/SurfaceV7/WaterV5 is the baseline.
Follow angular-density-retained/next-art-plan.md. The lighter07 crest is complete.
Address the large unfinished bare shoulders and coarse outer/arch-side joins visible in
the fresh aerial/arch views. Keep geological scale variation and avoid stamping identical
caps around the ring. Preserve all822naturalplants; reproject only affected plants when
terrain changes, keeping support/spacing/prisms and collision coherent. Measure affected
new geometry and inspect matched/moving native views before another complete retention.
Do not repeat V18/V20 qualification, V29 integration, original bulky-tree replacement,
old colour diagnostics or construction. Earlier trial recipes pin historical maps.
Current package remains old; full NI-AAA stays active. UseD for new storage, preserve
rollback/caches/archives and unrelated dirty files. No C++/Blueprint change this turn.

[Small-plant replacement audit](../audits/new-island/2026-09-15-small-plants/README.md) owns
all589replacement source/native/motion/cost/retention evidence and userapproval. Fullnewisland
population822nowusesnaturalplants. Rawsource aaa05-small-plants-source-1, scoped checkpoint
aaa05-small-plants-checkpoint-1. This is PROGRESS towardNI-AAA, not finalenvironmentacceptance.

[Ground boundary audit](../audits/new-island/2026-09-14-ground-feather/README.md) owns this
continuation's source, diagnostic comparisons,56motion frames, affected cost, retention
and fresh audit. Raw source aaa05-ground-feather-source-1; qualified evidence in
aaa05-ground-feather-qualification-1; scoped commit verification in aaa05-ground-feather-checkpoint-1.
This is PROGRESS. Current package/played arrival/VR performance/user visual acceptance
remain outstanding; the public launcher still points to the old lagoon-ripples1-1 package.
Final raw archive321payloads/176694391bytes,
SHA5ed9cd0054827aa64a4cd8fee2fc52deadc08c043147be629fddcfcf8b3117f2;
16trackedassetpins. Scoped43file checkpoint verified against working files, raw payloads,
helper snapshots and assetpins;21LFSobjects kept onD with no newCbytes. Commit identity and
final hash proof live in checkpoint/head-verification.json. Goal stays active.

[Sixty-three rim-tree audit](../audits/new-island/2026-09-14-bough-rim/README.md) owns this
continuation's source, comparisons, motion, cost, retention and fresh audit. Raw source
aaa05-bough-rim-source-1 and scoped checkpoint aaa05-bough-rim-checkpoint-1 preserve pins.
This is PROGRESS; current package/played arrival/VR performance/user visual acceptance
remain outstanding. Existing goal stays active. Verified raw archive305payloads,
290408973bytes, SHAab785bb0721639b4f026077b67065bb418d091b565529f3640d2a63e7e067678;
72assetpins. Scoped95file staged checkpoint verified against working files, archive
payloads/helper snapshots and72assetpins. All71LFSobjects/1025057809bytes verified onD,
zero new C bytes. Commit identity/check is recorded in raw checkpoint head-verification.json.
All scene owners closed; resume the ground/small-plant art scope above. Goal active.

[Ninety-one broad-tree audit](../audits/new-island/2026-09-14-bough-broad/README.md) owns the
previous continuation's V1/V2 comparisons, motion, cost, retention and fresh audit. Source/
helper/native pins and scoped commit verification live in raw aaa05-bough-broad-checkpoint-1.
This continuation is PROGRESS, not final AAA acceptance; keep the existing goal active.

[Fifty-tree family audit](../audits/new-island/2026-09-14-bough-family/README.md) owns the
previous continuation's comparisons and309payload archive,248786583bytes, SHA
6fa3d4ea6b88ea651296b560ee079ace6919642fbbeb423337a106cdc78dda8c.
Source/helper/native pins and scoped commit verification live in raw
aaa05-bough-family-checkpoint-1. This continuation is PROGRESS, not final AAA acceptance.

[Bough qualification/retention audit](../audits/new-island/2026-09-14-bough-qualification/README.md)
holds the previous17-tree comparisons, attempt history and verified raw archive. Previous turn PROGRESS:
17source/native crowns retained with balanced distant appearance; final AAA acceptance,
broader canopy performance, current package and played/headset/user review remain open.
Archive623payloads+manifest,485503167bytes, SHA
eccb55034e874a18717d90b234f461b2bf0ba3a254f78b297b79d0b61f6abb0e.
New source/native/audit folders and42LFS files use verified storage; no existing cache or
archive cleanup. Detailed staging proof goes in raw aaa05-bough-checkpoint-1. Preserve
unrelated dirty scripts and FileOpenOrder logs. No C++/Blueprint changes this turn.

**Previous AAA-05 checkpoint: source-derived bough crown, darker V2 palette UNASSIGNED.**
Blender19860 and Unreal14520 saved/restored/closed clean; ports9876/8000 absent.
Startup evidence gates/new-island/aaa05-bough-editor-1. Saved map062284... unchanged;
all822poses retained,12natural crowns/810coarse plants. NI-AAA remains active.
author_new_island_bough_crown.py/new_island_bough_crown_v1.json built ONE fuller A01 crown:
full near geometry fitted to the original envelope;64 actual-source spatial boughs with
three unique principal projections for middle/distant foliage.192cards,4096px atlas.
Source bough-crown-v001 SHA5e36ab93d6470062e5aa9bccac7d5ebb68202efcd0a56672f27b921665f85c0b;
fourLODs258676/10122/8347/8347triangles. Side/overhead comparisons show retained irregular
silhouette and similar distant canopy; four source/FBX correspondence checks PASS.
Initial preview tool response failed because result was a list; both images completed
and were independently inspected, then later clean source proof passed. Do not rerender.
Both BoughCrown native destinations are saved verified D-drive junctions. Recipes
new_island_bough_crown_native_v1/runtime_v1 target17 A01 trees, all822 remain visible.
Unreal14520 CROWN_BOUGH_INSPECT/IMPORT and four host source/native checks PASS; positions
exact,maxnormal angle.383345deg. BoughCrown_V1 seven assets saved. VIEWS-1 six1280x900images
in185.75s reviewed: finer/full irregular foliage but lime-green crowns,17trees only.
Memory restoration and exact saved-map RELOAD PASS, no dirty packages. All822visible.
COST_AERIAL-1 six balanced240frame stages with17bounds/102face-box probes each PASS,
reload PASS. Paired GPU deltas -.01945/-.28535/-.26710ms; basepass +.031ms/prepass+.020ms.
No overall regression in this17-tree mono desktop sample; not all-canopy/VR approval.
BoughCrown_V2 palette-only copy imported/saved/host verified; source geometry and V1 atlas
textures reused. Leaf tint [.30,.34,.25] versus V1 [.5,.68,.38]; four materials/one mesh.
V2 VIEWS-1 six1280x900images/95.65s compared identical crowns: darker olive palette preferred.
STATUS inactive, exact memory/saved-map RELOAD PASS; clean final editor close verified.
V2 leaf shader1316instructions versus V1's1314; V1 aerial sample is not V2 performance proof.
Native-v2/runtime-v2 recipes own palette; Blender source keeps initial preview palette.
No prototype retained in map; coarse surrounding crowns and shadows still dominate.

Previous next action (now superseded by live qualification above): reopen Unreal, fresh same-editor V2 INSPECT with new run ID, update runtime inspection
pin. Prepare finite angular motion/LOD review plus focused close cost versus ORIGINAL
COARSE17A01 trees. Current V2 runtime_baseline is V1 for palette comparison; explicitly
declare the coarse baseline in the next cost recipe and preserve the successful old recipe
snapshot. Do not repeat unchanged aerial timings or old rounded-lobe experiments. If
motion/cost qualify, retain pilot and extend to varied crowns; broader822/VR tests remain.
No C++/Blueprint changes; source/native compile/save and helper syntax checks passed.

[Bough-crown audit](../audits/new-island/2026-09-14-bough-crown/README.md) preserves141payloads
plusmanifest,72798342bytes; raw.zip SHAee85c9d9fc07db535649a47b5e5fd45b87ce89f0359a03d1a2878b3a430334c5.
New source, both native folders and audit use verified D-drive junctions.12source plus
26native/audit LFS objects verified on D; existing storage untouched. All59 checkpoint
files,32asset pins,141archive payloads/helper snapshots and38LFS cache objects match
working and staged bytes (normal text line endings for GAME-STATE/.gitattributes).
Raw checkpoint-verification.json records exact hashes. No existing cache/archive cleanup.
Raw requests/results: D:/SeaplaneVR-Authoring/new-island/aaa05-bough-source-v001.
Prior owner-closed statement below refers to the preceding committed turn.

**Previous AAA-05 checkpoint: fitted 67-tree family remains UNASSIGNED.**
All owned processes closed: Blender17316, Unreal25948; no listeners/callbacks. Saved map
still062284... and canopy-v013;12natural crowns/810coarse/all822poses unchanged.
Source crown-family-v001 SHA4479f765eba32658048182da4964c4542db068a1822a1e46dfc57aae711ff616
has five yaw/scale fits inside original a01..a05 envelopes (.985margin),67trees total.
Each has fourLODs258676/130013/67088/29328triangles. All20FBX/native correspondence PASS,
positions exact, maxnormal angle.389918deg; source saved/reopened clean. New native
/CrownFamily_V1 meshes/materials saved, never retained in map. Home529/packages1697/
destination41 preserved. Family/LOD source images and native images inspected.

VIEWS-1 originalFAIL retained: notifying override array reran Blueprint construction,
invalidating HISM pointer. Inspected only five target actors changed and all saved packages
exact; FAILED_RELOAD verified full original scene/clean map. Runtime binding now clears
array with PropertyAccessChangeNotifyMode.NEVER then SetMaterial, verifies live identity,
exact array length, same poses, transformed bounds and six face-box probes perinstance.
VIEWS-2 six1280x900images/99.09s, restoration/reload PASS; aerial/waterline usable, close
camera inside coarse neighbour. VIEWS-3 farther35m still obscured; VIEWS-4 raised+25m
provides useful near oblique view. Both restored/reloaded clean. Do not reuse occluded
views as close-art evidence. No neighbouring plants hidden or moved.

Finding: fine natural foliage improves local silhouette but exposes more bare ground and
appears too bright versus references. Coarse canopy still dominates. Do not retain this
family as a finished art improvement. DistantLOD leaves remain enlarged.
COST_AERIAL-1 and COST_CLOSE-1 each six balanced240frames,230kept;67bounds/402face probes
perstage/restoration/reload verified. GPU deltas aerial+2.48165/+2.63040/+2.60260ms,
near+.34930/+.40200/+.04425ms. Aerial basepass~+1.36ms/prepass~+.89ms; near shadows~+1.69ms.
Aerial candidate total10.58205..10.65010ms;24extra drawcalls (near41). MonoRTX3070D3D11SM5
only, no current played/package/stereo/PSVR2/performance acceptance. No motion trial needed
for this rejected family. Original crown-cardV3 remains unassigned too.

Recipes new_island_crown_family_v1/native_v1/runtime_v1.json; raw aaa05-crown-family-v001,
art-native/aaa05-crown-family-*, startup gates/new-island/aaa05-crown-family-editor-1.
[Crown-family audit](../audits/new-island/2026-09-14-crown-family/README.md) preserves175payloads
plusmanifest,164795314bytes;raw.zipSHAc1ea43b4d2c469fad41d5bff26981fbc87587b625d397a9fe4e55b98833af2db.
All82checkpoint source/native/helper/archive/image pins match working, staged and local LFS
bytes (59LFSobjects). Public source crown-family-v001, native CrownFamily_V1 and new audit
use verified D-drive junctions;41source and17new review/native cache objects were verified.
No old archive/cache moved/deleted. Attempted
old-archive cleanup was rejected before execution; authoring continued safely on D.
C drive remains low (~660MB after staging). Preserve junction targets. This is source/art
and measured-cost PROGRESS, not a retained whole-island visual improvement or NI-AAA completion.

**Previous AAA-05 checkpoint:** all prior owners closed (Unreal19496/20348, Blender14472),
no callbacks/listeners. Retained crown inspect-2 PASS; close-1/aerial-1
each completed six240-frame stages with refreshed HISM bounds and72face-box controls per
stage. Both reloaded exact saved map, zero dirty packages; full scene and poses verified.
Close-1's original FAIL is preserved: known map-dirty after same-pose refresh, followed by
verified reload. Tiny pose round-trip hash differences are normalized only after independent
<1e-10 numeric checks. Aerial-1 restored without errors before explicit clean reload.
Views-1 six1280x900 matched PNGs reviewed,96.79s; reload verified, no active callbacks.
Natural pilot clearly improves close silhouette;12trees make only a small aerial difference.
Close GPU deltas+.32465/-.55245/-.61070ms; aerial+.02550/+.08670/-.14375ms. Aerial base+prepass
cost+.41125/+.41125/+.42705ms, shadows lower. These noisy desktop12-tree controls do not
justify all822 rollout or VR approval. All822placements and saved packages remain retained.
New source candidate CrownV3: fitted UV leaf cards, no leaf thinning; wood/branches exactV2.
Source crown-prototype-v003 SHA77ad5a54f5160ea2c1444bbb3e56bf29f00a71fa697fd64d0f01949add06d9c3,
fourLODs83502/42430/23294/11834triangles. Fitted positions/custom normals; native bounds
include allLODs. Median card UV area1.507x means lower geometry is NOT proof of faster GPU.
Source matched/LOD renders reviewed: similar natural silhouette, progressively larger leaves
inherited at distantLODs. Source saved/reopened clean; Blender14472 exited after close proof.
FBX and native import/host correspondence PASS, maxnormal angle<1deg, no zero normals.
Unassigned /CrownPrototype_V3 assets saved; production map still exactV25/CrownV2.
Card views-1 completed six1280x900 matched PNGs in108.65s, visually similar to retainedV2;
close/aerial each completed six240-frame bounds-qualified CSV captures, explicit reloads
verified zero dirty packages. Card totalGPU deltas close-.13830/+.14075/+.70510ms,
aerial+.05855/+.15420/+.09785ms. Aerial base+prepass improves~.19ms but totalGPU is higher;
NO net speed win or broader budget established. Keep V3 UNASSIGNED. Current recipes
new_island_crown_cards_v3.json, _native_v3.json, _runtime_v3.json. Raw aaa05-crown-cards-v003.
Card native meshSHA811a98d34ff9dd46af526a0c38cbbd563aaec70225a802a2087754d0ea96c353;
all native bindings restored to V2 and production map exact. No C++/Blueprint changes.
[Crown-card audit](../audits/new-island/2026-09-14-crown-cards/README.md) preserves177payloads
plusmanifest,71736861bytes;raw.zipSHA338d26433d87abba8371f065db926178006965c0029fc0d1702a032643cb7b67.
All33checkpoint source/native/archive/image files match working and staged Git/LFS bytes.
Source/native correspondence, actual views, original failures, corrected controls and owner
closures preserved. This is source/instrumentation PROGRESS, not a retained whole-island
visual improvement or NI-AAA completion.
Recipes crown_review_v3/runtime_v3 and new_island_hism_review.py own corrected control setup.
Evidence art-native/aaa05-crown-retained-*; startup aaa05-canopy-cost-v2-editor-1.
Retain original822placements and compact arch; do not expand heavy crowns without cost.

**Prior checkpoint ownership/storage:** no remaining prior Unreal/Blender/game owner.
Blender16540 closed with clean-source proof. Unreal8008/24236 each clean CLOSE + host exit;
owners-closed.json under D:/SeaplaneVR-Authoring/new-island/aaa04-coast-v25. Source massing-v025
and canopy-v013 use verified D-drive junctions alongside prior sources; preserve public
links and D targets. Current public launcher is still the old package. No current packaged/
played, PSVR2, stereo or GPU approval. Existing compiler/collision/CPU-access warnings remain.

[Offshore-depth audit](../audits/new-island/2026-09-14-offshore-depth/README.md) preserves
281payloads plusmanifest,174067080bytes;raw.zipSHA256
48acb7b392d5869979eb4c4063d1bf1e0fbbc02727bbc83b78d36dc0724ba0d5;124checkpointpins.
All124pinned files match working and staged Git/LFS bytes. Source/native/helpers/audit
form one scoped checkpoint. Preserve unrelated dirty files.
This is PROGRESS, not NI-AAA completion.

**Next art action / AAA-05:** prototype ONE fuller crown with cheaper middle/distantLODs
before rebuilding the five-variant family. Inspect reference4/5 wooded coverage, retained
natural CrownV2 source and family native comparisons. Current family is too sparse/bright
and costs~2.6ms extra aerial for67trees. Start a versioned source study of crown-volume
coverage and source-baked bough/cluster cards (or an equally justified efficient solution),
keeping root/original bounds, plausible leaf size, silhouette continuity and custom normals.
Do not merely enlarge existing distant leaves, add unchecked layers/alpha overdraw, or assume
lower triangles means faster GPU. Establish source appearance first, then native appearance
and measured totalGPU at matched useful near/aerial views. Keep the67-tree family/all822poses
as controls; broader rollout/retention requires genuine visual and cost improvement. Avoid
repeating unchanged12/67tree timings, blind all822 replacement, or restarting compact island/
arch construction. Corrected variable-slot/bounds/reload controls are ready for the next trial.

Keep remaining view-dependent water/MSAA bright lines and near-shore transitions recorded
for later water/lighting integration; do not reflatten the offshore bed or retain diagnostic
opacity1/MSAA1. Distinguish previously proven coarse-foliage shadow patches from water
transmission; no broad colour retune to hide them. Exterior geology, beach/jetty/camp,
integrated light, performance and current package/played review remain open.
Raw evidence D:/SeaplaneVR-Authoring/new-island/aaa04-coast-v25 and art-native/aaa04-coast-v25-*,
aaa04-water-coast-*, aaa04-water-edge-*; startup gates/new-island/aaa04-coast-v25-editor-[12].

**Prior V24/SurfaceV6 rollback:** commit1867a1f1; saved map
10ba88f85d6ff5ba7ecb0ed9a5b26444250a6f237c2560659a45874833b3e3db;
V24 sourcea75530eef6e82eec212253e3fa683d867c2db4ce57a3509230221df1b9fcac0a,
canopy-v0129b0038ebee6e724c3c073e642c89db810850354c89a5e6e4e715288f8e752305.
[Soffit-surface audit](../audits/new-island/2026-09-14-soffit-surface/README.md) preserves225
payloads plusmanifest,159360971bytes;raw.zipSHA256
2e50113522e69f6b59ba87a59945dc4bed4b686bb35d2c814b6310816f0a0d44;67pins verified.
SurfaceV6 uses bedded limestone colour/normal on downward rock; other34bindings preserve
originalSurfaceV3 outside mask. Fresh24976verified saved native/source/home. Motion59PNGs/
2640samples/41.52s restored clean; sparse mono, not played/stereo. Both prior editors closed.

**Prior V24/SurfaceV3 rollback:** commit1d7b4f0a, map
81664f16dce715cbf4e2841678beaad31a3ae332da46d47e726e9c4368919d8d.
[Arch-detail audit](../audits/new-island/2026-09-14-arch-detail/README.md) preserves V22/V23
rejections and retained V24 source:18closed solids,1351828triangles,arch229762triangles;
17other meshes,468shared endpoint vertices and triangles touching base<=4m exactV21.
Full16x8m triangle/box passage,153rays,9arch contacts,19depths and jetty hinge pass.
All822plants retain exact transforms; source root relief.599807739m<=.6m.
Native expectations17e468fb6a1a7bd3522f3b6c4522b9c4fb457cdd41d5227ac88a25b1aeefe0bc;
trace expectations3a21e1a1399624fc6f40c3ea8bd0b9026c6500e518a0dbad90173d482a38c3d7.
V22/V23 source trials remain rejected and were never imported; DO NOT IMPORT THEM.
Previous archive284payloads,189580833bytes,SHA
4dd7305b20eeae0698af9eeffe74d320ab35f482176f7323afab8fac3dc73ca7.

Prior retained V21 checkpoint64ea4c63 remains rollback: source56c144fc1403f2eff7d224dc89f173ed495d2d601dcf89e135fdd8152b680010,
canopy-v011bac61a227d244f34cf32f7dc77a3e2d435bd57c2e883eeeb5005b994ba747449,
map945bc4050f048257a60d2ee830c30d985f54187f59c34eecc897d6b34d0556e6.
[Natural-arch audit](../audits/new-island/2026-09-14-natural-arch/README.md) contains prior
V16..21 trials, native comparisons, restoration and377checkpoint pins;402payloads,
261927569bytes,SHA25684194b26921fa8c6edd5b59818ed5c42a6d3503ca1d765a4c6d90e339b72fdb1.

[Adjoining-geology audit](../audits/new-island/2026-09-14-adjoining-geology/README.md):
220payloads plus manifest,176187277bytes; raw.zip SHA256
ea735be222ba670699f1a59ca6415dc0ec5a9c1dd2faff75e27e00fccd03c171.
All payload hashes/CRC verified;109checkpoint files match the Git index. Source/native/
audit committed8107e3fb; preserve unrelated dirty work. This checkpoint is PROGRESS; full
NI-AAA goal remains active.

Historical V14 checkpoint committed1dff90c6 plus handoff4aa873c5. Source
cf4c9f7cd324c2b895c89599507543826b949bf4bb3f31b77682173b89d70041 and map
d2b1094c1317a63c29b12c58e79e49b40a30c1487fa2fa7dc48c7d08784dc926 are rollback.
[Hero-geology audit](../audits/new-island/2026-09-14-hero-geology/README.md) preserves
V12 rejected straight cuts, V13 rejected stretched forms and retained V14 main wall,
216payloads plus manifest,141071478bytes; SHA256
fbc6a2adf06cdc2012507cbb7ea24369b2a6906c93d7fa0ce9158a6b263d5fb5.
Prior material/canopy checkpoints below are historical; V21/canopy-v011 and map above
supersede their selected source and map hashes.

[Material-transition audit](../audits/new-island/2026-09-14-material-transitions/README.md):
255payloads plus manifest,140056350bytes; raw.zip SHA256
023527979b98f486bb3a6f152ff2120197073524eba5c415d6ec3590560b157a.
All payload hashes/CRC verified; exact current source/native assets pinned separately.
This checkpoint's assets, helpers, recipes and audit are committed together; preserve unrelated dirty work.

**Historical retained canopy baseline:** Twelve Crown V2 trees saved through canopy-v007; other810
plants unchanged. Source SHA256aeb0dcf95347fcd0f7af1a3e2784289b46be5ee956646d02707b846896ef14f5.
Canonical new_island_canopy_placement.CONFIG isnew_island_canopy_v7.json. Crown mesh bounds
include all4LODs, SHA25690e329f4bc029f53059ddb20a8332e679312559793216f0b753904122306858d.
V11 source SHA256f281475b1c448a501743a58739ecfd95944bf393e6ec4123978a4644696d4dce.
The retained-crown records below predate Surface_V3/Water_V4 and are historical evidence.

[Retained-crown audit](../audits/new-island/2026-09-14-retained-crown/README.md):411payloads
plus manifest,366708793bytes, raw.zip SHA256
d09680e9f12f8d7ae64b1052fb76672282bffe3beb87a739b8fe0f93f8659715.
All payload hashes/CRC verified. Source, native bounds correction, map, helpers and audit are committed in dba1a2d9
(following815951b9). Preserve unrelated dirty work.

Full-scene motion baseline-2 restored64frames/46.54250s, candidate-1 restored65/46.81562s.
All822 visible, zero hidden groups; roughly2fps editor camera captures, not gameplay/stereo
or shimmer acceptance. Failed baseline-1 camera optional-struct call restored clean.
Cost-close-1 and aerial-1 restored with separate STATUS inactive,6x240frames each.
Pair GPU deltas close+.14910/+.37375/+.18275ms, aerial+.25975/+.22110/+.13750ms;
candidate GPU medians7.328-8.262ms. Desktop D3D11 SM5 only, before the bounds-only correction.
Do not extrapolate this12-tree pilot to all822 trees or headset90Hz.

Pilot INSPECT-1 passed original822 roots. APPLY-1 failed material-count assumption then
restoration bounds exposed stale HISM spatial data; preserved failure. A same-transform
batch update refreshes native HISM bounds. APPLY-2 restored after strict float comparison;
CHECK restored-2 passed all822 with zero location change, quaternion2.22e-16 and scale
1.33e-15 round-trip differences. INSPECT-2 correctly rejected that known unsaved map.
APPLY-3 accepts only verified same-editor recovery and <1e-10 numerical round-trip error.
CHECK-1 then detected source far-LOD leaves a few centimetres beyond imported LOD0 bounds.
BOUNDS-1 saved measured native extensions and amended only source binding metadata (the
Blender bytes remain exact). CHECK-2 passes all822 bounds/spatial queries/roots.
SAVE-1 passes105terrain contacts,19depth controls,7route sweeps,16jetty contacts,69terrain
material bindings, water/reflection/depth,529home actor records and1697original packages.
Actual whole/entrance views inspected; compact260x254m bowl and real roofed arch intact.
Major reference gaps remain: repeated cliffs, vertical streaks, offshore seams, coarse
remaining canopy, plain jetty/beach and lighting. No AAA, played/package or final VR claim.

Historical prototype checkpoint below is superseded by the retained pilot above.

Crown V2 source crown-prototype-v002/DriftwoodCove_DenseCrown.blend SHA256
a93791d8b7a27574cb23a03e37a370948981e4ad23c1decf8d72640b1a210c71.
Parent Crown V1 e6517abd...; leaf outlines1.6x, all wood/branch geometry/UV/normals exact;
leaf normals/UV retained. Source checks and four FBXs/native LODs PASS full triangle,
position/UV/normal correspondence: zero position error, zero invalid normals, max normal
angle0.383626deg. Original LODs258676/130013/67088/29328triangles; cost unmeasured.
Native CrownPrototype_V2 has one mesh and three copied V5 materials; saved and compiled.
Configs new_island_crown_prototype_v2.json, _preview_v2.json, _export_v2.json,
_native_v2.json. New author helper author_new_island_crown_density.py; ART_CROWN2 dispatch.

Native isolated-1 under22412 restored four V1/V2 frames in78.86946s, close8m/distance65m.
Actual views show fuller natural foliage and reduced pale branch highlights. Twelve
trial instances,20 other groups hidden in both conditions; all822 original poses/bindings/
visibility and full scene/camera/throttle restored. Separate STATUS inactive. No retained
population change, native movement/cost, fresh-editor qualification, played/package or
AAA acceptance. Source/native controls: D:/SeaplaneVR-Authoring/new-island/
aaa05-crown-source-v002 and art-native/aaa05-crown-v2-*.

Fresh actual saved whole-island and entrance-taxi images were inspected after restoration.
Compact footprint about260x254m, enclosed lagoon and real roofed arch remain intact.
Production remains Water_V3/V11/Canopy_V2; map SHA256
4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965.
Repeated cliff bedding, crown/rock vertical streaks, offshore seams, coarse canopy, plain
jetty and lighting remain major reference gaps. No claim that the environment is AAA yet.

[Natural-crown audit](../audits/new-island/2026-09-14-natural-crown/README.md) contains71
payloads+manifest,42563482bytes, raw.zip SHA256
299d3625f1c5d790fde4a65235a1c04514a9b0f6c88e67a71a591b0999677c88.
All payload hashes/CRC verified. Archive pins sources/four new packages and fresh images.

V7 staggered sprays are source-only and UNSELECTED: smaller patches but artificial rounded
clumps remain. SHA256601e5d8623d2ed858bce418739b3f7209afecf72e4913862093dbf3ac81ada4a,
32/24/20/16 cards per lobe,28920/16357/11297/8965triangles. Exact nested card prefixes
across LODs; V5 wood/branches/fine leaves unchanged. No V7 export/native import.
Control D:/SeaplaneVR-Authoring/new-island/aaa05-leaf-clusters-v007. Actual V7 evidence
motivated returning to natural branching and fuller leaf coverage in Crown V2.

[Crown-shading audit](../audits/new-island/2026-09-14-crown-shading/README.md) retains
V5/V6 trials58payloads+manifest,15283366bytes, raw.zip SHA256
1c5af2ce40d0dd1da5962a4027908525f2cfa49dd5217c509f7e347e0e86996e.
V6 rejected before native import. No earlier prototype is assigned; earlier V4 checkpoint
3dde86d6 and V3 checkpoint72334277. Failure evidence is retained in linked audits.

**V5 near-leaf experiment completed:** halved individual near leaves0.14to0.07m with
lobe_boundary_margin_m0.07 to keep core radii fixed. Source leaf-clusters-v005/
DriftwoodCove_LeafClusters.blend SHA256
bc84be54a136b891a0507568952fa95856d6f85d63965c4d993fc7a13d493a2e.
Source and four native LODs pass full position/UV/normal checks. Core/wood/branch hashes
exact V3. Export-1; native LeafClusters_V5 one mesh/four copied V4 materials, V4 textures
reused. Configs new_island_leaf_clusters_v5.json, _preview_v5.json, _export_v5.json,
_native_v5.json. Source renders viewed. Native INSPECT/IMPORT and host normal checks pass
under20824; two-frame isolated V4/V5 close comparison restored29.43467s, STATUS inactive,
all822 original plants/scene restored. Actual comparison shows only small detail change;
large flat shading patches and rounded clumps remain, motivating V6 shared normals.
No rollout/cost/fresh-editor/motion/played/package or AAA claim. Saved production remains
Water_V3/V11/Canopy_V2.529home records/1697original package hashes/41island actors preserved.
ControlD:/SeaplaneVR-Authoring/new-island/aaa05-leaf-clusters-v005; native runs
art-native/aaa05-clusters-v5-*; editor gates/new-island/aaa05-clusters-v5-editor-1.
First editor launch hit owner guard immediately after Blender14516 stopped; a fresh
CIM/listener check found no live owner/ports and a new launch succeeded. No overlap occurred.

**Previous V4 leaf-scale experiment:** archived, useful finer atlas but
UNASSIGNED. [Leaf-scale audit](../audits/new-island/2026-09-14-leaf-scale/README.md).
Blender4508 and Unreal16408 clean closed; host exits verified. Unreal exceeded the first
10-second exit wait then exited normally. No editor/GPU owner, callback or unsaved work.

V4 atlas source leaf-clusters-v004/LeafClusterAtlasSource.blend SHA256
1da8ad9e0cba15089dccb8ed4bf577d01faacd9044fd398f1c9f7fb2df2b2196.
Albedo b60e026f36ca5a7687935a6534fcffa4c90d29c81d9c1e7b8a0ec9d721b8a15e;
normal81c702b5b4bfc2dff5bd8f885b939592a2df898221fd7042e1a03638d12ceb94.
6144donor leaves,0.06m nominal length,2048pixel maps; both maps inspected. Every tile edge
alpha0; projected opaque coverage about5percent lower due to shorter outer leaves.
Configs new_island_leaf_clusters_atlas_v4.json and new_island_leaf_clusters_native_v4.json.
Native LeafClusters_V4 is a copy of exact V3 geometry, four materials and two new textures.
No new FBX needed. All4native LOD position/UV/normal checks pass; maximum normal0.374863deg.

V3-versus-V4 isolated comparison-1 restored4frames/90.33481s; STATUS inactive. Same mesh,
tint, lighting, cameras,12trial instances;20other groups hidden in BOTH conditions. All822
original plants/bindings/visibility, camera/throttle and scene restored. Finer atlas is a
useful detail improvement, but near mesh leaves remain large and crown clumps rounded.
Far still looks similar; no motion/shimmer/LOD-transition claim. No final tree selection.
529home records/1697original package hashes/41owned island actors preserved; all7V3
package hashes and saved production map unchanged. Water_V3/V11/Canopy_V2 remain saved.

Audit raw.zip37payloads+manifest,12110636bytes,
SHA25614cd537311362f140941c4cff04a8f2d27fd6cd7674eb79dc582285c9c7bd62a;
every hash/CRC verified. ControlD:/SeaplaneVR-Authoring/new-island/aaa05-leaf-clusters-v004;
art-native/aaa05-clusters-v4-*; editor gates/new-island/aaa05-clusters-v4-editor-1.
V3 checkpoint committed72334277. No rollout,cost,fresh-editor,played/package or AAA claim.

V4 near-leaf refinement completed as V5 above; follow the current next action.

**Previous dense leaf-cluster V3 pilot:** archived, PROMISING BUT UNASSIGNED.
[Leaf-cluster audit](../audits/new-island/2026-09-14-leaf-clusters/README.md).
Blender26412 and Unreal6128 clean closed; host exits verified at that checkpoint.
Production stays Water_V3 / V11 / Canopy_V2; see live owner above.

Source leaf-clusters-v003/DriftwoodCove_LeafClusters.blend SHA256
fac0392608019399b65978e86c6aadda4c709b8d9a9354f25282de622124749c.
Configs new_island_leaf_clusters_v3.json, new_island_leaf_clusters_export_v3.json,
new_island_leaf_clusters_native.json; author_new_island_cluster_tree.py. Uses51 original
crown lobes, licensed donor leaves and four baked bouquets. V1 had unsupported clumps
and flat far-LOD planes. V2 adds supporting branches and denser far cards; its preview
failed because inherited object names received .001 suffixes. V3 preserves V2 geometry
and validates exact names after save/reopen. All earlier sources/failures retained.

Four LODs19128/9013/5585/4477 triangles fit original root/bounds. Export-1 and native
/Game/SeaplaneVR/Islands/Island02/LeafClusters_V3 pass full position/UV/normal checks:
zero position error, zero invalid normals, maximum native normal error0.374863degrees.
One mesh, four copied materials, two new baked textures saved; HISM/dither usage explicit,
no collision. Materials7-8samplers,1243-1314pixel instructions (not measured GPU cost).

Native compare-1 restored eight frames/133.50214s, twelve trial instances and810unchanged.
Its close view is obscured by neighbours. Isolated-1 hid20other groups in BOTH conditions,
restored four frames/48.65935s, all822poses/bindings/visibility, camera/throttle/scene.
Both STATUS inactive. Actual isolated views show clear detail/coverage improvement;
leaf pattern is too large and crown lobes too rounded/topiary-like. No final selection.
Verify-1 recompiled four prototypes and dirtied their packages, failing clean state.
Read-only verifier no longer recompiles. MATERIAL_SAVE save-1 explicitly saved exactly
those four inspected materials and passed clean-state/preservation checks. Failed receipt
retained. No production map write or source recipe change was required for that save.

529home records/1697original package hashes/41owned island actors preserved. No rollout,
cost, native motion, fresh-editor qualification, played/package or final AAA claim.
Audit raw.zip89payloads+manifest,36887599bytes,
SHA2566f0b8add88cf007f2086f9ca0eb3d352e6362325172ae70fc3c9b755d57f6838;
every payload hash and CRC verified. ControlD:/SeaplaneVR-Authoring/new-island/
aaa05-leaf-clusters-v001; renders-v003; art-native/aaa05-clusters-v3-*;
editor gates/new-island/aaa05-clusters-v3-editor-1.

The suggested V3 atlas leaf-scale experiment is now completed as V4 above. Continue the
current near-leaf refinement rather than repeating V3 source/native imports or captures.

**Previous fuller crown trial:** archived, technically verified but visually
UNSELECTED / UNASSIGNED. [Dense crown audit](../audits/new-island/2026-09-14-dense-crown/README.md).
Blender23540 and Unreal24344 clean closed; host exits verified at that checkpoint.
Saved production is still
Water_V3 / V11 / Canopy_V2: all 822 original plants and the compact island/lagoon/arch/jetty.

Crown source: crown-prototype-v001/DriftwoodCove_DenseCrown.blend, SHA256
e6517abd2827001f391e41fb12fb9829815ecac345c36152036611962aa5c15b. Four LODs retain
258676/130013/67088/29328 triangles, concave leaf outlines/UVs, transformed custom normals,
fixed roots and original broadleaf_a_00 bounds. No zero-area triangles or zero normals.
Export-2 and native CrownPrototype_V1 (one mesh, three copied materials) pass full
position/UV/normal correspondence: 0 cm position error, maximum normal error 0.38363°.
Source and shared assets unchanged. The source API/export failures and UV sorting-key
diagnosis are retained in the audit; no verification tolerance was relaxed.

Native full-scene A/B changed only 12 broadleaf instances (810 others unchanged), eight
frames / 114.23341 s, exact scene restoration. Both close views were obscured by neighbours;
a two-frame 27.51753 s isolated diagnostic temporarily hid/restored the other 20 canopy
groups in BOTH conditions. Its finer leaves and bark improve detail, but its open crown,
yellow-green colour and pale branches do not achieve the dense reference woodland.
All three comparisons restored 822 poses/bindings, visibility, scene, camera and throttle;
status calls confirm inactive. No rollout, cost, fresh-editor, played/package or AAA claim.
Preserved 529 home records, 1697 original package hashes and 41 owned island actors.

Evidence: docs/audits/new-island/2026-09-14-dense-crown/raw.zip, 76 payloads + manifest,
55048925 bytes, SHA256 65e1131a9f6432aae44777d19e3b00b5482644e3e68484d12b99d0dfa476544a.
All payload hashes and CRCs verified. Control D:/SeaplaneVR-Authoring/new-island/
aaa05-crown-source-v001; art-native/aaa05-crown-v1-*; gates/new-island/aaa05-crown-v1-editor-1.

**Prior fine-leaf trial:** [audit](../audits/new-island/2026-09-14-tree-prototype/README.md),
commit e4784605, remains UNASSIGNED / NOT QUALIFIED for appearance and zero normals.

V3 source tree-prototypes-v003/DriftwoodCove_TreePrototypes.blend,
SHA74b7b1fb0b24db6018c337c7dc6b3ee7cfd9330aad61f373f7dd19c216d3ee6f.
3variants x4LODs,44552/20876/8097/3380triangles. Root origins retained and everyLOD fits
its original all-LOD bounds. CC0 coastal-tree-v2 source and10textures unchanged. V1/V2
alternatives retained. Native TreePrototypes_V3 holds3meshes/3island-only material copies,
saved with ditheredLOD and explicit HISM usage; none assigned in the saved map.
Position/triangle/material/UV correspondence passes12LODs. Expanded normal audit FAILS:
348-408zero source corner normals,116-136zero native corners perLOD, large angle residuals
still require diagnosis. Updated verify_new_island_tree_prototypes.py writes
TREE_SOURCE_NATIVE_NORMALS_FAIL and exits1. Do not roll out or call this complete native
qualification. Earlier host pass covered positions/UVs, not this later normal check.

Native compare2 (aaa05-tree-v3-compare-2) completed8frames/94.043seconds and restored
all219temporary tree poses/bindings plus complete observed scene, camera, throttle and
clean state under the existing scene contract. Actual close/aerial/lagoon comparisons
show better trunk/leaf structure but pale sparse crowns and gaps in the dense wooded rim.
Candidate is visually unqualified as well; no population cost trial or package justified.
The other603trees stayed original during the comparison; current822all original again.
529home records/1697protected package hashes remain intact. Python compile passes;
no C++/Blueprint source changed. No fresh-editor prototype approval or AAA acceptance.

Compare1 is invalid after its first A/B: reflected override-material-array edits
reinstanced Blueprint components, leaving stale handles and candidate trees in later
baseline labels. Recovery saved only3new materials (automatic HISM usage) and reloaded
the unchanged saved map. Restore-verify-1 passed; the sole raw snapshot difference was
the native address in DirectionalLight's identical white Color struct. Existing contract
normalization/tolerance retained. Corrected comparison uses direct SetMaterial calls,
retains4original override slots, and checks live bindings after each switch. All failed
receipts retained. No remaining unsaved preview state or production map write.

Evidence: docs/audits/new-island/2026-09-14-tree-prototype/raw.zip,100payloads+manifest,
59043201bytes,SHA2d63706cc995a9db4fc34b7e84dca8891e93188513ef6b466d16fcfce75ea16a.
Every payload hash/ZIP CRC verified. Archive pins3sourceBlends/6prototype native packages.
ControlD:/SeaplaneVR-Authoring/new-island/aaa05-tree-prototype-v001; source renders-v003;
Unreal runs art-native/aaa05-tree-v3-*; editor gates/new-island/aaa05-tree-v3-editor-1.

**Continuation after source previews:** qualify connected leaf coverage and near/far
detail within the original root/route bounds. Inspect source silhouettes/LODs before
native import; then full-scene and moving comparisons before any
rollout. The 29328-triangle far crown is unqualified. Do not repeat previous imports,
camera tests or full-population timing unchanged. Do not rerun historical home builders
or the rejected eight-triangle whole-tree impostor; shared assets stay unchanged.
**Current saved checkpoint:** AAA-04 Water_V3 revision3 SAVED AND FRESH-REOPEN VERIFIED.
[Water optics audit](../audits/new-island/2026-09-14-water-optics/README.md).
MapSHA4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965.
CANOPY_SAVE passed1872; fresh CANOPY_AUDIT audit2 passed19592 with the exact map and
registry hashes. Both editors clean closed and host exits verified. No Blender/Unreal
owner, active motion/cost callback or outstanding MCP. Evidence archive495payloads plus
manifest,446400148bytes,SHAf8ad53d60cd391e913114b72ba0a6a3f31206ffcb6422f149bcc5266ddacd71a;
every member hash and ZIP CRC verified. Versioned checkpoint and rollback are archived.

V2 adds a1024 linearR8 optical-depth atlas from all18exact V11/native expectation arrays.
Eight in-bounds native controls differ by at most0.07202m after filtering/encoding.
AtlasSHA91d246b716dfda1c53679a225d96c875dc3932b0d3a23eb839a51ee329991eb7.
Three atlas nodes and three optical input links; original home branch retained.
Depth-only image improvement was subtle. V3 adds two bounded colour/transmission nodes
and three downstream links. Original waves,foam,normals,refraction,ambient scattering,
physicalZ0,geometry and static capture remain unchanged. No C++/Blueprint changes.
FinalV3graphd9bbbca00e3f1cbef89ebda4771faa504a52b2f557c622ddbdff86ebc271b353,
13samplers/2864pixelinstructions, zero water compile errors. Recipes new_island_water.json,
new_island_water_depth.json,new_island_water_optics.json; both active recipes marked
SAVED_REOPEN_VERIFIED. Atlas source water-depth-v001; native Water_V2+Water_V3.

Visual decisions: full-strength teal was too saturated at water level; revision2 uses
0.55colour strength,40mtransmission absorption and45mcolour absorption. Motion1 exposed
an offshore seabed polygon edge. Revision3 confines the optical change within a smooth
ellipse about local[0,161.16]m, radii95/105m, normalized-radius fade0.7–1.15. The exposed
polygon patch is absent in the matched motion2 starting view. Inner,arch,overhead,jetty
and repeated home-water views were inspected. Clearer teal water is a useful improvement;
coarse leaf shadows, flat-looking light/reflections, broad cliff bands, some regular
arch relief, thin offshore mesh seams, uniform shore joins and plain jetty remain.
The cosy260.37x253.98m island, enclosed lagoon, true rock arch and actual aircraft/jetty
size are retained. No complete AAA appearance approval or current package is claimed.

Same41ownedactors,529home records/1697protected package bytes,69surface overrides,
822plants/roots,105cliffcontacts,19depths,7route/arch/turn sweeps and16jetty contacts.
Root maxerror0.005566cm; cliffmax0.00046644cm. Static capture registry hash remains
cfecb31c88152fe68bf6eb2ef3d040624c33bbd7704b54b5a3ff298ea5f3ce2b.
Fresh audit1 failed a root trace without detailed hit output. Added diagnostic output
(canopy-ground-failure.json) without changing queries or2cmtolerance. Audit2 passed with
no intervening geometry/collision/pose/package changes. First failure's cause is not
established; retain the failed receipt and use the diagnostic if it recurs. Do not
claim an invented repair or automatically ignore future startup trace failures.

Motion2 produced60native sparse camera frames,41.257s finite run, clean restoration;
000/015/030/059 reviewed. This is camera inspection, not piloted aircraft/stereo footage.
Revision2motion1 also60frames/restored; its visual defect justified region refinement.
Baseline2 has46frames; old readback failure compared fullobjectpath to packagepath;
helper now uses full paths. Separate WATER_STATUS confirmed restoration. Baseline1
required CaptureViewport's explicit camera despite optional schema; fixed. All failed
receipts retained. Temporary no-shadow diagnostic identified cliff/foliage shadow patches.
No-reflection CVar had little effect but does not prove no forward-capture contribution.
Both diagnostics restored Cvars/camera; neither changes the final scene.

Selected revision cost2: six240frame runs,230analysed each, candidate versus Water_V1
with identical capture/scene. PairedGPU medians+0.01075/-0.02355/+0.03835ms; candidate
whole-view8.07000/7.97075/8.05325ms. MonoRTX3070D3D11SM5 only, notVR/native90 or complete
capture-system cost. Cost1 is earlier revision2. Both cost tasks restored cleanly.
Existing engine CustomDepthWorldUnits debug-shader error remains separate from water.

Rollback: V1map/config in art-native/aaa04-water-v2-depth-preview-1; V3full-strength
parent/config in aaa04-water-v3-optics-refine-1; revision2 in optics-region-1. Final
revision3 packages/configs and exact evidence are under the linked audit. Keep the
original water packages and static capture; do not repeat completed PREPARE/PREVIEW.

**Previous water checkpoint:** AAA-04 Water_V1 local reflections SAVED AND FRESH-REOPEN VERIFIED.
[Water checkpoint](../audits/new-island/2026-09-14-water-reflections/README.md).
MapSHAabf82f2e0b30e576b1c8d069224f84a214dcc1cb29d9553d4073c565cf0657e3.
CANOPY_SAVE passed15376; fresh CANOPY_AUDIT passed22064 with exact map/registry hashes,
69materials,822plants,105contacts,19depths,7sweeps and16jettycontacts. Both editors clean
closed and host exits verified. No Blender/Unreal owner, active cost task or pending MCP.

Water_V1 duplicates the inspected original shader graph/parameters, enables HQ forward
reflection blending and adds one static150m-radius capture at island-local[0,161.16,6]m.
Config new_island_water.json stage SAVED_REOPEN_VERIFIED; helper new_island_water_native.py.
Reflection registry explicitly built/saved:1574191bytes,
SHAcfecb31c88152fe68bf6eb2ef3d040624c33bbd7704b54b5a3ff298ea5f3ce2b.
529home records remain protected with only the declared shared GEN_Sea slot0 substitution;
its graph/settings/parameters and capture are validated before comparing the original slot
identity. Every other home property and1697original package hashes remain exact. Original
water/WPO/physical Z0 remain intact. Exactly41owned actors=18terrain+1jetty+21canopy+1capture.

Actual inner/jetty/overhead/entrance/passage and repeated home-pier views inspected.
Reduced pale sky wash persists after reopening; home water remains consistent. The arch
view still shows a conspicuous colour/reflection transition and stepped dark patches;
bright turquoise shallows, shore joins and integrated lighting need further refinement.
The existing stable depth atlas covers home only; new island still uses fallback ray depth.
Do not claim the current images are moving taxi or final AAA acceptance.

Six native shader A/B runs (240frames each,230analysed) restore all scene/settings/bytes.
Paired GPU differences+0.00695/+0.07190/-0.00695ms; candidate whole-view medians
8.08445/8.09325/8.06345ms, RTX3070D3D11SM5mono. Same capture present in both conditions;
this isolates shader substitution, not total capture-system cost or stereo/native90.
Water material compiled with zero errors (12samplers/2811pixelinstructions). Existing
engine CustomDepthWorldUnits debug-shader error remains in logs. Python private registry
GUID unavailable; asset/hash and reopened pixels verify persistence, not private-data access.
Evidence106payloads+manifest,29566600bytes ZIP,
SHA89114ea70cd24d102998921e6a8a547db0e62884102ca05e8115d53cb1b52ea2; allhashes/CRCs pass.
Pre-water rollback map6c139c93... retained in aaa04-water-v1-preview-1 and the ZIP.

**Previous terrain checkpoint:** V11 inner-cliff relief + compact V8 shore/arch + canopy-v006 source
are saved in Unreal. Combined ART_CANOPY_SAVE passed editor16892. Map SHA256
6c139c93ab8c1c66664a93f919510d5e68d27eb8db8ffa5f423ee930cf00f574.
[Inner-cliff checkpoint](../audits/new-island/2026-09-14-inner-cliff/README.md).
Fresh-editor ART_CANOPY_AUDIT passed14624 with the exact saved map hash. All822plants,
69materials,105contacts,19depths,7sweeps,16jettycontacts and529home/1697package checks persist.
Editor14624 clean closed with host exit verified before the current water editor above.
Blender24384 and editor16892 were clean inspected/closed and host exits verified.

V11 retains the smaller260.37x253.98m island, enclosed lagoon and real roofed arch,
about28m nominal width/22m height, with the unchanged aircraft and floating jetty sizes.
18 manifold source meshes/1162608triangles. Source SHA256
f281475b1c448a501743a58739ecfd95944bf393e6ec4123978a4644696d4dce. Source audit passes:
174640changed inner vertices, maximum3.00001m; protected shore/bed/arch/exterior/ridge
positions exactV8;15clear arch rays,9archcontacts,19depths,822root supports and hinge.
Measured CC0 coastal_cliff_04 field:196608/196608 actual LOD1 front-face hits in
cliff-scan-v001/coastal-erosion.npz, SHA256
7cec8eadc54088010b04145d1512f804aa16b982b27dc97c3e8b278e23b4f283.

Canopy-v006 is the complete reprojected Blender source, not an extra plant population.
SHA256 db1123fc9b14d9cea474099663c11c56f3ec92cc744d090bce2827eb37255624; all822poses
unchanged, root reprojection error at most0.0000495911m. Native21Canopy_V2HISM actors,
materials, poses, all-LOD bounds and spatial-query inventory retained. Current recipe
new_island_canopy_v6.json; new_island_canopy_placement.py CONFIG points there.
Pipeline candidate=new_island_massing_v11.json, previous=V8; lagoon config alsoV11.
Native terrain folder/tag Massing_V11 / island_02:massing_v11. Surface_V2 and Lagoon_V1
materials retained. Terrain checkpoint had40owned actors; Water_V1 adds the41st capture.

Native import passes18meshes with zero coordinate error. First replacement contact check
failed on one occluded triangle centroid: an actual source ledge is12.38425cm nearer along
the same40cmtrace. Source triangle intersection reproduced the native contact; no geometry
correction was needed. prepare_new_island_cliff_contacts.py records actual first hits for
all96 original cliff segments. Native verification checks source hashes, exact original
endpoints and the existing2cm tolerance. No probe moved or threshold loosened. The failed
receipt is retained; MASSING_CHECK check-2 and CANOPY_SAVE then passed105contacts with
maximum0.00046644cmerror,19depths(min7.5854m),7clear landing/taxi/arch/return/turning sweeps,
16jettycontacts,822root controls(max0.005566cm) and all529home/1697package preservation.
69terrain material overrides retained. Native trace expectation SHA256
9ad77d61aaf5aff1bf3dadba151d4f504ee377e3444a6b2fcf5c15e7ec5df57b. This derivative-check
hash is runtime metadata; the saved Blender authoring config and geometry remain unchanged.
Native vertex expectations SHA2562b829200d986c1968fa19c9c755b6758321f56c6932e463a7a234b042960cbb5.

Four actual native views inspected: inner wall, overhead lagoon, entrance taxi and
float-height jetty (art-native/aaa03-cliff-v11-inner-1,overhead-1,arch-1,jetty-1).
Ledges and large fractures read more clearly than V8. V11 is a useful art intermediate.
Broad bands, some smooth upper-wall transitions, soft/regular arch relief, coarse canopy
leaves, strong pale sky reflection, uniform shore joins and plain jetty surfaces remain.
V9 analytic beds were rejected for repeated masonry; V10 measured erosion had oversized
continuous bands. Both are parked source comparisons, never imported. V11 starts directly
fromV8, uses the verified V9 source loader only, and changes the scan mapping/row bias.
No final AAA appearance approval, played arrival, motion/VR/performance or package is claimed.

Evidence ZIP151files plus hash manifest,29275728bytes; SHA256
df744ee63fe7771d56e7becc00c4b05637293665f64028eea713df1347777ad1. All hashes/CRCs verified.

**Exact next action:** continue AAA-05/AAA-07 from saved Water_V3 revision3. Inspect the
existing Canopy_V2 prototypes/source against the compact references, especially the
coarse leaf silhouettes and hard patches cast onto lagoon water. Refine a small versioned
prototype comparison through Blender/native views before replacing the822plant population.
Keep root placements, protected aircraft/arch/jetty envelopes and the home island intact.
Then integrate shadow/reflection response and shore/jetty detail. Do not keep adjusting
water colour to compensate for coarse foliage shadows, repeat unchanged geometry audits,
or restart old pilot tuning. Beach/camp, detailed barrel/plank finish, final integrated
lighting, moving/played/VR evidence and verified current playable package remain.

**Immediate rollback:** V8 map SHA25654e14748f46025ea89e868d0a76d0d88181caa04efa34280a4a1ec3430d2d99d,
copy/bindings in art-native/aaa03-cliff-v11-replace-1. V8 source SHA256
9e5a18d28c3efc4643ecf85b37db2821614b9d753f3554f916114520dddd09db, canopy-v003SHA
b5d166bf65f9a8b360dc25f11373bc2aa403875680347a8d492b782cf1f2ba1e.
[Compact-shore audit](../audits/new-island/2026-09-14-compact-shore/README.md), commitb5f2c90f,
archiveSHA1f52005b8de0f6be36466bc8a3ef6736611c3cb013bb272ebb30a68151ab4550.

**Historical canopy V2 checkpoint (current source projection is v003 above):** Native preflight-2, placement and
CANOPY_SAVE passed9788:822poses/ground controls max0.005567cm,21HISM groups,4copied materials,
all-LOD component bounds and spatial-query inventory. Saved mapSHA
3617af8ff316a6863384bfc2af4c40734c2c5679088a648c5a236eb7c5388361. All69surface/shore
overrides,105cliff/arch contacts,19depths,7route/turn sweeps,16jetty contacts and529home/
1697package checks retained. Exact40owned actors=18terrain+1jetty+21canopy.
Whole/overhead/entrance native views inspected; wooded silhouette improves enclosure but
coarse leaf clusters, exposed soil gaps, thin uniform beach and dark lagoon centre remain.
The existing C++ home
foliage audit is restricted to frozen home actor tags/counts and must NOT be used by changing
tags or relaxing those checks. Preflight-1 found NumBuiltInstances is not exposed to Python;
no mutation happened. Native public bounds/spatial queries passed preflight-2 (274/274 on an
existing component). Island verification checks each pose/ground/material and all-LOD
aggregate bounds/spatial inventory using the safe populate_hism function. Internal tree
build counters are not claimed; actual moving/LOD/performance checks remain.
Blender17040 clean saved source after four Workbench previews; whole/entrance inspected.
author_new_island_canopy_v2.py passed with822plants (233large/589small),21prototypes;
sourceSHA16cd96b5eb53f85515b22d630afa93453301509340272486fd847eb8b9629039.
request/result aaa05-canopy-v2-author in D evidence root. Recipe new_island_canopy_v2.json,
terrain V7, source canopy-v002,21measured prototypes. XYsampling centredY161.16, radius150m,
6.5–12m trees and2.2–4.5m small trees, dense varied placement with protected taxi/turn/jetty
volumes. Saved/fresh pose readback passed. Composition has wooded rim and ledge growth but
prototype leaf clusters look coarse; native composition/material review and later tree quality
work remain. V1 remains parked; only V2 is placed.
Pipeline candidate=new_island_massing_v7.json, previous=V5; lagoon config also V7. Source
MASSING_SOURCE_PASS: massing-v007/DriftwoodCove_Massing.blend SHA
17c7613e9e135454d7c24a13c0d43324f20b3f6ac072958e6c57fef88a05d867,18manifold meshes,
1162608triangles. Actual dry footprint260.3685x253.9766m, maximumheight79.3m. XY0.32 about
hingeY237; height0.42 aboveZ2.4; underwater depth retained. Arch has substantial joined
shoulders, fractured loft and an asymmetric cut-through passage about28mwide/22mhigh.
COMPACT_SOURCE_AUDIT_PASS:15clear passage rays,9actual roof/side contacts,19depth controls,
464exact shoulder seam controls and all17terrain arrays match declared transform. Hinge
groundZ0.910503m unchanged. Seven Blender Workbench views rendered; whole/entrance/offshore
inspected. Source composition only; foliage/beach/surface refinement remains. V6 was saved
as an earlier smooth-arch shape probe, never imported; V7 breaks up that rounded shape.
new_island_native/art_native/lagoon_native now validate exact18terrain+1jetty inventory,
declared arch addition, inherited material roles,105cliff/arch contacts and an extra16x8m
clearance sweeps. New compact cameras retain old layout views in JSON. Native import/replace
and LAGOON_SAVE passed16524:105contacts max0.002679cm,19depths,7clear landing/taxi/arch/return/
60mturning-volume sweeps. Exact18terrain+1jetty; all529home records/1697non-map packages intact.
34SurfaceV2+35LagoonV1 overrides retained. Jetty16contacts pass, hinge10.9496cmaboveground,
nearest barrel649.09cmaboveseabed. MapSHA2e59fcec7e885e1525812aa5e46e6a2eceee8096870aa7d7b526fe66390283a9.
Native whole/overhead/entrance/inner/jetty reviewed. Enclosed compact layout reads; bare rim,
uniform beach strip, dark centre/abrupt water colour boundaries and rock repetition remain.
These static checks are not played/moving approval. [Compact checkpoint](../audits/new-island/2026-09-13-compact-arch/README.md).
Fresh combined audit PASS20296 retained exact map hash,69material overrides and all geometry,
route/turn/jetty/home checks. Archive107files SHAac1a753a3435177611f0b1c8ee239ea192727cacb3f828ccf3736b75683533a7.
Compact source/native/reference checkpoint committed144c5109. Fresh CANOPY_AUDIT PASS9428
retained mapSHA3617af8ff316a6863384bfc2af4c40734c2c5679088a648c5a236eb7c5388361 and
all canopy/terrain/material/contact/route/home checks. [Wooded-rim checkpoint](../audits/new-island/2026-09-14-wooded-rim/README.md).
Canopy evidence archive: 74 files plus hash manifest, 15,664,844 bytes; SHA256
3494db7ec91210053a2ff0ba228ad519b4fbcfa0c7449037778d8c4171bc5fe8. All member hashes/CRCs verified.
Preserve the 17 retained terrain actor identities, added arch, jetty dimensions/anchor and
all home records. Canopy V2 is already reprojected and placed; continue integrated quality
from the exact next action above.

**Historical AAA-05 preparation (superseded by the saved V2 checkpoint above):** develop the dense varied wooded rim, retaining exposed rock
openings and broken canopy heights/edges. Refs4/7 reinspected; photos2/5/6 also guide rim and
ledge growth. Native read-only aaa05-canopy-inspect-1 PASS3416 inspected70existingHISM
prototypes/92groups/28057instances, including21CanopyNormals_V1 broadleaf/small-tree variants
with4LODs and one PineMaterial_B. Exact meshes/bounds/LODs/material overrides in that receipt;
inspect their actual visual suitability and source provenance before reuse. Older pine
primitives have off-centre pivots and are not the default. Do not run home foliage builders.
Use Blender MCP for a deterministic, versioned terrain-supported placement/source plan,
then island-only native instances. Keep all-LOD bounds out of flight/taxi/jetty envelopes.
Before adding canopy actors, extend the exact destination inventory check to validate the
declared canopy plan plus the verified18terrain+1jetty; do not broadly relax actor checks.
Review native whole-island, overhead and waterline views, then motion/LOD/cost evidence.
Lagoon V1 removes the milk-grey floor; V5 broadens turquoise by the jetty and removes the
old circular floor boundary across the mouth. Thin shore-end edges, shallow stones and
natural breakup, an even pale beach strip and plain jetty remain. Shared water and home
are unchanged. V4 dry geology/Surface V2 remain: some rock looks soft, the broad horseshoe
and bare speckled brown ridge need integrated judgment with canopy. Do not restart an
isolated cliff/tint campaign or old pilot loop before addressing the missing wooded rim.
Full close detail, moving/performance/package and user visual refinement remain.
[Lagoon checkpoint](../audits/new-island/2026-09-13-lagoon/README.md).

| Stage | Work | Status |
|---|---|---|
| AAA-01 | Fresh visual baseline, reference comparisons, art brief and protected envelopes | BASELINE ESTABLISHED |
| AAA-02 | Limestone landforms, recessed lagoon, headlands and high point | COMPACT V8 + ARCH SAVED; REFINEMENT OPEN |
| AAA-03 | Geological structure, fractured surfaces, weathering and contact | V11 FRACTURED INNER WALL + SURFACE V2 SAVED; REFINEMENT OPEN |
| AAA-04 | Clear turquoise lagoon, seabed, shoreline and water integration | WATER_V1 LOCAL REFLECTIONS FRESH VERIFIED; ARCH TRANSITION/SHALLOWS OPEN |
| AAA-05 | Dense varied wooded rim and vegetation transitions | V006 SOURCE REPROJECTION + 822 NATIVE PLANTS FRESH VERIFIED; DETAIL OPEN |
| AAA-06 | Beach, weathered barrel jetty and restrained camp detail | V8 BROADER BEACH SAVED; CLOSE DETAIL AND CAMP OPEN |
| AAA-07 | Lighting, atmosphere and integrated moving visual review | TODO |
| AAA-08 | Optimization, regressions, fresh save/package and user refinement | TODO |

**Ownership:** root / thread01a099e6-8286-7080-9e11-e1a188f77df7. No active Blender/Unreal
owner, pending MCP or PIE/input operation. Blender24384 and editors16892/14624 clean
source/map states inspected and host exits verified.
Historical owners19296,23800,26308,17040,9788,9428,2868,16524,20296,3416,19616,21852,
18560,19988,12072,18800 were closed and their exits verified at prior checkpoints.
All receipts are under D:/SeaplaneVR-Authoring/new-island; inspect live processes before
any launch. Never overlap Unreal MCP operations or Blender/Unreal GPU owners.

**Previous V5 source:** massing-v005/DriftwoodCove_Massing.blend SHA256
`3d6ea2e59ea071ecfbbece08fdec498161ea005a080564716b6bae1d6ec294b6`,1122066triangles,
17manifold meshes. Config new_island_massing_v5.json; native Massing_V5, actor tag
island_02:massing_v5. Geometry V5 delegates dry CC0 cliff_side geology to V4. Joined5-ring
lagoon bed and6.8mbeach shelf; first submerged shore row changed, other3shore rows retained.
2320source seam controls and zero changed dry vertices>=3.5m; source/native route depth PASS.
V4 sourceSHA36b50f625dea5bdc51bd977fb3d82df5291506e356a0b4b0aa00c7f211d8efc9 retained.
V3 source was rejected for jagged relief/corrugated crown; never imported.

**Previous V5 saved art intermediate / rollback:** map SHA256
`1590caecfcbcaacc2cdf0631816d36e08926643af08a0ee0c068436f477dc7b7`,17 Massing_V5 terrain
bindings plus unchanged jetty (18actors),32Surface_V2 overrides plus33Lagoon_V1 sand/seabed
overrides. Native vertex error0;96cliff contacts max0.004448633cm,23depth samples and
4route sweeps PASS. Jetty hinge10.9498cm above ground, closest barrel70.8033cm above seabed;
16jetty contacts PASS. All529home actor records/1697non-map package bytes unchanged.
Editor19616 receipts aaa04-shelf-import-1/replace-1/save-1. Fresh combined audit PASS3416 at
art-native/aaa04-shelf-fresh-audit-1: same mapSHA,65overrides and every protection/contact
check retained. Native V5 overhead/jetty/taxi views inspected. Surface stats1813/1995
instructions,9/12samplers are not frame timings.
Known engine CustomDepthWorldUnits/SM5 debug-shader X8000 errors remain; no island material
compile failure reported. Dense rock still needs LOD/performance/moving review.

**Art rollback:** V4+Surface_V2+Lagoon_V1 mapSHAcddb64aa501260ec2cefe95a73766533d663d89274e57898b62197e4df95b56d,
copy/bindings in aaa04-shelf-replace-1. V4+Surface_V2 mapSHAce6836d692d6874fa5b30462e1ff8c84f0b419748a9b025f77e18bd949e38a83.
V4 before Surface_V2 mapSHA8308211d8941e20abb4278f9a37d763f5ee82b06eaebe290d02b58dce21e4c82.
V2+Surface_V1 mapSHAa1a8f5f304aa504ffce4f048e6f45561168fc9c63b39067c316d6f71cefeb170,
copy and actor bindings in aaa03-geology4-replace-1. V2 source SHA8a599c4ea098eea7d3989ef2d4b3afe0a2b3ab55c3210aef08524237fc474779,
126272triangles; fresh combined audit23004PASS. V2 before surface mapSHA f8c551f80f0ffd33a4463bae638929629dad27a5f1924f6a3b613d29feff0583;
V1 saved mapSHA666859bc62748a113254d50d35e5e9fda942a2a4bb0eba30588b3e505799868c, fresh16948PASS.
V1 source e2bb65cb27b3428bc4448a1c85e1287ee562b5bf8cd46c3434ec59de0141d473/64064triangles.
Before-map copies in art-native/aaa02-replace-1 (accepted foundation) and aaa02-v2-replace-1 (V1).
That historical pipeline selected V7/V5. Current pipeline is V8 candidate/V7 previous,
saved and fresh verified. Do not repeat REPLACE on the accepted current map.

**Saved foundation:** `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`, map SHA256
`692a277c310ba06ed732df2c846cc74e3c15842b694c772402b5abb0b83f7308`.
18 destination actors; all529 protected home actor records and1697 non-map home packages
unchanged in fresh editor20048 audit. Jetty map first fresh reopen PASS; exact source/native
vertices, static contact, hinge ground support and seabed clearance retained.

- Terrain source: `artifacts/islands/island_02/v001/DriftwoodCove_Blockout.blend`, SHA256
  `7ed64d5d0fa41a2098171c94d955d3f05226b0c16c93045a304dcc93b54415f3`.
  17meshes/9280triangles; native namespace `/Game/SeaplaneVR/Islands/Island02/Blockout_V1`.
  World[234000,312000,0]cm, yaw-36.86989764584402; config `scripts/game/new_island.json`.
- Jetty source: `artifacts/islands/island_02/jetty-v001/DriftwoodCove_BarrelJetty.blend`, SHA256
  `6ba19a852c64348391db020c2e2a40b776783d51ca4457941c12461d9267d45b`.
  24lashed drums,26m x2.4m deck,45cm freeboard,11m shore link. Two meshes/54444triangles,
  native `/Game/SeaplaneVR/Islands/Island02/Jetty_V1`,14assets. One SeaplaneFloatingJetty_0
  actor, tag island_02:jetty_v1, anchor[246780,329040,0]cm. Separate wood instance; home
  materials unchanged. Config `scripts/game/new_island_jetty.json` preserves source design.
- Runtime anchored shared-water sampling with small bob/roll and moving collision;
  fixed shore hinge with linked ramp. Build PASS; FloatingJettyPose focused test PASS,
  zero errors/warnings. Native source vertex error0cm,16static contact controls PASS,
  hinge10.9498cm above ground with beam support, nearest drum70.8033cm above seabed.
- Motion2 PASS:65samples/13.19079s, height range4.98387cm, native contacts and endpoints
  coherent. Exact executed operation/provenance retained in jetty-native/island02-jetty-motion-2.
  Three source and three native jetty views inspected. Pale regular planks/faceted drums
  need the new art pass; no AAA art acceptance inferred.

**Construction review outcomes retained, not the active queue:** OUTBOUND1 PASS59.66764s,
OUTBOUND2 PASS59.61992s airborne, using normal-input desktop review pilot. OUTBOUND2
takeoff424m, touchdown35.89m/s, rollout290m; last dry descent-2.62m/s. TAXI_IN2 PASS with
the STOP age bug fixed, upright/engine off/<0.5m/s inside the lagoon. TAXI_BERTH_LEFT1
STOP_PASS, last sampled local[-6.486,199.683]m and final speed<0.5; this is a controlled
stop, not a demonstrated ten-second0.5–2m float/fender berth. The user changed priority
before that test. Third flight, return, both-side berth, final package and new headset
measurements are not claimed. Raw results/executing scripts in new-island/flight/island02-*
under D:/SeaplaneVR-Authoring. Read-only geometry tools inspected38aircraft convex hulls;
new berth probe is preparation only, not a passed near-berth gate.

**Delivery/rollback:** public launchers retain
`D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows`; new-island package=NONE.
Original map rollback in D:/SeaplaneVR-Authoring/new-island/rollback. Shared sea plane
Z=0, extent+/-10km; runtime currently flat-water service. Do not duplicate global providers
or replace home lighting/water for the new lagoon without regression evidence.

**Git/work preservation:** commits29d79b6a(blockout),6a082f37(first flight/placement2),
b245c652(jetty foundation/runtime/test, AAA baseline, V1/V2 source/assets and saved V1 map).
adc6017b savedV4/SurfaceV2/geology evidence. Current checkpoint addsV5/LagoonV1/fresh evidence.
Existing flight review changes
remain preserved separately. Do not stage/revert the
pre-existing continuous_cliff_native.json, lagoon_flight_review.py, verify_eastern_cliff_native.py,
Unreal FileOpenOrder logs, or unrelated untracked art. Current task owns new_island* files,
jetty source/native folder, new Environment C++ actor/pose/test, map addition and these docs.

Historical construction details/failed attempts:
[handoff snapshot](../audits/new-island/2026-09-13-aaa-goal/construction-handoff.md),
[blockout audit](../audits/new-island/2026-09-13-blockout/README.md),
[first-flight audit](../audits/new-island/2026-09-13-first-flight/README.md).
Update this one block after meaningful work and before compaction; retain stage, next action,
process ownership, revisions, evidence, visual defects and user decisions. Do not restart
construction or substitute old home-cliff queues for NI-AAA.
<!-- /NEW-ISLAND-STATE -->

---

**Current playable berth and ripples - 2026-09-13:** Source2892d09f built lagoon-ripples1-1 in223.38s/native0; strict current source/cook/stage/archive PASS51files/2522144592bytes/1595cooked packages. Both main/playtest launchers select D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows, DryRunPASS density0.7/MSAA4. All1698native packages match fresh21384; packaged22272exit0, one player/aircraft and valid initialBOARD; actual diagnostic image inspected, controls executable unchanged. Actual editor beach-pier-board-seat-ramp90-ramp0-exit-pier-beach passed with the25cm berth correction, no collision/control bypass. Shorter crossing ripple revision saved/fresh checked; all4fresh views inspected, zero unbuilt interactions. All authoring/game/build processes closed/GPU free. Current exact native baseline lagoonripple1-fresh-close-1. Next actual departure/return and remaining shallow contacts, preserving accepted cliffs and cosy lagoon. FullAAA active; physicalPSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-13-berth-ripples.

**Current saved berth and ripple revision - 2026-09-13:** Single aircraft berth moved25cm outward; actual beach-pier-board-seat-ramp90-ramp0-exit-pier-beach sequence passes with native collisions and controls intact. Previous actual fuselage intersection retained as failed evidence. LagoonRippleBalance_V1 uses shorter crossing wavelets and0.55 legacy normal gain; first0.2 smooth trial rejected. All4selected/all4fresh views and4of46 sparse motion samples inspected. Paired mono costs show no consistent added cost, no headset timing claim. Saved21256/fresh21384 exact1698packages, mapbe8e8b16519da5442f0d08674408e2308ef4de6a196e8f5b326496cfdce2daf8, clean/zero unbuilt interactions. Editors closed/GPU free after fresh close. Both launchers remain beach-shallows1-1 pending package. Next package this combined correction and verify launchers, then continue actual departure/return and environmental contact review. FullAAA remains active; cliffs accepted; physicalPSVR2 user-reported complete. Current native baseline lagoonripple1-fresh-close-1, water profile lagoon_ripple_balance.json; berth profile baseline predates water, use combined water audit for current world.

**Active departure check - 2026-09-13:** Unreal21256 owns GPU, production PIE running. Actual boarding review exposed ramp blockage at2.137443deg against Reference_V1 fuselage traversal hulls23/24; engine off and failed evidence retained. A25cm outward aircraft berth translation is an UNSAVED preview: all38 native convex hulls clear182 sampled arc poses; full world preservation verified except declared aircraft translation. Native boarding/full raise/lower/exit verification in progress; no collision or control bypass. Launchers remain beach-shallows1-1. Current cockpit/water-level views inspected; parallel surface ripple pattern remains to refine. Accepted cliffs and cosy lagoon fixed. FullAAA active; physicalPSVR2 acceptance user-reported.

**Current playable gentler beach - 2026-09-13:** Source715d34fb built beach-shallows1-1 in294.65s/native0. Both main/playtest launchers now select D:/SeaplaneVR-Builds/beach-shallows1-1/archive/Windows, DryRunPASS at0.7density/MSAA4. Strict current source/cook/stage/archive PASS51files/2522144542bytes/1595cooked packages; all1696native packages match fresh10472 saved scene. Packaged22356exit0, one explorer/aircraft and valid initial BOARD; actual diagnostic screenshot inspected, controls executable unchanged. BeachProfile_V1 plus preceding rock clusters are now playable. Native source-edge-along-return walking passed, all five fresh views inspected, zero unbuilt light interactions. All owned authoring/build/game processes closed; GPU free. Accepted cliffs and smaller cove remain fixed; physicalPSVR2 testing remains user-reported complete. FullAAA is active/incomplete. Next inspect the current combined water-level/cockpit/taxi-departure/exterior views and played flight rather than recooking unchanged art or reopening cliff trials. Current exact native baseline is beachprofile1-fresh-close-1, profile beach_profile.json SAVED. Audit docs/audits/environment-continuation/2026-09-13-beach-profile.

**Current saved gentler beach - 2026-09-13:** BeachProfile_V1 render/query/volume saved4496 and fresh10472 verified; all six source/native geometry readbacks pass, waterline/XY/boundaries fixed, maxZ34.04cm. 132 dressing roots follow measured ground differences. Three route sweeps clear, 111 lane depths>=6m, pier maxstep1.92cm. Native PIE spawn-edge-along-edge-return walks pass; corrected sparse shore-motion frames and all five fresh standing/pier views inspected. Clean saved scene, zero unbuilt interactions; both editors closed, GPU free. Both public launchers remain cosy-shore2-1 pending the next combined package. Preserve accepted cliffs, smaller cove and controls; physical PSVR2 user-reported complete. FullAAA remains active. Next package this accepted beach plus preceding rock clusters, verify startup/current assets, update both launchers, then continue water-level/cockpit/departure visual review. Audit docs/audits/environment-continuation/2026-09-13-beach-profile.

**Current saved shoreline cluster refinement - 2026-09-13:** Removed45boulders/7ledges from the crowded beach-facing submerged border; 943marineinstances remain, including all670seaweed/coral. Only two render-only HISM arrays changed; retained poses, every other actor/component and all non-map packages are exact. Native SAVE7392/freshAUDIT19484 passed; all3matching candidate/all3fresh standing-height views inspected. Both editors closed cleanly; GPU free. Public launchers remain cosy-shore2-1 with corrected boarding and light animated shore wash; this dressing change is not yet packaged. Native four-section beach survey found a continuous but steep final slope; next improve the beach-to-shallow profile and contact presentation, carrying render/query/physics geometry together and preserving spawn/pier/departure. Do not call old COSYJOURNEY_AUDIT against its old map hash; current baseline is shoreclusters1-fresh-audit-1. Preserve accepted cliffs and full controls/flight. FullAAA remains active/incomplete; physicalPSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-13-shore-clusters.

**Current playable cosy lagoon and boarding correction - 2026-09-13:** Both main/playtest launchers now select D:/SeaplaneVR-Builds/cosy-shore2-1/archive/Windows. Build467.45s/native0, strict source/cook/stage/archive PASS51files/2522076933bytes/1595cooked packages. All1693 saved native packages unchanged. Packaged11124exit0, initial gangway BOARD and one explorer/aircraft; actual diagnostic image inspected. Fresh editor8512 audit and full native PIE beach-pier-board-seat-exit-pier-beach movement passed; old stale berth pin fixed (-4383.375cm), focused2tests and46hostselftests pass. Only layout header/native spawn observer/host spawn checker differ from previous runtime source inventory; controls and flight preserved. New startup gate rejects the earlier faulty cosy-shore1-1 log. Both DryRunPASS density0.7/MSAA4. All owned editor/game/build processes closed; GPU free. Preserve user-accepted cliffs, smaller cove, CosyBeach_V1 and light animated ShoreWash_V1. Physical PSVR2 testing remains user-reported complete. FullAAA and a new complete packaged flight review remain unproven; next continue principal player-view water/contact/fidelity review without reviving rejected cliff trials. Audit docs/audits/environment-continuation/2026-09-13-cosy-boarding.

**Current playable cosy lagoon and gentle shore wash - 2026-09-12:** Build cosy-shore1-1 from9b3bc21b succeeded221.97s/native0. Both launchers select D:/SeaplaneVR-Builds/cosy-shore1-1/archive/Windows; DryRun passes at unchanged0.7density/MSAA4. Strict post-startup PASS51files/2522060549bytes/1595cooked packages; all1693 native packages match saved scene; controls executable unchanged. Fresh runtime2868exit0 creates the player/aircraft at the corrected spawn; actual diagnostic screenshot inspected. Saved Lagoon2, ShoreWash_V1 and CosyBeach_V1 are now packaged. Three native corridor sweeps clear,111lane depths>=6m,pier maxstep1.995cm. Full movement/boarding/flight in resized layout and combined editor COSYJOURNEY_AUDIT remain unverified. Prior PowerShell editor restart was denied by automatic approval review with only blocked by policy; supported finite packaging/capture succeeded, no alternate editor launch attempted. All game/editor/build owners closed;GPU free. Preserve accepted cliffs and current controls. FullAAA active; physicalPSVR2 user-reported complete. Evidence docs/audits/environment-continuation/2026-09-12-cosy-shore.

**Current playable ridge/water checkpoint — 2026-09-12:** Source65797b88 built ridge1-1 in308.46s/native0. Strict post-startup source/cook/stage/archive PASS:51files/2522040035bytes/1595cookedheaders. Startup2268exit0, diagnostic PNG inspected,7switches/3handles and unchanged controls executable. Both launchers select D:/SeaplaneVR-Builds/ridge1-1/archive/Windows and DryRunPASS density.7/MSAA4. Saved/fresh ridge1 correction529actors/1683packages, mapc54df226afb7956e3501e2a97f061d57500f7c361b78c86741ed2c709005727a clean/zero unbuilt. Continuous lagoon water/wavelets/froth/995marineinstances and source59/70/72 geometry preserved. Source74 rejected before native import; do not repeat amplitude-only smoothed height-field tuning. All authoring/build/game owners closed; GPU free. Next use a geometry approach that preserves fractured surfaces to address soft cliff ledges/joins, then remaining water-contact/whole-scene finish. No new played journey/stereo/headset measurement claim; physical PSVR2 user-reported complete. FullAAA incomplete. Audit docs/audits/environment-continuation/2026-09-12-upper-ridge.

**Current rejected shape trial — 2026-09-12:** Source74 finer beach-wall height field is rejected before native import: stronger relief deepens rounded grooves/lips rather than creating fractured limestone. Source559550tri/291387verts/3UV, all heights/2811boundaryverts fixed; archived with source/clay comparisons. Blender4312 closed after clean saved-state inspection; GPU free. Accepted production remains ridge1 mapc54df226afb7956e3501e2a97f061d57500f7c361b78c86741ed2c709005727a, source59/70/72 geometry and LagoonDepthWater_V1. Next package accepted ridge/water scene, then change the cliff geometry approach; do not repeat amplitude-only height-field tuning. Both launchers still lagoon-depth1-1. FullAAA remains incomplete.

**Current saved ridge continuity — 2026-09-12:** Eleven original RearRidge renderers now use existing CliffMaterialCost_V1/MI_PlateauLimestone, removing mismatched upper masonry strips while preserving identical forest litter. Save1184/fresh8216 PASS:529actors/1683packages, mapc54df226afb7956e3501e2a97f061d57500f7c361b78c86741ed2c709005727a, clean/zero unbuilt interactions. Four before/candidate/fresh views and4of55 sparse motion frames inspected. Paired mono GPU deltas +.030..+.153ms; all geometry/collision/water/controls and non-map packages unchanged. Both editors closed; GPU free. Both launchers remain lagoon-depth1-1; this binding change is not yet packaged. Next refine broad soft cliff ledges and joins before packaging the combined candidate. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-upper-ridge.

**Current playable cliff/water checkpoint — 2026-09-12:** Source292010e1 packaged successfully in244.59s/native0 as D:/SeaplaneVR-Builds/lagoon-depth1-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2522040035bytes/1595cookedheaders. Startup5464exit0; diagnostic PNG inspected,7switches/3handles and unchanged controls executable. Both launchers updated/DryRunPASS, density0.7/MSAA4 retained. Source72/native44 and LagoonDepthWater_V1 reproduce saved/fresh18900 state:529actors/1683packages, mapa4022a307a23e89a1183a4e6df4fea00d6170d42f9b605d0a2078f365ca4649a, clean/zero unbuilt interactions. Pier colour discontinuity and distant seabed rectangle corrected; clear/teal/deepblue gradients, froth/wavelets/995marineinstances preserved. No new played journey, stereo or measured headset claim. All authoring/game/build owners closed; GPU free. Next continue remaining limestone lips/joins and cliff-water shadow patches. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-eastern-cliff-wavelets.

**Current saved depth-gradient checkpoint — 2026-09-12:** Source72/native44 plus LagoonDepthWater_V1 saved and fresh18900 verified:529actors/1683packages, map a4022a307a23e89a1183a4e6df4fea00d6170d42f9b605d0a2078f365ca4649a; clean/zero unbuilt lighting. Native bathymetry fixes the hard pier blue/teal transition; refined18–32m opacity removes the distant seabed rectangle. Seven candidate/five context/eight refined/five fresh views inspected;4of59 sparse motion frames reviewed before the deep-opacity refinement (near-pier formula unchanged below18m). Final paired GPU deltas beach−.107..−.004ms/pier−.014..+.013ms; mono only. All geometry,995marineinstances, collision, physicalwater, controls and latest cliffs preserved. Both editors closed; GPU free. Next package/strict-check/startup and update both launchers, which still use cliff-end70-1. Cliff lips, upper foliage/masonry and shadow patches remain unfinished; fullAAA incomplete. Physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-eastern-cliff-wavelets.

**Current saved cliff/wavelet checkpoint — 2026-09-12:** Source72/native44 plus WaterWavelets_V1 saved and fresh8972 verified:529actors/1680packages, map a4256543a8729adfb6dcd54943d7a23cd2fa8305bf16df15f0cf57dc5fa9fdef; clean/zero unbuilt lighting. Six refined/four fresh water views and4of58 sparse frames inspected. First regular-band wave preview rejected; selected six warped packets retain colours/foam/995marineinstances/geometry/collision/physicalwater/controls. Beach paired GPU delta−.068..+.068ms; pier noisy, no headset claim. Native seabed survey and independent rays identify foreground-to-deep-floor ray transitions at the abrupt blue/teal boundary; next implement/review world-space depth colour response before combined packaging. Unreal8972 exclusively owns GPU, no other authoring/game/build owners. Both launchers remain cliff-end70-1. Audit docs/audits/environment-continuation/2026-09-12-eastern-cliff-wavelets. FullAAA incomplete; physical PSVR2 user-reported complete.

**Current saved eastern cliff — 2026-09-12:** Source72/native44 saved and fresh20156 verified:529 actors/1678 packages, map7221e1575a4d7ea2529a0d402731fc709020ffcf1e9f3e1eab38878d7ec0c732, clean/zero unbuilt interactions. Smaller eastern01 outcrops on renderer355 and both exact query158/aircraft192 roles;428476 triangles verified,1014 collision ray comparisons and4 isolated routes pass. All4 candidate/all4 fresh views and3of25 sparse approach frames inspected. Source71 basal spur rejected;72 broadens the waterline/edge transition and retains fixed submerged surface. Mono cost east-water+0.469–0.568ms, east-close−0.020–+0.214ms, no headset timing claim. Current playable remains cliff-end70-1 on both launchers. Unreal20156 owns authoring; water wave-scale inspection/baseline views active. Next native water surface refinement and whole-scene review; broad smooth cliff lips and foliage remain unfinished. FullAAA active; physical PSVR2 testing user-reported complete.

**Active eastern cliff refinement — 2026-09-12:** Blender source71 rejected at source review for a new basal spur. Source72 broadens the fixed-waterline/edge transition, reducing maximum displacement to4.63m and geometry to428476 triangles. All four paired clay views inspected, exported; native44 inspection is active on Unreal19160, sole authoring owner. Blender9160 closed. Exact native baseline rays identify renderer355/query158/aircraft192 as source14. Current saved map and both playable launchers remain source70/native43 cliff-end70-1. Next matched native review, exact replacement collision and cost/contact checks; then shallow-water/whole-scene finish. FullAAA incomplete; physical PSVR2 testing remains user-reported complete.

**Current playable complete 02B checkpoint - 2026-09-12:** cliff-full68-1 from4f88385c built189.00s/native0; strict post-startup PASS51files/2506642716bytes/1594cooked headers. Startup22952exit0, actual diagnostic PNG inspected and controls executable unchanged. Both main/playtest launchers select D:/SeaplaneVR-Builds/cliff-full68-1/archive/Windows; DryRun PASS. Source68/native41 fresh4608 clean529actors/1673packages and zero unbuilt interactions. Next: smooth the remaining negative-angle end of this same full02B wall: exact beach yaw65 rays hit source angles-5.57..-7.16 outside68's -1.5..42 deformation domain. Preserve the already reviewed positive-angle face, its two grounded trees and neighbouring shared boundary. Then continue adjoining-cliff/material and shallow-water finish. FullAAA remains incomplete; physical PSVR2 testing user-reported complete. All game/editor/build processes closed. Audit docs/audits/environment-continuation/2026-09-12-full-pier-cliff.

**Current playable pier-cliff end — 2026-09-12:** Source fa817810 built in209.25s/native0 at D:/SeaplaneVR-Builds/cliff-end70-1/archive/Windows. Strict post-startup PASS:51 files/2511639232 bytes/1594 cooked headers. Startup19380 exit0, actual diagnostic image inspected, controls executable unchanged. Both launchers select this build; DryRun passes. Source70/native43 saved/fresh23340 verified,529 actors/1677 packages, zero unbuilt interactions. All editors/game/build owners closed, GPU free. Next target the adjoining eastern InteriorCliff01 oversized outcrops: three close-view source ray hits identify actor355/source14 among four tested visible surfaces; confirm native ownership and inspect its source before mutation. Keep reviewed full02B/trees and current water intact. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-pier-cliff-end.

**Current saved pier-cliff end — 2026-09-12:** Source70/native43 SAVED and fresh23340 verified:529 actors/1677 packages, map08fdda351b1d5c2202bae27c56129e468838153eb7f9e5331349a00919cf7171, clean and zero unbuilt interactions. Removes the smooth negative-angle strip and triangular shelves on full02B; positive main face and both grounded pines fixed. All496961 render/712008 backing triangles verified,1152 isolated rays/754 composite contacts/4 route sweeps pass. All4 candidate/all4 fresh views and3of25 sparse approach frames inspected. Source69/native42 rejected for3 waterline contact mismatches;70 splits triangles at0.3m before deformation. Mono GPU deltas beach+0.088–0.163ms, close+0.432–0.510ms; not headset timing. Authoring23488/fresh23340 closed; GPU free. Next package/verify both launchers, then identify and reduce remaining oversized outcrops on the adjoining lower wall and review broader cliff/water finish. Current playable remains cliff-full68-1 on both launchers. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-pier-cliff-end.



**Current saved complete 02B checkpoint - 2026-09-12:** source68/native41 SAVED/fresh4608 verified:529 actors/1673 packages, map dc3755c274d701ddd13ca5a708636c0491e998e3ed6344c386f19ecb7ad131b4, clean/zero unbuilt interactions. Full443187-triangle wall replaces partial61 overlay354 and five original backing sectors127/128/129/130/227. Exact query160 follows68; aircraft193 uses bounded backing6, preserving adjacent/submerged coverage and measured old boundary approximations.624 source/native rays,344 composite contacts and4 isolated routes PASS. Two pine75 instances5/8 grounded2cm into native ledges. Four matched/four context/four fresh views and3of24 sparse approach frames inspected. GPU editor deltas beach -0.539..-0.545ms, close -0.732..-0.773ms; no headset timing claim. All editors closed. Next commit/package, verify startup/strict archive and update both launchers; then refine adjoining right support and upper plateau/material boundary before continued shallow-water/whole-scene finish. Current launchers cliff-cost1-1. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-full-pier-cliff.

**Current playable water and cliff-cost checkpoint - 2026-09-12:** cliff-cost1-1 from9ac3beba built189.61s/native0; strict post-startup PASS51files/2514171852bytes/1595cooked headers. Startup9996exit0; actual diagnosticPNG inspected; controls executable unchanged. Both launchers select D:/SeaplaneVR-Builds/cliff-cost1-1/archive/Windows, DryRun passes with0.7density/4xMSAA. Saved/fresh15544 CliffMaterialCost_V1 and WaterScatter_V1 reproduce; map543d197c27e6f7f5d07a6348113b494929978e033c14c0750020c0c0cf80fd91,529actors/1671packages, zero unbuilt. Three source isolation views inspected: source14/Cliff01 is only the right edge; source61/02B covers main lower face; source54/Plateau_R inspected too. Original02B sectors127/128/129/130/227 remain visible alongside renderer354. Next native actor/triangle identification of the large smooth caps and ledges, then coherent source correction across implicated old/new surfaces; do not merely polish source61 again. Source68 is NOT authored. Blender23468 clean/native quit left background host alive, verified owned host stopped; all editors/game/build closed/GPU free. FullAAA active, cliff geometry/shadow contacts/canopy/cost remain unresolved. PhysicalPSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-cliff-material-cost.

**Current saved cliff material optimization - 2026-09-12:** CliffMaterialCost_V1 saved/fresh15544 verified,529actors/1671packages, zero unbuilt/clean; map543d197c27e6f7f5d07a6348113b494929978e033c14c0750020c0c0cf80fd91. Four pairs/four context/four fresh views and3of51 sparse mono motion frames inspected. Negligible projection sampling skipped without visible regression. Six cost pairs improve0.034-0.230ms; modest gain only, no headset claim. Geometry/water/995marine instances/controls preserved. All editors closed/GPU free. Both launchers remain verified water-shade1-1; optimization not yet packaged. Next substantive geometry pass on smooth swollen beach-facing cliff bands and ledges; source14/native15 Cliff01 and adjacent surfaces need identification/review before sculpting. FullAAA active; physicalPSVR2user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-cliff-material-cost.

**Current playable shaded-water finish - 2026-09-12:** water-shade1-1 from d82cbe92 built successfully in189.99s/native0. Strict post-startup checks PASS:51files/2513798605bytes/1589cooked headers,9required maps/27journey input/3teleport preview packages. Startup18512exit0; actual diagnostic PNG inspected. Controls executable unchanged. Both launchers select D:/SeaplaneVR-Builds/water-shade1-1/archive/Windows and DryRun passes at unchanged0.7density/4xMSAA. No new played-journey/headset claim. WaterScatter_V1 saved/fresh verified. Editors/game/build closed; GPU free. Next inspect and reduce expensive overlapping cliff material evaluations while preserving strata/weathering/roof/depth transitions; then remaining cliff geometry defects. FullAAA remains open. Physical PSVR2 user-reported complete. Evidence docs/audits/environment-continuation/2026-09-12-water-shade.

**Current saved shaded-water finish - 2026-09-12:** WaterScatter_V1 saved/fresh19488 verified, 529actors/1665packages, clean/zero unbuilt lighting; map 22790c0fea77d8e5a302a202ddbb009d9c6bff49586b4d68bee9ac123dd607ca. Long-path attenuation corrected initial cyan band; eight refined/four fresh views and4of58 sparse mono motion frames inspected. Original sun bias restored after rejected diagnostic. Six mono cost pairs show no consistent increase. Existing optics/waves/froth/995marine instances and geometry preserved. Editor closed/GPU free. Next package water-shade1-1 and strictly verify before updating both surface-water1-1 launchers; then substantive cliff geometry/shader-cost work. Broad shadow shapes, small lips/basal joins and broader fidelity remain unfinished. FullAAA active; physical PSVR2 user-reported complete. Evidence docs/audits/environment-continuation/2026-09-12-water-shade.

**Current playable water surface — 2026-09-12:** Playable package surface-water1-1 from 4276b869 built in 206.25 s with native exit0. Post-startup strict source/cook/archive checks PASS: 51 files / 2,513,794,509 bytes / 1,589 cooked package headers. Startup21532 exited0 with one explorer, one aircraft, seven switches and three handles. Actual diagnostic PNG inspected; controls executable unchanged. Both launchers select D:/SeaplaneVR-Builds/surface-water1-1/archive/Windows and DryRun passes at the existing 0.7 density / 4x MSAA. No new played-journey or headset-performance claim. WaterSurface_V1 saved/fresh verified; source67/native40 cliffs and compact lagoon retained. All editors/game/build processes closed; GPU free. Full AAA goal remains open. Next inspect and correct cliff-water shadow/contact shapes with a new cause-specific approach, and reduce cliff geometry/shader cost while preserving the saved profiles. Smaller cliff lips/basal joins and broader vegetation remain unfinished. Physical PSVR2 testing is user-reported complete. Evidence docs/audits/environment-continuation/2026-09-12-water-surface.

**Current saved water surface — 2026-09-12:** WaterSurface_V1 saved/fresh5892 verified,529actors/1663packages,zero unbuilt lighting; map 475521251560a5f54862868345b95ddd8b9efb65025a56d80738e01b972e1b8e. Eight candidate/four fresh views and4of57 sparse mono motion frames reviewed. Sheltered ripple patches improve seabed readability; all optics/froth/physical waves/995marine instances and geometry preserved. Six cost pairs show no consistent increase. Editors closed/GPU free. Next package surface-water1-1 and verify/update both launchers, currently left-cliff-shallows1-1. FullAAA remains open; cliff-water contact shadows and cliff geometry cost are the next substantive issues. Physical PSVR2 user-reported complete.

**Current playable cliff and water checkpoint — 2026-09-12:** Combined package left-cliff-shallows1-1 from eef7ee3c built successfully in 224.95 s. Strict post-startup source/cook/archive checks passed: 51 files / 2,513,792,466 bytes / 1,589 cooked package headers. Startup21640 exited0 with one explorer, one aircraft, seven switches and three handles; actual diagnostic PNG inspected. Controls executable unchanged. Both main and playtest launchers select D:/SeaplaneVR-Builds/left-cliff-shallows1-1/archive/Windows and DryRun passed. This is mono diagnostic startup evidence, not a played journey or headset-performance measurement. Full AAA goal remains open. Next compare spatially varied ripple strength against the saved optical finish to improve shallow-bed readability. All editors/game/build processes closed; GPU free. Physical PSVR2 testing remains user-reported complete.

**Current saved cliff and shallow-water finish — 2026-09-12:** Source67/native40 plus ShallowOptics_V1 SAVED/fresh16460 verified:529actors/1661packages, map ddc75c67b78d29e71bc12844a0d04c15ab49dc27e314f23cbe1361d698af7bbb, clean/zero unbuilt. Large left shelves/blades removed;3776 collision rays,292tree contacts and isolated routes passed. Six cliff comparisons and8water before/initial/refined views,3of22cliff+4of53water motion samples and3cliff+4water fresh views inspected. Brighter teal with3-10m deep transition; waves/froth/refraction/995marine instances retained. Cliff outer cost+1.465..1.573ms remains an optimization item; optical material no consistent cost increase. All editors closed/GPU free. Next archive/commit/build left-cliff-shallows1-1, strict startup/package verification and both launcher updates. Both launchers remain pier-cliff61-1 until verified. FullAAA incomplete: smaller cliff lips/dark undercut, water shadow shapes, broad foliage and rendering cost remain. Physical PSVR2 user-reported complete.
**Active left-cliff revision after native review — 2026-09-12:** Source64/native39 REJECTED for conspicuous thin blade-like ledges and smooth dark cliff-foot skirt despite improved large shelf profile. All1,213,388 imported triangles/UVs/normals verified; four actual Unreal views inspected. RESTORE/CLOSE pass from12536, saved map and both pier-cliff61-1 launchers unchanged; four39 assets retained unbound. Blender2560 exclusively owns source65/66. Read-only source ray picks show remaining blades20–30m ahead of the fitted face: the symmetric deformation falloff protected extreme outward ledges. Source65 extends outward compression across the observed range, minimumYderivative0.08, maxshift27.2323m; inland return/XZ/waterline retained. Source66 reconciles54boundary points, maxresidual0.035mm. Source66 paired review finished and all four candidate clay views were inspected: largest upper/lower blades removed; some smaller protrusions and the smooth cliff-foot transition remain for native assessment. No export/native acceptance. Profile39 stays RESTORED with distinct_collision_sources_pending guard. Next inspect66, refine if needed, then export/native40; author full Outer/Plateau collision sources only for a visually selected shape. Do not substitute above-water renderer231 for fullcolliders164/197. Checkpoint source/evidence is preserved in docs/audits/environment-continuation/2026-09-12-left-cliff-profile. FullAAA incomplete; water finish follows cliffs; physical PSVR2 user-reported complete.
**Active left cliff native comparison — 2026-09-12:** Source64 saved/exported after source62 normal isolation, source63 density reduction and54 shared-boundary repairs. Four meshes total1,213,388triangles,47.3% fewer than62; maxsource seam0.0344mm. All four64 clay candidate views inspected; thin inherited ledges remain for native review. 292tree adjustments carry roots with supporting faces; two exceptions preserve burial on exposed roofs, including one6.5855m upward adjustment because its mapped ledge becomes covered. Source64SHA6480bc9501447fc4fafd194adad3b9a4ef2457ff01443ffb8bb3d99a1d45bcf9. Blender6868 saved/reopened clean/exported/closed; Unreal12536 exclusively owns native39 review. Profile39 DEFINED, baseline material14-fresh-close-1. Full underwater Outer/Plateau collision coverage requires dedicated sources before collision binding/save; explicit guard prevents substituting above-water-only geometry. Both launchers and saved map remain pier-cliff61-1. Next serial native inspect/import/read/verify/preview and actual comparison; reject regressions. FullAAA remains active; shallow-water finish follows cliffs.
**Active left cliff source refinement — 2026-09-12:** Blender6868 exclusively owns authoring; Unreal308 inspected current material14 world, captured four baseline views, identified Plateau_L/EntranceUpperSupport as shelf owners and closed cleanly. Source62 jointly compresses left Entrance/Plateau/OuterAbove/Cave shelves, saved but NOT exported/imported/accepted. Eight clay comparisons inspected: oversized shelves reduced, but dark speckling and residual lips require correction; geometry-normal isolation is running. Candidate2.30M triangles needs reduction. Source join residual max9.82mm; tree contacts require carrying roots with the deformed surface, not blindly applying the diagnostic16m vertical changes. Preserve original full underwater collision volumes. Current playable and both launchers remain pier-cliff61-1. Native geometry profile38 rebased to material14-fresh-close-1 without scene mutation. Next fix source shading/density/contacts, then actual Unreal review and integration; water finish follows cliffs. FullAAA incomplete; physical PSVR2 user-reported complete.
**Current playable pier-facing limestone — 2026-09-12:** Source63062855 built in200.16s/native0 at D:/SeaplaneVR-Builds/pier-cliff61-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2495056343bytes/1592cooked headers. Startup4368 exit0, one explorer/aircraft,7switches/3handles, controls executable unchanged; actual diagnostic PNG inspected. Both launchers select this build/DryRun passes. Saved/fresh source61/native38 plus material14:529actors/1650packages, map2842d5fd6d35951b3de7e489d48587ab817f62e2f1cddfb02c66fedfeccd8576, zero unbuilt. All editors/game/build closed, GPU free. Next address conspicuous adjoining cap shelves and geometry cost, then further shallow-water colour/foam/contact finish. Current material profile14 owns latest saved checkpoint; geometry profile38 retains the earlier source-only material baseline, so rebase any next geometry inspection against material14-fresh-close-1. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-pier-cliff.

**Current saved pier cliff and fracture finish — 2026-09-12:** Source61/native38 plus material14 SAVED by7480:529actors/1650packages, map2842d5fd6d35951b3de7e489d48587ab817f62e2f1cddfb02c66fedfeccd8576. Finer source61 bedding on354 and2.2m fracture shader on100 limestone components; depth/roof/litter/collision contracts preserved. Eight material views plus3of42 sparse motion frames inspected. Source61 fresh verification and360 isolated/216 composite ray checks passed;4clear isolated routes. Geometry costs +0.78-0.85ms beach/+1.15-1.31ms close; material mostly neutral, one+0.713ms close pair retained. Fresh19148 combined verification passed: clean, zero unbuilt; four final views inspected. All editors closed/GPU free; next commit/package/verify both launchers. Source60/native37 remains rejected/unbound. Launchers still pier-weather1-1. FullAAA incomplete: adjoining oversized cap shelves, geometry smearing/cost and broader shallow-water finish remain. Physical PSVR2 user-reported complete.

**Current playable coastal timber — 2026-09-12:** Source4fc937d2 built in174.82s/native0 at D:/SeaplaneVR-Builds/pier-weather1-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2469183794bytes/1588cooked headers. Actual diagnostic PNG inspected; startupexit0, one explorer/aircraft,7switches/3handles, controls executable unchanged. Both launchers select this build and DryRun passes. Saved/fresh529actors/1642packages, zero unbuilt interactions. All authoring/game/build owners closed, GPU free. Next return to conspicuous player-facing cliff blocks and shoreline finish: inspect actual wall ownership first;02A renderer353 is ContinuousCliff_V36,02B renderer354 is ContinuousCliff_V10 with query/physics enabled. Preserve distinct collision contracts. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-pier-weathering.

**Current saved coastal timber — 2026-09-12:** PierWeather_V1 saved/fresh9168 verified on25 wood components,529actors/1642packages, zero unbuilt interactions. Five matching candidate and five fresh views plus4of54 sparse motion frames inspected. Paler grey-brown timber improves coastal coherence; original geometry/UVs/iron/collision/controls preserved. Paired mono GPU checks show no consistent increase; no headset claim. Map5a711b20e91874f6311c387c941620e9de2d61e70a9ec9e080ce29c5f8081db8. Editors1380/9168 closed. Next package/verify/select both launchers, then return to conspicuous player-facing cliff relief and shoreline finish. Both launchers still shallow-froth2-1. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-pier-weathering.

**Current playable thin froth — 2026-09-12:** Source de2941f0 built in185.88s/native0 at D:/SeaplaneVR-Builds/shallow-froth2-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2469086711bytes/1586cooked headers. Startup20156 exit0; one explorer/aircraft,7switches/3handles; controls executable unchanged. Actual diagnostic PNG inspected. Both launchers select this build, DryRun passes. Saved/fresh ShallowFroth_V2 light bubble rims plus995marine instances;529actors/1637packages, zero unbuilt interactions. All authoring/game/build owners closed, GPU free. Next pier weathering/construction detail and remaining whole-scene finish. Current pier render owners339-352 use PierDistance_V1 meshes with PierFinish_V1 materials; legacy NavRuntime deck renderers220-222 are hidden and current collider routes remain separate. Inspect current live bindings before changing; do not blindly rerun legacy environment_pier_finish. Shadow-filter1 rejected/restored alongside prior normal/refraction/volume/4096 trials; broad shadow silhouettes remain and need evidence of an actual shading fault before further correction. FullAAA incomplete, physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-thin-froth.

**Current saved thin froth — 2026-09-12:** ShallowFroth_V2 refined rims SAVED/fresh2200 verified:529actors/1637packages, map0b780d50371c2c619287eefaab85419766badca37fc686ece3de596f2b3ce223; zero unbuilt interactions. All4 initial/4 refined/4 fresh views and4of53 sparse motion frames inspected. Same995 marine instances, waves, depth colours and gameplay collision; only actor146 water material changes. Beach paired GPU deltas-0.017/-0.100/+0.005ms; close+0.002/-2.860/+0.135ms with slower baseline retained, not headset acceptance. WaterShadowFilter_V1 rejected/restored; broad cliff shadow shapes remain. Editors8540/2200 closed, GPU free. Next package/verify both launchers, then pier weathering/construction detail and broader finish. Current launchers shallow-shelf-dressing2-1. FullAAA incomplete, physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-thin-froth.

**Current playable wider shallows — 2026-09-12:** Source08df4851 built in195.93s/native0 at D:/SeaplaneVR-Builds/shallow-shelf-dressing2-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51 files/2469082575 bytes/1586 cooked headers. Startup15540 exit0, one explorer/aircraft,7 switches/3 handles; controls executable unchanged. Actual diagnostic PNG inspected. Both launchers select this package and DryRun passes. Saved/fresh995 marine instances in7groups,529 actors/1633 packages. All authoring/game/build owners closed, GPU free. Next correct dark/angular shadow-contact shapes beside the western cliff, then remaining foam, pier and whole-scene finish. Prior flat-normal/refraction/volume-lighting/4096CSM trials were rejected; use a different supported correction. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-shallow-shelf-dressing.

**Current saved wider shallows — 2026-09-12:** Dressing2 refined preview SAVED/fresh13180 verified:995 marine instances (original199 plus246 rocks/462 grass/88 coral),529 actors/1633 packages, mapcb773d2994688d586bbeb4af7c629ee0db50da9ff7f203a9d5d06187daee04f0. All8 refined+3 patch-detail+8 fresh views and4of55 sparse motion frames inspected. Every added point matches accepted native ground trace; maximum top-68.025cm. All other world/assets/collision/controls unchanged; zero unbuilt interactions. Initial375-addition preview refined with421 smaller stones/plants. Cost beach+0.330/+0.336/+7.726ms (slow candidate retained), east+0.508/+0.669/+0.036ms; not headset budget proof. Authoring18672/fresh13180 closed; GPU free. Next commit/package/verify both launchers, then fix visible dark/angular water-contact discontinuities beside shaded western cliffs and remaining water/whole-scene finish. Current launchers beach-cliff59-1. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-shallow-shelf-dressing.

**Current playable beach-cliff checkpoint — 2026-09-12:** Source0e9a40df built in273.63s/native0 at D:/SeaplaneVR-Builds/beach-cliff59-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51 files/2469027255 bytes/1586 cooked headers. Startup2168 exit0, one explorer/aircraft,7 switches/3 handles, controls executable unchanged; diagnostic PNG inspected. Both launchers select this build; DryRun passes. Source59/native36 saved and fresh12052 verified,529 actors/1633 packages; beach02A/query159/shared aircraft193 updated with02B coverage retained. All authoring/game/build processes closed, GPU free. Next requested water pass: inspect current world and improve the uniform wider shallows with varied grounded underwater rock/vegetation patches and clear-to-teal-to-blue visibility, then motion/foam review. Existing199 marine instances and water remain unchanged in this cliff revision. Broader cliff/material/pier finish remains; fullAAA incomplete. Physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-beach-cliff.

**Current saved beach-facing cliff — 2026-09-12:** Source59/native36 SAVED and fresh12052 verified:529 actors/1633 packages, map5d60b767023c4372cb1e928d75a3cab48fb00c6fef2259dfd7854ff037289f1e, clean and zero unbuilt interactions. All405094 render and619388 physical triangles verified;520 rays/382 hits and four isolated clear routes pass. All five fresh views inspected. Actor353/query159/aircraft193 updated; shared02B physical coverage preserved. Physical volume retains a pre-existing near-crown discrepancy up to1.518m world; maximum added approximation error8.96cm. Source58/native35 rejected/unbound. All authoring processes closed, GPU free. Next package/verify both launchers, then requested shallow-water colour/gradient/surface/seabed review; broader cliff/material and pier finish remains. Current playable rear-cliff57-1. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-beach-cliff.

**Active beach-wall refinement — 2026-09-12:** Source58/native35 rejected after four actual views: geometry depth improved but sharp grooves/saw-tooth erosion remained. Restored and closed22544;35 retained unbound. Source59 filters measured relief to the mesh footprint and reduces amplitude, same405094 triangles/3UVs, maxsource shift1.627m. Blender8280 saved/exported/closed; Unreal13012 exclusively owns native36 review. Baseline beach58-close-1. Current package and both launchers remain rear-cliff57-1; no scene/collision save for02A yet. FullAAA remains active.

**Active beach-facing cliff revision — 2026-09-12:** Source58 is authored/exported from verified CliffStructure8,405094 triangles/213708 vertices,3 UVs, all heights/boundaries preserved, maxXY shift2.116m source. Blender15704 saved/closed. Unreal22544 now owns native35 inspection. Prior rear57 package remains on both launchers; map unchanged pending review. Native baseline beach58-baseline-close-1; source34 profile preserved in gates/environment-art-next/rear34-profile-before-beach35.json. Four valid baseline views inspected; exploratory beach-contact camera was inside geometry and excluded. Existing aircraft collider193 spans02A+02B and must retain adjacent coverage. FullAAA incomplete, physical PSVR2 testing user-reported complete.

**Current playable rear-cliff checkpoint — 2026-09-12:** Source b0571ec6 built in 238.15s/native0 at D:/SeaplaneVR-Builds/rear-cliff57-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51 files/2440801718 bytes/1587 cooked headers. Startup17712 exit0, one explorer/aircraft,7 switches/3 handles, controls executable unchanged; diagnostic PNG inspected, no new played/stereo claim. Both launchers select this build and DryRun passes. Source57/native34 saved and fresh19704 verified,529 actors/1630 packages, matching rear03 collision; all editors/game/build processes closed and GPU free. Next improve broad beach-facing02A cliff geometry/material scale, then pier/plain surfaces and whole-lagoon finish. Caution: historical aircraft collider193 spans02A+02B; inspect current native ownership and preserve both parts before replacing it. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-rear-cliff.

**Current saved rear cliff — 2026-09-12:** Source57/native34 SAVED and fresh19704 verified:529 actors/1630 packages, map8efccd1f58219d96b75851020cff733d5b8740769df0da523830ec1c6c7febe0, clean and zero unbuilt interactions. All338274 native triangles/attributes verified;520 collision rays/446 hits and four isolated route sweeps pass. Three current and three fresh material views inspected; source56 exact geometry motion evidence retained. Reduced repetitive terraces on InteriorCliff_03; dry/wet material sections preserve appearance while reducing added cost. Source55 rejected;32/33 unbound retained. GPU free, all authoring editors closed. Next commit/package this combined scene, verify both launchers, then adjoining beach-facing cliff/material finish. Both launchers currently shallow-foam-1. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-rear-cliff.

**Active rear-cliff optimization — 2026-09-12:** Source56/native33 is visually selected after six views and four of25 sparse movement captures;520 collision rays/446 hits and four isolated routes pass. Mono cost added1.02–1.12ms water-level and1.43–2.77ms close, predominantly Basepass. Restored before saving. Source57 keeps exact56 vertices/faces/normals and assigns lighter SubmergedLimestone to327536 triangles above the zero-weight sediment threshold, retaining SubmergedSediment on10738 submerged triangles. Native34 import/review/cost pending. Unreal6616 owns GPU; Blender22900 saved/exported/closed. Source55 repeated relief rejected;32/33 retained unbound. Current playable remains shallow-foam-1 on both launchers. FullAAA incomplete.

**Active rear-cliff revision — 2026-09-12:** Source55/native32 was authored, imported, transport-verified and inspected in six actual Unreal views. It reduces the untouched InteriorCliff_03 terraces, but close review rejects its strong repeated scan features. Production map restored unchanged; native32 retained unbound. Source56 will reduce relief and blend varied near-scale scan charts. Current playable remains shallow-foam-1 on both launchers. No collision changes or new package; full AAA goal remains active. Evidence gates/environment-art-next/rear55-* and gates/mcp/rear55-*. Physical PSVR2 testing remains user-reported complete.

**Current playable foam checkpoint - 2026-09-12:** Source5cbef080 built in198.36s/native0 at D:/SeaplaneVR-Builds/shallow-foam-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2425332373bytes/1588cooked headers. Startup7524exit0,7switches/3handles, unchanged controls executable; actual diagnostic PNG inspected, no new played/stereo claim. Both launchers select this combined foam/caustics package and DryRun passes. Foam1 SAVED/fresh6752:528actors/1627packages, map ad17df84f351ac708fac5ecaaf5fa85487f8be472ddeb07af69c8ef82795c85d, clean/zero unbuilt interactions. Rounded patchy froth and coverage blending replace coarse flecks; all8rounded/all8fresh and4of54 sparse motion views inspected. Cost samples noisy with outliers retained; no headset-budget claim. All editors/game/build processes closed; GPU free. Next reassess and improve large beach-facing cliff terraces/erosion and principal player views before more small water polish. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-shallow-foam.

**Current saved foam checkpoint - 2026-09-12:** ShallowFoam_V1 source2 rounded openings plus coverage-weighted colour/opacity SAVED/fresh6752 verified:528actors/1627packages, map ad17df84f351ac708fac5ecaaf5fa85487f8be472ddeb07af69c8ef82795c85d, clean/zero unbuilt interactions. All8rounded/all8fresh views and4of54 sparse motion frames inspected. Faint and angular trials rejected. One water binding changed, existing optical/ripple scalars, depth band, caustics, geometry/collision/199marine instances/controls preserved. Mono costs remain noisy; no headset budget claim. Both editors closed/GPU free. Next archive/commit/package and verify both launchers, then reassess broad cliff/material repetition and principal player views before more small water polish. Both launchers currently shallow-caustics-1. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-shallow-foam.

**Current playable caustics checkpoint - 2026-09-12:** Source4877db39 built in158.85s/native0 at D:/SeaplaneVR-Builds/shallow-caustics-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2425077800bytes/1587cooked headers. Startup18536exit0,7switches/3handles, unchanged controls executable; actual diagnostic PNG inspected, no new played/stereo claim. Both launchers select this package and DryRun passes. Caustics source2 strength0.38 SAVED/fresh12456:528actors/1624packages, map e88fe62bbaab377c019c21e21dc37bb5d7e5755cc33f02b5d65fb390dc5db7dc, clean/zero unbuilt interactions. All editors/game/build processes closed; GPU free. Next refine coarse shoreline foam into finer connected froth with irregular gaps, then broader cliff/pier/vegetation finish. FullAAA incomplete; physical PSVR2 testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-shallow-caustics.

**Current saved caustics checkpoint - 2026-09-12:** Source2 phase-warped atlas/strength0.38 saved and fresh12456 verified:528 actors/1624 packages, map e88fe62bbaab377c019c21e21dc37bb5d7e5755cc33f02b5d65fb390dc5db7dc, clean/zero unbuilt interactions. Eight refined/eight fresh views and4of56 sparse moving frames inspected. Initial regular atlas rejected; both sources retained. Only Sun light-function binding/neutral disabled brightness changed; intensity/direction/water/geometry/collision/199 marine instances/controls unchanged. Mono costs noisy with candidate and baseline outliers retained; no headset budget claim. Both editors closed. Next archive/commit/package and verify both launchers, then correct coarse shoreline foam and broader cliff/pier/vegetation defects. Current playable remains shallow-dressing-1. FullAAA incomplete; physical PSVR2 user-reported complete. Audit docs/audits/environment-continuation/2026-09-12-shallow-caustics.

**Current playable shallow-dressing checkpoint — 2026-09-12:** Source5955192a built in199.98s/native0 at D:/SeaplaneVR-Builds/shallow-dressing-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2423345601bytes/1585cooked headers. Startup22176exit0,1explorer/1aircraft/7switches/3handles, unchanged controls executable; diagnostic PNG inspected, no new played/stereo claim. Both launchers select this package and DryRun passes. Dressing1 SAVED/fresh23544:528actors/1622packages, map2216378a52ce4f9b8ffec1e7b277bcf4d2df2c13e0c0f06ab268fb95bc3030eb, clean/zero unbuilt interactions. Added65rocks/16grass/32coral to seven existing HISM owners (199total), original86 instances retained within native tolerance. Eight candidate/eight fresh views and4of46 sparse motion frames reviewed. Mono beach -0.025..+0.124ms, close mixed; no headset budget claim. Water-contact trials rejected/unbound, original2048 CSM retained. All editors/game/build processes closed; GPU free. Next implement/review convincing moving underwater caustic light, then fuller marine composition and broader scene finish. FullAAA remains incomplete; physical PSVR2 testing user-reported complete. Audits docs/audits/environment-continuation/2026-09-12-shallow-dressing and2026-09-12-water-contact.

**Active shallow-water work — 2026-09-12:** Unreal1292 exclusively owns GPU. Water-contact diagnostics restored: original WaterRipple_V1 binding and2048 CSM retained, clean528actors/1622packages (two unbound diagnostic materials). No config change selected:4096 only sharpens dynamic shadow patches and costs roughly+.24–.50ms during the beach move; eight candidate views/two of58 sparse motion frames reviewed. Normal/refraction/volume-lighting/shadow controls retained as rejected evidence. Current playable launchers remain submerged-sediment-1. Extending the existing seven submerged HISM groups with irregular contour-following rocks/seagrass/coral, grounded to unchanged native seabed; preview not yet applied. Original86 instances, materials, aircraft/controls/routes protected. FullAAA incomplete; physical PSVR2 testing user-reported complete.

**Current playable sediment checkpoint — 2026-09-11:** Source555dda7d built in145.85s/native0 at D:/SeaplaneVR-Builds/submerged-sediment-1/archive/Windows. Strict post-startup source/cook/stage/archive PASS:51files/2423333313bytes/1585cooked headers. Startup13284exit0,1explorer/1aircraft/7switches/3handles, unchanged runtime executable; diagnostic PNG inspected, no played/stereo claim. Both launchers select this package and DryRun passes. SubmergedSediment_V1 SAVED on80 cliff components substantially reduces the hard blue cliff/floor outline; original shader restored on25 zero-weight dry components.528actors/1620packages, map878f746158c43014711126b36c157d1d9bf50d417c906a5bbcc1848623c2f1a6. All geometry/collision/marine poses/controls preserved. Fresh20264 exact audit/seven views/zero unbuilt interactions PASS;4of57 sparse motion samples inspected. Paired mono beach cost typically+.21–.29ms, mixed close, slow baseline samples retained; no headset-budget claim. All editors/game/build processes closed; GPU free. Next inspect dark cliff-waterline patches and enrich grounded submerged structure, then broader finish. FullAAA incomplete; physical testing user-reported complete. Audit docs/audits/environment-continuation/2026-09-11-submerged-sediment.

**Current playable underwater checkpoint — 2026-09-11:** Playable integration: source8146248f built in182.50s/exit0 as D:/SeaplaneVR-Builds/underwater-continuity-1/archive/Windows. Strict post-startup source/cook/stage/archive checks PASS:51files/2423182894bytes,1583cooked headers. Diagnostic startup9576exit0, one explorer/aircraft,7switches/3handles and unchanged runtime executable. Actual PNG inspected; not played/stereo proof. Both launchers select this build and DryRun passes. FullAAA remains unfinished. Next inspect/reduce the dominant high-frequency water normal layer (SparkleAmount1.9), then deepen seabed variation. GPU free; all authoring/game/build processes closed. Physical PSVR2 testing remains user-reported complete.

**Current underwater continuity checkpoint — 2026-09-11:** Saved submerged-limestone1 and marine-finish2,528actors/1607packages, mapa3faf1d39b44ccb6d99485535b56073721697d6a7e11be34f4dd7bbdae9d1857. Underwater pale ledge now blue-green; new beach rocks less chalky. Dry limestone13, all geometry/86marine instance transforms/collision and water3 unchanged.108cliff/plateau and7marine material bindings changed through MCP;8isolated native material assets. Five matching views per pass plus close views and4/58sparse limestone motion samples inspected. Initial rock beach33.18ms outlier retained; repeat13.75–13.79ms with−.053..+.098ms differences. Marine cost includes initial close+1.084ms outlier; no performance gain/PSVR2budget claimed. Fresh20584 full-world/package audit PASS, all seven fresh views inspected, zero unbuilt light/primitive interactions. Both editors closed cleanly. Next commit/package this combined scene. GPU free. Current launchers still shallow-water3-1. Shelf outline, sparse seabed coverage, close glitter and overallAAA remain unfinished. User-reported physical testing complete.

**Current playable water checkpoint — 2026-09-11:** Water3/benthos1 source4560667d packaged as D:/SeaplaneVR-Builds/shallow-water3-1/archive/Windows. Post-startup strict source/cook/stage/archive verification PASS,51files/2422988742bytes,1579cooked headers. Diagnostic startup exit0,1explorer/1aircraft/7switches/3handles; runtime executable unchanged. PNG inspected; no played/stereo claim. Both launchers select this package and DryRun passes. Water3 saved map and benthos placement preserved. FullAAA remains incomplete. Next: diagnose/correct angular underwater left shelf, then continue whole-scene visual refinement. Unreal21776 now exclusively owns GPU for this inspection. Physical PSVR2 testing user-reported complete.

**Current saved water checkpoint — 2026-09-11:** Refined water3 plus benthos1 SAVED/fresh2248 verified,528 actors/1599 packages, map a282e0c81b29531e8a3f5abd2cd0f708f3d09a377f3122457de662304c954a1a, zero unbuilt lights/primitives. Five fresh views inspected. Clear/teal/deep-blue path gradients, calmer ripples, modest native refraction and fine filtered shoreline froth;14 submerged rocks,58 seagrass and14 coral across7 HISM owners. All original521 actors preserved except the single water material; aircraft/physics/controls unchanged. Water1 cyan-band preview and broad first water3 foam rejected, retained. Water3 four of56 sparse mono motion frames reviewed; cost versus2 beach −.009..+.116ms, close −2.662..−.848ms. No headset-performance claim. Some bright submerged rock response, angular left seabed shelf, sparse marine coverage and cliff/whole-scene fidelity remain unfinished. Both authoring editors closed; GPU free. Next archive/commit this combined checkpoint, build and validate package/update launchers, then correct the angular shallow shelf and continue reference-led whole-scene review. Current playable launchers still connected54/material13 until replacement verified.

**Current submerged-detail checkpoint — 2026-09-11:** Water2 fresh3416 audit passed with zero unbuilt interactions. Benthos1 saved on7 new HISM actors (14 rocks,58 seagrass,14 coral), original521 actors unchanged. All86 native origins/scales match surveyed native LOD0 positions; all tops remain below −30cm and collision disabled. Five original Blender meshes saved/exported, centimetres/Y handedness checked. Native vertex-colour readback exposed sRGB encoding, corrected in two plant shaders; dedicated instanced rock copies preserve original beach assets. First bright preview rejected; shaded close/shore/beach reviewed. Mono cost mixed (beach −.026..+.229ms, close −.263..+.846ms), no final budget claim. Unreal3416 exclusively owns GPU; Blender21524 closed with source saved. Water3 unsaved preview adds gentler ripples, native pixel-normal refraction and shallow foam. First foam blobs rejected; refined grain/density and distance filtering now under native review. No water package; both launchers remain connected54/material13. Full AAA remains incomplete.

**Current shallow-water work — 2026-09-11:** Water2 saved on the single GEN_Sea component after five actual views and four of56 sparse motion frames reviewed. New vertical-depth colour plus optical-path response removes trial1 distant cyan band and improves close clarity. Original WPO/MPC, animated normal graph and physics unchanged. Native2 shader compilation, full-world binding checks and explicit SAVE pass. Timing beach −.038..+.078ms; close mixed −.211..+1.231ms, no budget acceptance. Angular left seabed shelf, uniform ripples/sparkle, absent submerged detail and foam remain. Trial1 restored and retained unbound. Current helpers/profile scripts/game/shallow_water_native.*, evidence gates/environment-art-next/shallow2-* and native/shallow2-*. Native seabed LOD0 survey complete, existing licensed shore rock assets inspected. Next author grounded submerged rocks and marine vegetation, then restrained foam/ripple refinement. No water package yet; both launchers retain verified connected54/material13. Full AAA incomplete.

**Current combined playable checkpoint — 2026-09-11:** D:/SeaplaneVR-Builds/cliff-connected54-material13-1/archive/Windows from4b820cbc includes connected source54/native31 and selected weathered material13. Build185.11s/exit0; complete source/cook/stage/archive checks pass after diagnostic startup4608/exit0 and actual PNG inspection. One explorer/aircraft,7 switches/3 handles, no Error/Fatal, runtime executable byte-identical to entrance43. Both main/playtest launchers updated and DryRun PASS. FullAAA remains incomplete; broad cliff shelves/some texture motifs remain for whole-scene review. Next requested pass: shallow-water clarity, smooth clear/teal/deep-blue gradients, appropriate froth/waves/foam and submerged rocks/seaweed/coral. Native shader/seabed inspection is prepared but not executed. No game/Unreal/Blender owner; GPU free. Physical PSVR2 testing remains user-reported complete.

**Current weathered limestone checkpoint — 2026-09-11:** Material13 SAVED/fresh verified on105 visible cliff components and3 plateaus; connected source54/native31 geometry retained. Map3d428065f05905be4a64be3a3d8f9d3f612bf99f3f13f5e6f36f44b8e4c40fa6,521 actors/1582 packages, zero unbuilt interactions. Trials11/12 rejected/unbound/retained; reviews15.13 reduces dominant masonry-like repetition with weathered stone coverage; bedding/roof stone/litter preserved. Some motifs and broad shelves remain. Five candidate views, three fresh views and4/45 sparse motion frames inspected. Cost small positive: beach+.041–.191ms, close+.215–.286ms; no headset-budget claim. FullAAA incomplete. Unreal22072/21452 closed; GPU free. Audit docs/audits/environment-continuation/2026-09-11-weathered-limestone, verified ZIP199697208 bytes. Next: commit/package combined connected54+material13, verify launchers, then requested shallow-water colours/clarity/detail and further whole-scene cliff review. Both launchers remain entrance43 until replacement verified. C recovered about8.1GiB by verified intact Git storage relocation; all denied-deletion targets retained.

**Current storage/material work — 2026-09-11:** Connected source54/native31 committed as8191b006. Git object storage relocated intact to D:/SeaplaneVR-Authoring/git-storage/seaplane-vr-game-objects via the original .git/objects junction; all785 files/8776078774 bytes verified in active and retained-original copies, Git connectivity PASS. C recovered about8.1GiB. Failed temporary pack remains retained after automatic deletion rejection; no rejected cleanup retried. Unreal22072 now owns material11 inspection. Existing failed phase-warp material10 remains rejected; new11 blends horizontal texture samples and uses a clean graph, with a plateau/litter variant. No material11 acceptance yet; water follows cliffs.

**Current connected cliff checkpoint — 2026-09-11:** Source54/native31 SAVED and fresh verified:521 actors/1570 packages, map b3fb3c6e38a6aa3004123cca7829976cc42abed0fca6e8a750b79fddb74a3660. Four connected meshes replace renderers360/359/239/357 and existing collision pairs156/190,165/198,172/205,151/185. Seventy-five visible tree roots follow measured ground; new limestone/litter material on plateaus238/239/240 removes mismatched upper rock bands. All four source/render buffers match FBX and fresh7040 matches exact initial buffers.3600 role rays/452 hits, four clear isolated routes per part,75 tree-ground checks, zero fresh unbuilt interactions.14 native review views plus4 fresh views and4/22 sparse motion frames inspected. Cost inconclusive with possible beach increase; denser plateau LOD0 and navigation high-triangle warnings remain recorded. Small knobs/ledges and conspicuous repeated beach-close texture motifs remain; next cliff pass targets material repetition and shader cost, then requested water gradients/foam/submerged detail. No full AAA/played/stereo/budget acceptance. Both launchers still entrance43, no new package. Unreal14860/7040 and Blender19660 closed cleanly; GPU free. Archive docs/audits/environment-continuation/2026-09-11-connected-cliff verified:398 records/304 unique payloads,1325898916 bytes,SHA5b062f238d2f3b511633daa9388366d9aa46a91ef16b5dc19fa7f3f334f98663. Commit checkpoint, then material repetition/cost pass.

**Current connected cliff native preparation - 2026-09-11:** Source54 exported four connected meshes after paired source views and seam repair (24 Cave_R boundary vertices; max gap reduced from .0343173m to .00003105m, topology/UV preserved). Source53 fixed11 invalid plateau corner normals without geometry change. Source54 blend ab48fb643b08b31fcc9870aeaab4e41c18f12c41f92f758ebb8053847d7254f3. All four meshes and75 actual visible tree roots require collective native migration; max tree-height change4.88171m. Native31 INSPECT passed on Unreal14860; Blender19660 closed cleanly. IMPORT currently running serially; no scene preview/save yet. Eight baseline views captured. Saved map remains source49/native30 c12366e6; both launchers entrance43. New empty native31 output is D-backed; no existing content moved/deleted. Next: finish import, independently verify all four native mesh readbacks, preview together with grounded roots, inspect eight native views, then validate/revise. Full cliffs and shallow-water finish remain incomplete.

**Current connected cliff refinement - 2026-09-11:** Source51 rejected after source views: upper blades reduced but the18m cutoff leaves a hanging lower bulge; shared Entrance/Plateau sampling mismatch up to7.293cm and tree ground changes up to3.7923m require correction. Source52 now includes accepted Cave_R35 so the deformation extends coherently through the cliff foot (fade-12m to0m), with a narrower inland return12-32m behind the front contour and an upper45-55m fade. Four meshes must be integrated together if selected: Entrance49(360,156/190), OuterFront_R38(359,165/198), Plateau_R(239,172/205), Cave_R35(357,151/185). Source52 author/review pending; no source50/51/52 exports or native changes. Source52 may need a follow-up boundary reconciliation from shared original triangles before export. Current saved/native profile remains SAVED30/source49 c12366e6; GPU Blender19660, Unreal/game closed. Both launchers remain entrance43. Full goal remains incomplete, water follows cliffs.

**Current plateau study - 2026-09-11:** Saved/fresh crown49/native30 committed c12366e6; both launchers remain on entrance43 pending a combined later package. Blender19660 owns source study; Unreal9624 closed. Remaining right blades cross current EntranceUpper49(renderer360/collision156/190), OuterFront_R38(359/165/198) and Plateau_R from LagoonReshape(239/172/205). Plateau_R currently uses ForestFloor_V1/MI_ForestFloor on exposed sides as well as roof. Source50 shared monotone Y deformation across all three meshes was rejected in clay review: smooth stretched walls and awkward pillar under a locked36m upper lip. No export/import. Matched moved shared-edge proximity reported0;200 visible production tree origins checked,64 need>2cm adjustment,max2.20686m. Earlier plateau50-tree-roots.json includes hidden historical foliage; use plateau50-visible-tree-roots.json. Source51 carries deformation through the upper join (fade45-55m) and adds measured rock relief to its contour; authoring/review pending. Sources50/51 remain unaccepted and native profile stays SAVED30. Next: inspect paired51 views, joins and tree contacts; only integrate all three terrain meshes plus required tree adjustments together if selected. Full cliffs/AAA and requested water finish incomplete.

**Current saved crown checkpoint - 2026-09-11:** Source49/native30 SAVED/fresh verified:521actors/1564packages, mapc3cd83f3eff599ead8f262fa9814704996f1b062e763bb5ea10be38abe973957. Renderer360 and collision156/190 replace accepted43 upper entrance mesh. Main right cap reduced; upper-left shelves softened; wider8m protected boundary fixes the new curled lip from rejected47. Original adjoining plateau blades, a small dark left ridge rim, repeated materials and fullAAA remain unfinished. Source48 max33.43049m movement from43, source49 normal repair,171925triangles/2UV. Seven native views, five/22 sparse mono motion frames and three fresh views inspected. Fresh9624 exact source/render buffers, zero unbuilt interactions,1586rays/246hits/four clear isolated routes. Finite balanced cost inconclusive; close30.99-36.94ms remains expensive. Unreal9624 closed cleanly. Both launchers still select cliff-entrance43-1; combine49 with adjoining cliff correction in the next package. Next: preserve49 checkpoint, inspect and reshape thin adjoining plateau shelves, then shallow-water gradients/foam/submerged detail. PhysicalPSVR2 user-reported complete. New native30 asset path is D-backed; no existing content moved/deleted. Audit docs/audits/environment-continuation/2026-09-11-crown-cliff.

**Current crown refinement - 2026-09-11:** Native29/source47 rejected after seven actual Unreal views: useful large-cap reduction, but a curled upper lip and dark left ridge patch require refinement. Verified rejected-native ZIP a490309cd16eda05f0ba211df7d630dd43ed44d1255edec823b70743d26e336d; RESTORE/PURGE/CLOSE pass in gates/environment-art-next/native/crown47-*. Saved source43/native28 and playable package remain intact. Unreal5112 closed, Blender17580 owns source48/49 work:8m unchanged actual boundary band plus8m transition. Source48/49 not accepted. Fresh native30 output directory is a junction to D:/SeaplaneVR-Authoring/native-content/ContinuousCliff_V30; no existing content moved/deleted. All later native assets/evidence should use D-backed output because C has about70MiB free. Cliffs and requested shallow-water finish remain incomplete.

**Current crown native review - 2026-09-11:** Source47 is exported after four paired source views: the large right cap is reduced; adjacent thin shelves remain. Source46/47 geodesic protection replaced ineffective44/45, whose source rejection is retained. Source47 .blend SHA e32f71e87ba7d82a51eac5d72824069e47c4383a8f3e7129b72edb6112a26e71; FBX b0a5a1fd0902a324b4fcb14720a96708bb177244e8948f15d3b5e59fc7af8ffc;171925triangles/2UVs. No native visual/collision acceptance. Native profile29 replaces existing actor360/tag28 over saved43; baseline gates/environment-art-next/native/crown-close-1. Unreal5112 owns native review, Blender9012 closed cleanly. All new native receipts now write to D:/SeaplaneVR-Authoring/environment-gates/native; use an absolute receipt-run directory with the host mesh verifier. Views gates/environment-art-next/crown47-views.json; baseline43 views in upper43-fresh-views/upper43-candidate and crown-baseline2. Both playable launchers and saved map still use accepted43/native28. Next: serial IMPORT/READ/verify/PREVIEW and seven native comparisons; reject regressions before binding collision/saving. Full goal and remaining cliffs/water unfinished.

**Current crown continuation - 2026-09-11:** Playable/saved source43/native28 remains unchanged and verified in both launchers. Native crown-identify-1 locates cap interiors in EntranceCliffs and adjoining shelves in Plateau_L/R; source picks agree within0.000035m with accepted43 and LagoonReshape plateau sources. The right cap is about20m from the actual boundary, but projected chart protection prevented earlier reshaping. Source44/45 blending was rejected in source review because the cap barely changed; no export/import. Source46 uses connected surface boundary distance and retains accepted43 below18m; source47 repairs boundary normals and is undergoing four paired clay views. Its max38.74m displacement from43 is unaccepted and must be reviewed critically. Raw source46 manifest carried an unproven inherited minimum-radial-derivative field; manifest-correction.json explicitly withdraws that claim and generator is corrected. Blender9012 owns review; Unreal19332 closed cleanly. Native profile remains SAVED28, now with native_evidence_storage_root D:/SeaplaneVR-Authoring/environment-gates/native; IDENTIFY/CLOSE there passed with original assets unchanged. READ/PURGE receipt paths support absolute external evidence; future host verifiers can receive an absolute run directory. No native content directory was moved or junctioned. Next: inspect47; reject/revise if crown shape regresses, otherwise export and native review on current saved actor360. Water remains after cliffs; fullAAA incomplete.

**Current combined playable checkpoint - 2026-09-11:** Both main/playtest launchers select D:/SeaplaneVR-Builds/cliff-entrance43-1/archive/Windows from59486a2b, containing accepted outer-right38 and upper-entrance43. BuildCookRun191.93s/native0; strict source/cook/stage/archive checks pass before/after packaged debug-camera startup22544/exit0. Actual image inspected; one possessed explorer, one independent aircraft, seven switches, three handles and no Error/Fatal lines. Both launcher DryRun pass. No current GPU owner. Remaining cliffs: original upper ledges/crowns, repeated rear bands, material naturalism and performance; then requested shallow water. FullAAA remains incomplete; physical PSVR2 testing user-reported complete. New D-backed output roots below preserve C space without deleting existing files.

**Current saved entrance checkpoint - 2026-09-11:** Source43/native28 SAVED and fresh-verified:521actors/1563packages, map33eb4d8d65eeb8e574b6f5c5477ad3003b50f6e430598384af1b2e0cb9adfb18. Renderer360 replaces223/255; original collision roles156/190 now use the same mesh. Softer upper shelves and broader joins; candidate41 was rejected/restored/purged. Source43 has171925triangles/2UVs; source42 max6.9743m radial displacement, fixed boundary positions/heights. Five current views, five/22 sparse mono motion frames and three fresh views inspected. Fresh19912 has identical source/render buffers, zero unbuilt interactions and1586rays/244hits/four clear isolated route sweeps. Finite balanced cost remains inconclusive; close31.17-32.90ms, no target performance claim. Unreal19912 closed cleanly; no authoring GPU owner. Next: commit/package accumulated38+43, then remaining original ledges/crowns/material naturalism and requested shallow-water gradients/foam/submerged detail. Both launchers still select cliff-waterline35-1 until replacement verification. FullAAA incomplete; physical PSVR2 testing user-reported complete. Evidence docs/audits/environment-continuation/2026-09-11-entrance-cliff.

**Current entrance refinement — 2026-09-11:** Saved source38/native26 remains accepted; both playable launchers still use cliff-waterline35-1 pending combined packaging. Source39 rejected in source review; source40/41/native27 rejected after actual Unreal comparison: fewer shelves but jagged lower join and awkward upper lip. Native27 was archived, restored, purged and closed with PASS receipts in gates/mcp/upper41-*. No collision binding or map save occurred. Blender5592 now owns revision42/43 source refinement, widening transition bands and smoothly limiting radial displacement; source42 max6.9743m, all boundary positions/heights retained. No acceptance yet. FullAAA and cliff/water art remain unfinished. Physical PSVR2 testing remains user-reported complete.

New output storage: artifacts/environment/continuation → D:/SeaplaneVR-Authoring/environment-continuation; docs/audits/environment-continuation → D:/SeaplaneVR-Authoring/environment-audits; gates/environment-art-next → D:/SeaplaneVR-Authoring/environment-gates. These are new directory junctions; existing files were not moved/deleted. Large native readbacks use D:/SeaplaneVR-Review/native-readbacks. Earlier automatic-review cleanup rejections remain in force; no space-recovery claim for this continuation.

# GAME-STATE — the source of truth for what to do next


**Current saved outer-right cliff — 2026-09-11:** Source38/nativeV26 SAVED/fresh verified:520actors/1562packages, map743ab1ef6bb42cffccf7a0623b34ba863fcdd47ef246bdebcb61166f56fd980f. Actor359 plus existing165/198colliders replace four OuterCliff_F_R render sectors. Continuous eroded masses remove oversized repeated shelves through the waterline. Source36 rejected;37 continuous12%-depth residual;38 boundary normals. Five candidate views, five/22 sparse mono motion frames and three fresh views inspected. Fresh source/render buffers identical; zero unbuilt interactions;1100rays/576hits/four clear isolated routes. Finite balanced costs remain inconclusive (close32.13–35.54ms); rendering performance and fullAAA remain unfinished. Next: adjoining EntranceCliffs shape, then material naturalism/performance and user-requested shallow-water gradients/foam/submerged life. Both launchers still use verified D:/SeaplaneVR-Builds/cliff-waterline35-1/archive/Windows; current38 needs combined packaging. Unreal9288/Blender4752 closed, GPU free at checkpoint. Audit docs/audits/2026-09-11-outer-right-cliff. New large readbacks now support D:/SeaplaneVR-Review/native-readbacks. Git LFS/Saved were already on D via junctions; no migration. Automatic policy rejected cleanup of12 verified archived temporary readbacks (910208664bytes); files remain and deletion must not be retried by another route. C remains tight; use D for new large temporary output. Physical headset testing user-reported complete.


**Current playable waterline checkpoint — 2026-09-11:** Build cliff-waterline35-1 from ac5c05d9 is verified on D:/SeaplaneVR-Builds/cliff-waterline35-1/archive/Windows. Native build202.70s/exit0; strict current-source/cook/stage/archive checks pass before and after diagnostic startup22920/exit0. Actual packaged image inspected; readiness one explorer/one aircraft/seven switches/three handles and no Error/Fatal lines. Both main/playtest launchers select this build and DryRun pass. User-reported PSVR2 completion retained; diagnostic startup is not played/stereo evidence. FullAAA unfinished. Next art: original OuterCliff_F_R/EntranceCliffs shelf geometry; Blender4752 owns source inspection, Unreal/game closed. Source inspection upper36-source-inspection.json confirms unmodified source surfaces and vertical profiles; no candidate yet. Package evidence appended to docs/audits/2026-09-11-right-waterline-native.


**Current saved right waterline — 2026-09-11:** Source35/nativeV25 is SAVED and fresh-verified:519actors/1561packages, map109a4a64bdd78e5ca79ee696c4f9489b8704ce31062e297016aab93f90d914c7. Removes thin pointed flap while retaining terminal shelf reduction; upper repeated shelves/material/water remain unfinished. Five candidate views, five of23 sparse mono motion samples and three fresh views inspected; exact fresh buffers, zero unbuilt interactions,856collision rays/416hits and four clear isolated sweeps. Two finite cost campaigns per view remain incrementally inconclusive; close scene remains expensive. Both launchers still select join27 pending a fresh D:/SeaplaneVR-Builds/cliff-waterline35-1/archive package. Unreal14212 closed cleanly and no GPU owner at checkpoint. Next: package/check/startup/update both launchers, then correct adjoining upper EntranceCliffs/OuterCliff_F_R forms and material naturalism, followed by shallow-water gradients/foam/submerged detail. Physical PSVR2 testing is user-reported complete; fullAAA remains incomplete. Audit docs/audits/2026-09-11-right-waterline-native.

**Current waterline correction — 2026-09-11:** Source31/nativeV24 was inspected in actual Unreal and rejected: preserving the whole original footing reintroduced broad shelf undersides. Verified backup, RESTORE/PURGE/CLOSE pass; all1,560 packages and accepted left27 map unchanged. Both launchers remain on join27. Pixel-to-mesh rays located the source29 apron inside the mesh, with no joining-boundary vertices. New source34 lowers only this patch, retaining all X/Y and1,682 boundaries; source35 restores boundary normals and is exported, but has no native review yet. Source32's abrupt underwater transition was rejected; source34 uses a monotonic10m lower fade and a4.144mm correction to one thin triangle sample. Next: nativeV25/source35 with baseline `gates/mcp/right31-close-1`, cameras `gates/cliff-continuous/right29-views.json`; inspect water contacts before integration checks. Native profile24 is PURGED. Blender13852 and Unreal2184 closed cleanly; GPU free at checkpoint. Audit `docs/audits/2026-09-11-cliff-waterline-local`. Full AAA remains incomplete; shallow-water art follows cliffs and is now explicit in the brief. Physical headset testing remains user-reported complete.

**Current right-terminal refinement — 2026-09-11:** Source28 radial shape plus source29 boundary normals was imported as nativeV23 and inspected in all five actual Unreal view pairs. Broad end/side shelves improve, but a thin triangular projection at the waterline is conspicuous. Rejected for refinement; no collision/cost/save. Exact native backup verified, saved map restored, rejected asset purged with no external references. RESTORE/PURGE/CLOSE pass; current native profile revision23 is PURGED. All 1,560 accepted packages and the left27 map remain intact; both launchers select playable join27. Unreal/Blender closed at checkpoint. Next: in Blender source29, blend the source28 shape-comparison before/after positions to preserve the low original rock mass, fading into the upper correction (candidate source30), reapply original boundary normals (source31), then review source and actual Unreal. Do not blindly accept the triangular waterline skirt. Archive: docs/audits/2026-09-11-right-terminal-refinement. Full goal incomplete.


**Current playable checkpoint — 2026-09-11:** Package `cliff-join27-1`, source `92af7cb1`, includes accepted left entrance24, terminal26 and boundary normals27 alongside prior right23/eastern14/opposite15/central10 work and compact lagoon. Build 172.50 s, strict source/cook/stage/archive check PASS; 51 files / 2,345,331,721 bytes. Diagnostic startup PID 15156 exit0 and image inspected; both main/playtest launcher DryRun checks PASS and both select join27. This is not ordinary HUD, played or headset evidence. GPU/authoring processes are closed at checkpoint. Full AAA unfinished. Next art work: right terminal and adjoining upper ledges, retain source27's continuous boundary shading; material repetition/performance also remains. Four superseded generated archives verified (8.45 GiB) but automated policy blocks removal, even by explicit literal PowerShell path. They remain intact; free ~6.3 GiB. No renewed permission request is needed for the user's authorized environment work. Package evidence under docs/audits/2026-09-11-cliff-boundary-normals.


**Current boundary-normal checkpoint — 2026-09-11:** Saved source 27 / native V22 removes the prominent triangular shading seam at the left terminal without changing source 26 positions, topology or UVs. Actual Unreal three matched view pairs, five of 24 motion samples and two fresh-session images reviewed. Fresh PID 20752 passes clean world/collision audit; 555,097 native triangles, two UVs, source/render buffers identical after reopening. 856 collision rays and four route sweeps pass. GPU change -0.061..+0.119 ms at beach, -0.120..-0.012 ms at terminal; existing ~24 ms close view remains expensive. Map 903f5456da797d61f83308b4aa04d0fecb0fc29f1815ba37ce1ec61a9b0a1320; 519 actors / 1,560 packages. Current native profile SAVED revision 22. Blender and Unreal closed at checkpoint. Next: package this accepted left-cliff/terminal/seam work and update both launchers (currently source 23); then continue right terminal, upper ledges and material performance/naturalism. Full AAA remains incomplete; physical PSVR2 testing is user-reported complete and no longer a prerequisite. Audit: docs/audits/2026-09-11-cliff-boundary-normals.


**Current terminal checkpoint — 2026-09-11:** Source26/native21 is saved and fresh-verified on actor358 and collision150/184:519actors/1559packages, map092a2a33aad66e629801223b680df179f1edfdba16004b797caa45785741ba73. Curved terminal shaping reduces the left entrance shelves while preserving the inner face and heights. 856traces agree, four isolated routes clear, exact fresh buffers and zero unbuilt interactions. Five actual paired views, five sparse motion samples and two fresh views inspected. Cost adds0.205–0.620ms; open-sea view remains expensive at24ms in both versions and needs optimization. Source25 seaward-only chart rejected. Next: inspect upper sawtooth boundary normals, refine the right terminal and optimize the shared cliff shader. Last editor10524 closed cleanly; no GPU owner at checkpoint. Both launchers remain on entrance23 package, so accumulated source24/source26 changes require packaging. FullAAA unfinished; physicalPSVR2 user-reported complete. Audit docs/audits/2026-09-11-terminal-cliff.

**Current cliff continuation — 2026-09-11:** Saved source24/native20 remains accepted; shared material V10 trial rejected after six paired views, restored toV9, backed up and reference-checked purged viaUnreal. Editor19692 closed cleanly; no active GPU owner. Next: fix the wrapping terminal buttresses with a seaward-facing surface chart. Material phase warping did not produce enough visual benefit. Both launchers still use entrance23 package and need source24 in the next build. FullAAA remains unfinished. Rejection evidence in docs/audits/2026-09-11-opposite-entrance-cliff/rejected-material10.zip.

**Current saved opposite entrance — 2026-09-11:** Source24/native20 Cave_L is saved and fresh-verified: 519actors/1558packages, map1d1885f92533a9e3d6bd9d635ff6281b08912ff0b7804c85534c0597172811a7. 520rays agree (226hits), four isolated route boxes clear, exact fresh geometry and zero unbuilt interactions. Six paired views, lower-contact view, five sparse motion samples and three fresh views inspected. Retains original terminal buttress; still has conspicuous shelves and material repetition. Next: improve shared limestone finish, then terminal geometry; full AAA remains unfinished. Both launchers still use the prior combined entrance23 package, so source24 must be packaged after refinement. Sole GPU owner Unreal19692; current map clean. Audit docs/audits/2026-09-11-opposite-entrance-cliff. Physical PSVR2 testing is user-reported complete.

**Current playable entrance checkpoint — 2026-09-11:** The current playable archive is gates/journey-package/build-cliff-entrance23-1/archive/Windows, from source commit2baaf8ae. It contains the saved central10, eastern14, opposite15 and entrance23 cliff improvements. BuildCookRun completed in189.88s, native exit0. Strict current-source/cooked/staged/archive checks passed before and after diagnostic startup5112 (exit0, one possessed explorer, one independent aircraft, seven switches, three handles, no Error/Fatal lines). The actual packaged startup image was inspected; it is a debug-camera art/binding check, not played traversal, ordinary HUD or stereo proof. The archive has51files/2,319,520,748bytes; cook contract1569package headers and3376cooked file records. Package receipt SHA256 99a3f474e33aba244254fa0a67454f6db2d8718d5aaf75604d2171866f4761dd. Both main and playtest launchers select this archive and their dry runs pass with no busy GPU processes. FullAAA art remains unfinished; physical PSVR2 testing is user-reported complete. Next: refine Cave_L and then the wrapping terminal buttresses; keep the saved front geometry and route/collision contracts. All editor/Blender/game/build processes are closed at this handoff.

**Current saved entrance cliff — 2026-09-11:** Source23/native19 improves Cave_R front bedding and removes broad terraces through the waterline, preserving all heights, boundary positions and the terminal buttress. Map2eeee39fb7084f238e5ce7cabe194087a58c1efc4a58e08ff582e693512c0bf6,518actors/1557packages. Actor357 renders; existing151/185 collision roles use the same mesh. 520rays/214hits/306misses agree within0.002505cm, four route boxes clear. Six actual views, five sparse motion samples and three fresh views reviewed. Fresh10612 geometry buffers identical and zero unbuilt lights/primitives; editor closed. Close mono addedcost0.624–0.768ms; noisy beach first round retained, one repeat0.200–1.159ms. Source16/18/19/21/22 rejected; native17/18 restored and reference-checked purged after verified backups. FullAAA unfinished: Cave_L, terminal buttresses/adjoining faces, material repetition, vegetation/water/pier still require art. Current launchers now use the verified combined entrance23 package above. Audit docs/audits/2026-09-11-entrance-cliff. User authorization and reported physical PSVR2 completion persist. No new permission or headset dependency.

**Current saved opposite cliff — 2026-09-11:** Source15/native16 replaces InteriorCliff04 terraces with finer eroded beds. Map a538c45462cbb49d6304575886405c671982001dcd1ce51e0e731bc3ed4c4dfe, 517 actors/1556 packages. Six matched views, five sparse approach samples and three fresh views inspected. Exact source/render transport, zero nonmanifold/degenerate faces, 834 fixed boundary vertices and all heights preserved during shaping. Existing colliders162/195 retain roles and match 520 independent rays; four isolated route boxes clear. Beach added cost +0.025 to +0.132ms; both variable close rounds retained, no precise speed-up or headset performance claim. Fresh18160 audit/read/close PASS, zero unbuilt interactions. Audit docs/audits/2026-09-11-opposite-cliff retains 210 records/157 payloads, 160288257 bytes, SHA a605462e1cadd55d62f844f47710319dbf31a259ba9eefcbaf5cb44fcf29511c. Compact lagoon/eastern14/central10/materialV9/lighting/current controls preserved. Both launchers remain on verified eastern14; include this saved face in the next combined package. Next: smooth entrance Cave_R and Cave_L slopes, identified in gates/mcp/entrance-identify-1. Full AAA remains unfinished; physical PSVR2 testing is user-reported complete.

**Current playable cliff checkpoint — 2026-09-11:** Build-cliff-eastern14-1/archive/Windows contains the saved eastern source14/native15 and central source10, source commit da4ebbd7. BuildCookRun completed in 187.70 seconds with native exit 0; strict current source, cooked-content, staging and archive verification passed after startup. The archive contains 51 files totaling 2,299,292,258 bytes, with 1,571 cooked package headers. Package receipt SHA256: ba645768b2aa2f58d1beb5073c7b26cea990b6c67141bd88e5034bb2696e548a. Both main and playtest launcher selectors now choose this build and their dry runs pass. Diagnostic startup PID10888 exited 0, reporting one possessed explorer, one independent aircraft, seven switches and three handles, without native Error/Fatal lines. The actual packaged screenshot was inspected: the new erosion is present and adjacent smooth terracing remains visible. This debug-camera capture is art/binding evidence, not played traversal or stereo. Physical PSVR2 testing remains user-reported complete; full AAA art remains unfinished. Next: identify and refine the adjoining smooth cliff section. Editor17736 now owns the GPU for read-only native inspection.

**Active eastern-wall refinement — 2026-09-11:** Source14/native15 is SAVED after all five native views and sparse approach samples were reviewed. Map e33777742bdad6b12e91921178b771472f1a580ffb1f14b19cf67168270b8589,1555 packages. Source14 uses thinner scanned beds with source12 clean end boundaries;225278 triangles/2UV, exact native transport, zero nonmanifold edges, all vertex heights and1009 boundary points match source12. Complete Cliff01 replacement hides only its seven original render sectors and rebinds existing colliders158/192, preserving traversal/aircraft profiles.520 independent FBX/native rays (350hits/170misses), max0.000970cm error; four isolated route boxes clear. Initial collision bind completed then failed on hidden mesh-default material metadata; subsequent strict role/visibility/default checks and ray validation PASS. Mono cost repeat: beach11.308–11.735ms (+0.290–0.684), close10.555–10.633ms (+0.550–0.857); initial slower samples retained.24 sparse native approach captures, frames000/012/023 inspected; not continuous video, played journey or stereo. Saved-profile rollback gates/cliff-continuous/eastern14-saved-profile.json. Fresh22572 audit/read/capture/close PASS, zero unbuilt lighting; three fresh views inspected. Archive docs/audits/2026-09-11-eastern-cliff (240files/179payloads,249580248bytes, SHA1a2a95ea...). Packaged checkpoint above supersedes the previous foot10 launcher selection. Adjacent smooth cliffs/material tiling/canopy/water and fullAAA remain unfinished.

**Current playable checkpoint — 2026-09-11:** Source10 central cliff foot is now packaged as build-cliff-foot10-1/archive/Windows (source18629ba2). BuildCookRun168.09s/native0, strict post-startup source/cook/archive/stage equalityPASS;1572cooked headers/51archive files/2,288,831,373bytes. Both main/playtest launchers select it; dry runs busy[]. Diagnostic startup1344 verifies1explorer/1aircraft/7switches/3handles, no native errors; packaged888x500image inspected, not traversal/stereo. Map393e0241... unchanged. Seven eastern-wall source trials were rejected (pinched deformation, failed seam topology, slab appearance, then masonry-like stratification). None imported; audit docs/audits/2026-09-11-eastern-wall-source. Blender22204 closed cleanly before package; no active GPU process. Continue real cliff work with the existing CoastalCliff02 asset, preserving proportions and avoiding the earlier full-wall stretching. FullAAA remains unfinished. Physical PSVR2 testing is user-reported complete; no further headset dependency or iteration-cap approval is required.


**Active geometry continuation — 2026-09-11:** Source10 central cliff foot is saved and fresh-editor verified after rejecting source8 pointed gaps and source9 stretched ends. Map515actors/1554packages, SHA393e024131c0df01eea0a29710d4a2d5e10e63d70ff3b11c417ec85569ee734a. Same actor354 now uses ContinuousCliff_V10; all4775vertices above25m and both steep ends retain source7. Native transport,360 independent collision rays/four candidate route boxes pass; eight distinct candidate views, three fresh views and sparse approach samples inspected. Fresh14188 clean/zero unbuilt lights; editor closed. Audit docs/audits/2026-09-11-cliff-foot. Selected V9 material/ground-bounce/compact lagoon/controls preserved. Current launcher package cliff-jointed-tones-1 still contains source7; replace after the next combined art checkpoint. FullAAA unfinished. Next visible priority is the broad regular terraces and smooth old slopes. Existing CoastalCliff02 was already used in rejected full-scan and measured-surface campaigns; read their evidence before reuse. No active GPU owner at this checkpoint.

**Current combined package — 2026-09-11:** build-cliff-jointed-tones-1/archive/Windows (source6c527ec) passes168sBuildCookRun/native0 and strict current source/cook/archive/stage equality after runtime. 1574cooked packages,51files/2,288,926,435bytes. Both launchers updated/dry-runPASS. Two desktop offscreen launches verify1explorer/1aircraft/7switches/3handles; initial view black from the existing focus/confirmation safeguard. A transient debug-camera screenshot shows actual packaged art; no controls/headset/traversal claim. Current map3a494d38... and geometry7/materialV9/groundbounce unchanged. Audit docs/audits/2026-09-10-cliff-tones-and-bounce/package-evidence.zip. GPU free. Continue cliff-foot geometry and remaining regular terraces next; fullAAA unfinished.

**Current saved cliff appearance — 2026-09-10:** Geometry7 + limestoneV9 + restrained sky ground-bounce are saved and fresh-verified. Map515actors/1551packages, SHA3a494d383021199d4e4869469c98d7f1a6a700b90230f495eab868221d25421e. Fresh10876clean, zero unbuilt lights/primitives, three matching clean views inspected after eleven lighting views. Existing skylight lower-hemisphere colour is now[.14,.13,.11,1], all other global lighting/post/fog/material settings and non-map assets preserved. Rock recesses are readable; materialV9 retains better tonal variation. Unreal10876closed; no active GPU authoring owner. Replacement combined package is next; current launchers still choose limestone-bedded-2. Audit docs/audits/2026-09-10-cliff-tones-and-bounce. Next art defect after integration: smooth cliff-foot geometry and remaining regular terraces; water/vegetation still incomplete. FullAAA is NOT complete. Prior material9/source7 profiles below describe their own saved checkpoints; use this new map/lighting receipt as current baseline.

**Latest material continuation — 2026-09-10:** V9 limestone is saved on129cliff/cave/new-face components after eight distinct views and a20.88m approach (46sparse captures; samples0/23/45 inspected). V8 rejected for diagonal underside bands and restored. V9 removes the hard0.6albedo clamp, uses0.82gain/power0.65, reduces old ledge albedo to72%, and preserves established bedding projection/normal0.55. More tonal detail is visible; smooth foot and dark recesses remain. Paired mono close cost-0.140..+0.055ms; beach-0.968..+0.004ms includes a slow baseline pair, so no speed-up claimed. Map saved; fresh Unreal16220 now starting, exclusive GPU. Verify V9 fresh, then review the existing sky's black lower hemisphere with a restrained warm ground-bounce value. New geometry/material remain ahead of current limestone-bedded-2 package. FullAAA remains incomplete.

**Current cliff work — 2026-09-10:** Broad jointed face 7 is saved and verified in fresh Unreal PID20992 (exclusive GPU, D3D11/SM5/NoHMD). Map515actors/1547packages, SHA5b7fa025f9e5829e3531479c9a591512cea8e26a29c84f332c717c55b91e9955. All97039source/render triangles match with zero position error; fresh payload hashes unchanged. Matching complex collision passes240rays and four isolated route boxes; zero unbuilt lights/primitives. Five clean fresh views plus nine candidate views and sparse20.88m motion samples reviewed. Paired mono geometry cost: beach+0.020..+0.124ms, close+0.053..+0.252ms; not headset timing. Source7 replaces the localized trial6 panel with an87.18m connected face, burying its entire open boundary; existing V7 limestone material and all original actors retained. Trial6 rejected/restored/purged; prior4/5 audit retained. Audit docs/audits/2026-09-10-jointed-cliff. This is an intermediate improvement: smooth/washed cliff foot, dark cavities, large blocks, remaining regular terraces, material tiling and canopy/water defects still failAAA. Next: improve cliff surface transitions, then remaining broad forms. Current complete limestone-bedded-2 package in both launchers predates this newly saved geometry and must be replaced after refinement. Cleanup recovered22.73GiB; siblingSeaplanes safely retired and active planning lives here. User-reported PSVR2 testing complete; no new headset dependency or cliff iteration cap.


**Current continuation — package complete, cliff geometry in progress (2026-09-10):** Cleanup recovered 22.73 GiB. Complete replacement `gates/journey-package/build-limestone-bedded-2/archive/Windows`, source `55cd21a3`, passes strict source/cook/staged/archive verification: 51 files, 2,284,449,583 bytes, 1,571 cooked packages. Current scene startup PID 9860 exited successfully with one explorer, one aircraft, seven switches, three handles and lowered gangway; both main and playtest launchers select this build. This is initial scene/control readiness, not flight or stereo measurement. The old boot observer failed because it expects removed prompts and paused physics advancement; its failure is retained. Material V7 and the compact layout remain saved. Blender source trial 4 uses a steeper central scan crop with its apron removed; 42,562 triangles, 45 m wall section. Source saved clean and Blender15364 closed; moving to exclusive Unreal review. No geometry acceptance yet. Broad terraces, cliff contacts and overall AAA remain unfinished. This paragraph supersedes prior packaging/disk/ownership status below.

**Repository consolidation — 2026-09-10:** This file is now authoritative in `seaplane-vr-game/docs/goals`. The user authorized retirement of the sibling Unity repository. Its original Git history, files and unsaved planning state are preserved in the verified retirement ZIP. Old cross-repository paths and `G/` references below are historical; `G/` means this main repository. Continue with Blender MCP / Unreal MCP and `scripts/game`.

**Current continuation — 2026-09-10:** The user explicitly authorized running the reviewed PowerShell command; it succeeded, removing the backed-up Seaplanes directory, old playtest packages and two worktree compiler caches. Recovered22.73GiB, free32.07GiB; all main1546native packages and the existing compact playable build are preserved. The saved compact lagoon/material checkpoint remains `267ef985`. Package checker now requires the actual game containers, manifested DLLs, complete staged-to-archive hash equality and clean copy logs;46focused host controls pass, the real incomplete archive is refused and the prior complete archive accepted. Preparing a new complete limestone-material package before continuing natural cliff geometry. Full AAA remains incomplete; physical testing is user-reported complete and is not a prerequisite.


**Current limestone bedding checkpoint — 2026-09-10 (supersedes historical status below):** Main `267ef985` saves the compact lagoon with `CliffMaterialFinish_V7` on 128 cliff/cave components. Selected material adds clearer sedimentary beds with 4m world-facing planar projections and preserves prior horizontal ledge/roof shading. Same 514 actors; 1546 native packages; map SHA `2ec96434e74bc5ef45f7379a514d56caf358087f4998e2a766adecf3bd173462`. Fresh Unreal11780 verifies all world state except declared material bindings, clean packages and zero unbuilt lighting interactions; all eight compact player views inspected. Three paired mono editor comparisons give beach GPU changes −0.046..+0.089ms and close-cliff +0.052..+0.207ms. Sparse 53-frame approach is not stereo/continuous-video evidence. Three CoastalCliff04 section trials were rejected: reversed winding, intrusive apron/overhang, then unnatural broad recess after base trim/depth compression. All three shapes removed; 13 trial assets archived locally and purged through Unreal MCP. Only the two selected material assets remain. Audit `G/docs/audits/2026-09-10-limestone-bedding-material` retains 105 hashed evidence payloads. All authoring/build processes are closed. Package limestone-bedded-1 is rejected: disk full (0 bytes free). Native exit0 and PASS receipt were false assurance; direct comparison with51staged files found missing game UCAS and onnxruntime.dll. No startup or launcher change. Automatic policy blocked cache deletion; compression failed without space. Next: free disk space, fix archive completeness validation, rebuild/startup/update launchers, then correct broad cliff terraces and recesses. Coarse canopy and water boundaries remain lower-priority defects. Full AAA goal remains active/incomplete; physical testing is user-reported complete, and full cliff authorization persists without cap/headset approval blockers. Preserve 0.7XY terrain, −57mY translation, full-size berth/aircraft and current routes/controls.

**Current broad-cliff continuation — 2026-09-10:** Three actual Unreal bedding geometry trials and one matching material trial were rejected and fully restored. Source1 produced black chipped slots; source2 too smooth; corrected-sign source3 still pitted/regular. Exact native183,987triangle/3UV/normal checks passed but do not imply visual acceptance. Five trial assets archived with verified hashes, then deleted through UnrealMCP after checking external references. Fresh15656 verifies original514actor world and complete1544package set unchanged; map fbd1165ac952444085394e29725eccf69e19de696186a36cd9f523f032a35280. Current compact package source/cook/archive recheck passes; both launchers unchanged. No Unreal/Blender/game/VR/build process remains. RTX3070/8GiB reverified. Audit G/docs/audits/2026-09-10-cliff-bedding; native profile PURGED. Full goal remains active/incomplete; user physical testing completion accepted and cliff authorization persists. Next: fit/review a continuous natural cliff section from the newly downloaded CC0 CoastalCliff04 source, G/artifacts/environment/coastal-cliff-04-source. Source MCP renders inspected,86.77m wide/11m high,LOD0 1,537,429triangles; large fallen blocks and low height require careful section choice. Preserve proportions and use measured arc length; do not repeat height-field tuning, vertically stretch a low scan across the entire tall wall, or scatter repeated outcrops. It is source preparation only, not a native improvement yet. Preserve compact terrain0.7XY/-57mY and full-size berth translation−23.895m, current routes/controls/package.


**Current smaller-lagoon work — 2026-09-10:** User explicitly requests a cosier lagoon and authorizes dimensions. Saved native candidate4 reduces terrain horizontal footprint to70% each axis while retaining height; translates full-size berth/pier/start/recovery together23.895m west. This centres the smaller entrance on the existing flight lane. Prior3layout variants restored after clearance/contact failures; no cap blocker. Same514actors,1544packages, original1540non-map packages unchanged, three new far-offshore seabed derivatives. MapSHA fbd1165ac952444085394e29725eccf69e19de696186a36cd9f523f032a35280. Native35m-wide900m departure sweep clear,111bed samples allhit/min6.2297m,152pierground samplescontinuous/max6.6845cmrise. New runtime layout pins compiled successfully442.57s; focused GangwayMath and MooringBinding pass. Fresh16124 passes full-world/native bed/route audits and three fresh views; all100gameplay component world poses and attached local poses independently preserved. Main aa47a9d1 saves source/assets. Current archive G/gates/journey-package/build-lagoon-compact-1/archive/Windows built409.54s/native0; strict source/cook/archive checks pass after startup21120. Runtime0f773d4c... starts1explorer/1aircraft/7switches/3handles and correctly lowered translated gangway. Both launcher selectors now point to it; dry-run busy[]. All Unreal/Blender/game/build processes are closed. Next: improve broader limestone forms on this smaller scene. Use G/scripts/game/lagoon_compact_views.json and fresh compact world evidence; old cliff source coordinates now render through0.7XYscale/-57mYtranslation. FullAAA remains incomplete, especially broad terraces. G/docs/audits/2026-09-10-compact-lagoon.


**Current limestone continuation — 2026-09-10:** User amendment above historical notes removes cliff-cap and physical-headset blockers. Material review3 selected after6reviews:128cliff/cave components, same514actors and preserved geometry/collision/controls/light. Reviews1/2/4/5/6rejected/restored. Saved native map now uses CliffMaterialFinish_V3; all extra material assets retained unbound. Audit G/docs/audits/2026-09-10-limestone-material. Current playable archive is G/gates/journey-package/build-build-limestone-material3-1/archive/Windows; both launchers select it. Build168.06s/native0,1569cooked headers,51archivefiles/2,239,756,979bytes; complete source/cook/archive check passes after startup. Runtime55968354... unchanged, readiness1explorer/1aircraft/7switches/3handles passes. Source-only physical-relief-v1 was rejected after neutral-clay review for rounded melted forms; it was never imported. Blender18460 and fresh Unreal14844 are closed. Fresh selected material3 audit passes514actors/1541packages clean, map3aa840fb..., with53sparse camera-motion captures (0/26/52inspected). Main0d74fa0a commits the selected material, amended brief, source assets and309hashed audit payloads. Build and startup are complete; no Unreal/Blender/game/build process owns the GPU. Brief authorization persists; the full goal remains active/incomplete. Next work is a visibly different solution for broader cliff forms, not another capped-material permission request or physical headset prerequisite. Broader terraces and overall AAA remain incomplete. Continue actual cliff correction without asking for another cap/headset approval.


**User authorization supersedes prior blocker — 2026-09-10:** User reports physicalPSVR2testing done and says to ignore that dependency. User explicitly authorizes changing the brief as necessary to fix limestone cliffs. Prior cliff caps remain historical counters, not blockers; no repeated permission request is needed for this continuation. Preserve gameplay, matching collision, controls and rollback checkpoints, critically review each actual Unreal change, reject regressions and change approach when needed. Current task resumes material contrast/repetition correction on saved source8; broader cliff correction follows visible evidence. User-reported headset completion is not invented numerical performance evidence. Updated G/docs/AAA_ENVIRONMENT_CONTINUATION_PROMPT.md takes precedence over old blocked/cap/headset instructions.


**Goal blocked audit — 2026-09-10:** Same unresolved cliff-cap constraint verified across three consecutive goal turns: saved/package checkpoint (eecc411b/a6ecf950), contrast diagnosis with explicit extension request (c0e2e286), and current live-state recheck. Structural native3/3, original projection source3/native2PARKED, full scan source6/6PARKED; no approval response or authorized new visual revision. No live Unreal/Blender/game/build process exists to wait on. Goal marked blocked, not complete. Resume requires resolution of the pending three-review material extension; physical headset interaction is also required for PSVR2 acceptance. Preserve the current build, exact saved geometry/collision, all parked budgets and controls fixes. No further repeated status-only continuation.


**Current continuation dependency — 2026-09-10:** Saved/package checkpoint above remains authoritative; all GPU authoring/game processes are closed. User question pending for three additional material-only native reviews, because the explicit cliff native3/3cap is exhausted. No new art trial or cap reset. Read-only source/shader comparison identifies additive albedo lift compressing luminance contrast5.513:1to1.844:1; next permitted material review should preserve source contrast on the same saved geometry/collision. Windows probe sees both Sense controllers and SteamVR OpenXR, no matching headset device; no VR readiness/tracking claim. Proposal/probe/contrast evidence in G/docs/audits/2026-09-10-cliff-structure/continuation. Full goal remains active/incomplete; do not relabel this diagnosis as art delivery.


**Current packaged cliff checkpoint — 2026-09-10:** G eecc411b plus package audit delivers build-cliff-structure8-1/archive/Windows. BuildCookRun140.67s/native0; complete source/cook/archive check passes after desktop startup,1565cooked package headers (3newV8meshes),51archivefiles/2,195,530,386bytes. Runtime55968354... unchanged controls/no-overlay baseline; startup readiness passes, not gameplay/PSVR2. Both launcher selectors choose current cliff build; dry-run passes. No Unreal/Blender/game/build GPU owner remains. Saved map a105ce33...;514actors/1524packages clean/fresh, zero unbuilt lights/primitives. The23repeated outcrops and nearby broad shelf are removed, but masonry-like texture, wider terraces, water/foliage and close performance remain inadequate. Structural native3/3PARKED, source8/9; overlay6/6, C-L1 and pier3/3 unchanged. Next unresolved work is realistic limestone surface/wider cliff forms under the brief's explicit cap constraints, plus physical PSVR2/current journey/stereo/performance. No new art trial or headset acceptance is implied by packaging. See G/docs/audits/2026-09-10-cliff-structure.


**Current cliff checkpoint — 2026-09-10:** G main eecc411b saves the continuous source8 beach-facing wall and matching traversal/physical collision after cleanupff909e2d removed23repeated outcrops. Fresh9372:514actors/1524packages clean, zero unbuilt lights/primitives, five clean actual views inspected. Original limestone material remains; source8 removes the nearby dark shelf/source7teeth but repeating texture and wider terraces still failAAA. Native source/render/collision/corridor checks pass; paired mono close cost+0.261..+0.273ms, total15.645..15.719ms (not PSVR2acceptance). Sparse7.60m camera move reviewed at three samples, not player/stereo proof. Audit G/docs/audits/2026-09-10-cliff-structure. Structural source8/9,native3/3PARKED; no fourth aesthetic revision. Source/collision integration did not reset any cap. Unreal9372closed; no Blender/game owner. Building immutable current archive build-cliff-structure8-1 next; old environment-finish archive preserved. Physicalheadset/current journey/targetmemory/fullAAA remain open.


**Current cliff integration — 2026-09-10:** Unreal9416 exclusively owns GPU; Blender11568 closed clean. Source8 selected as a bounded geometric improvement after five actual Unreal views: broad dark shelf and source7 saw-tooth edges removed; masonry-like texture and wider regular walls still fail AAA. Structural source8/9 and native3/3; no fourth visual revision. Same candidate resumed after collision authoring (not a new art attempt). New physical collider76710triangles preserves9208outside faces and108seam vertices;17996independent core samples max0.109m versus previous2.457m, seam retains pre-existing mismatch. Native source/render geometry matches exactly for both query315783tri and physical76710tri;24positive collision rays and2isolated affected-collider route sweeps pass. Preview remains unsaved pending paired mono cost, motion and fresh-load checks. Repeated23outcrops remain disabled in committed cleanupff909e2d. Current package predates cliff changes; physical PSVR2/fullAAA remain unproven.


**Active work - realistic limestone faces:** Saved cleanup removes23 repeated outcrops (three scan groups), including their collision. Fresh18188 verifies513actors/1516packages clean, all1515non-map packages and all other captured world state preserved, zero unbuilt interactions. Three matched and three fresh views inspected; smooth terraces, masonry-like texture and dark bands still fail realism. Audit G/docs/audits/2026-09-10-cliff-cleanup. Current immutable build-environment-finish-1 predates this new art; headset acceptance remains pending. Full goal is incomplete.

**Current ownership - 2026-09-10:** Unreal11800 exclusively owns the GPU, with source8 in an unsaved final structural preview. All315783native source/render triangles and3UVchannels match transport; zero position error, normal component error0.003937, alpha mask error0.003922. Source8 preserves483seam vertices/54556outside faces, softens the saw-tooth discontinuities, and uses the existing limestone material. Source8/9 and native3/3; no further native visual revision is authorized under this structural budget. Inspect five held views, then either complete collision/route/cost/persistence for this candidate or restore it. Source7 and its failed material remain saved/unbound; its restored cleanup world is513actors/1521packages, mapSHA9ebebf0a5a8895f80fc8c54594531079045a07633f939ecb3b4d2c09db4d4ac3. C-L1, pier, other parked caps and the full AAA/physical-headset criteria remain unchanged.

**Current saved pier:** Fresh2052 validates513actors/1516packages clean, zero unbuilt interactions, all25 source/render/colour payloads identical to the reviewed candidate. MapSHA678cb4359f5767e9b6faef916449b4f5e54d1d707bf311780946b481251faf0d. Fourteen new render-only section/bearer meshes preserve7,992 close triangles and remove distant plank-gap dots; all1501previous non-map packages, physical/query deck, gangway, controls and aircraft remain unchanged. Complete captured-world equality differs only by a verified process address inside identical white sun colour. Three matched views, two fresh views and sparse33.7m mono approach captures inspected; this is not player collision traversal or stereo acceptance. Beach pairedGPU-0.024..+0.048ms/+27draws, closepier-0.041..+0.019ms/+23draws; close shadowpass+0.096..+0.294ms. Audit G/docs/audits/2026-09-10-pier-distance retains543 evidence payloads plus exact world comparison. The lighting fallback below is preserved.

**Saved lighting fallback:** Sun and Sky are Movable, with unchanged intensities/direction/exposure/fog/materials and preserved effective shadow distance120000cm. Fresh8108 validates499actors/1502packages clean, all1501non-map hashes unchanged, zero unbuilt lights/primitives. MapSHA378c9e699e880f4c458e3c9b2d9545008462425f5fa2e2585e5d0248fb36637c. Ten matched before/after views and two fresh views inspected: cockpit readability improves; broad dark cliff bands, terraces/patch joins and underwater rectangles remain. Mono beach GPU+0.031–0.069ms/+31draws; aerial-0.059–+0.011ms/-14draws. Whole aerial17.149–17.185ms is not PSVR2/native90 acceptance. Audit G/docs/audits/2026-09-10-lighting-fallback retains154 SHA-verified evidence files. Bake terminal resource/exit/config restoration facts remain in G/gates/lighting-bake/cl1-current-map-1/outcome.json and audit.

**Accepted pre-bake checkpoint:** Main6cbf2aa follows scanned integration23cd161a. DeepOcean mobility-only correction saved/fresh11408, all1501non-map package hashes preserved;499actors/1502packages,mapSHA24b9923deb0392e5cbe51e90ec6c92a16d6e1f00a2c2eb8fb74ba199d11e0a16. Audit G/docs/audits/2026-09-10-deep-ocean-lighting,62-file39.71MiB verified evidence. Final native inventory:203static lighting receivers/166meshes, all channels/resolutions valid,358runtime LOD mappings total459.1914Mipix; both sea layers Movable, sky unlit,5lighting volumes, unchanged globalSun/Sky/exposure/materials. Nominal coefficient-pair full-mip storage612.255/1224.510MiB before atlas capacity/other layers; actual streaming, baked image and PSVR2 remain unproved. G/gates/lightmap-allocation/final-prebake-readiness.json and scripts/game/lighting_bake_readiness.json carry current state.

**Scanned preparation preserved:** Main23cd161a retains all12original LOD surfaces/882418LOD0 triangles, exact native basis/UV0/colour absence, new lighting/guard channels, minimum4.4376texels/m/4pxpadding. Fixed3108collision rays exact after fresh load. Beach GPU+0.1142–0.149ms, aerial-0.0896–0.0594ms, zero added draws, mono only. Nine images reviewed without new regression. Named three-mesh8192base exception and aggregate/streaming limits in RUNBOOK/audit. First FBX rounding failure retained and corrected through UnrealMCP-dispatched encoding plus native UV restoration; no gate relaxed. G/docs/audits/2026-09-09-scanned-lighting contains519-file1022.15MiB verified evidence.

**Current combined package:** G/gates/journey-package/build-environment-finish-1/archive/Windows passes BuildCookRun142.70s/native0 and strict unchanged source/cook/archive provenance:1564cooked packages,9maps,27input packages,3teleport dependencies,14newpiermeshes,51archivefiles/2,180,987,412bytes. Single desktop startup passes explorer/aircraft/cockpit readiness, no native errors; executable5596835450d7c23f4edf28fac52016ddcf3ea3bbaccdf6b21789a20392c81dc matches cockpit-fit. Both PSVR2selectors now choose this archive; dry-run passes. Current host probe: SteamVR OpenXR selected, two Sense controllers, no HMD detected. No headset session launched. Audit G/docs/audits/2026-09-10-combined-environment-package.

**Next / exact dependency:** Physical PSVR2 journey, moving stereo, target performance/memory and visual review require the connected headset and user interaction; a concise readiness question is pending in the environment task. Current startup is not a pass of the parked interactive observer or any gameplay campaign. Remaining boarding/gangway attempts require fresh fixture/provenance and real foreground conditions before launch; no blind retry. Regular cliff terraces/dark bands/patch joins and underwater rectangles still fail the brief. Preserve all exhausted caps; no AAA completion claim or relabelled art attempt.

**Combined candidate source — 2026-09-09:** Environment main now contains controls commits f95595e3/18524d28/611b99ba/702b50d3 as 464275be/85751a97/69a728df/0612b4c3. Source matched the controls branch exactly after those picks; no Content or renderer config changed. Additional source commit eaab7308 migrates the existing boarding/gangway harness to permanently hidden prompts and fresh gameplay diagnostics, retaining all physical/input/fade/obstruction checks. The native obstruction assertion requires a diagnostic sequence newer than the mapped press and the actual inserted component path, so a no-op cannot pass. Source review, editor build and focused HandsDrivePhysics, FlightGuide and PromptLifecycle tests pass; tests-1 has zero failures and one unrelated HTTP warning. Rendered-client harness execution remains pending its existing caps. The current editor/source includes the controls fixes; the fresh production review and integrated pier repair above supersede the earlier queue. The preserved no-prompts-1 package remains in the isolated playtest checkout and lacks current environment art. Current combined package, moving stereo, user visual/journey approval and spec 6.5 performance remain unproven (High VRAM target <= 6 GiB, Medium <= 4 GiB under spec 12.7). See G/docs/vr/PSVR2_NO_PROMPTS.md.


**Current native beach lightmap pilot — 2026-09-09:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-09-beach-lightmap-native/README.md). Saved unbound four-LOD beach pilot,UV2/provisional2048base. All source/render FBX checks and direct production surface preservation pass; native overlap/collapse/padding checks pass at2048/1024/512/256, minimum area densities4.976/2.473/1.215/0.583explicit. Fresh44116 verifies identical payloads,368actors/1311packages clean,then closes; original1310packages unchanged. Next remaining pier/shore/cliff UV and importance/VLM preparation, starting with invalid pier layouts. Allocation exceptions,cliff strategy,bake/fullAAA/current package/actualPSVR2acceptance remain open. No bake/art cycle consumed; C-L1 one remaining and parked caps unchanged. Earlier next steps below are historical.


**Current beach lightmap source — 2026-09-09:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-09-beach-lightmap-source/README.md). Blender MCP four-LOD UV2 derivative verified: no overlap/collapse, four-pixel padding at provisional2048/1024/512/256, all188source objects preserved, all FBX payloads/source normals exact. Native import and production allocation remain pending; no production changes. Next unbound beach import/readback through Unreal MCP, then save/fresh verification. Cliff allocation review rejects naive P05 rollout and blind spatial partitioning; density gate and >1024 exception requirements remain. Importance/VLM coverage, pier UVs, whole-scene budget and bake remain open. Unreal34916 and Blender20304 closed clean. C-L1 one remaining; all parked caps/fullAAA/current packaging/actualPSVR2acceptance remain open. Earlier next steps below are historical.


**Current four-LOD cliff lightmap pilot — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-lightmap-lods/README.md). Saved unbound four-LOD pilot with authored UV2 and corrected source build settings; fresh33908 validates all payloads,368actors/1310packages clean,then closes. Native Lightmass halves each LOD map: provisional8192base yields8192/4096/2048/1024 with minimum area densities20.529/14.463/7.883/4.356 and full overlap/padding passes. Allocation is NOT memory/VR/bake accepted. Next whole-environment allocation/memory/texture-limit review before adoption or wider preparation; retain density gate. Importer future authored-LOD defaults fixed. Prior raw tangent discrepancy is one undefined LOD0 source tangent with valid production-identical fallback; all defined bases pass. No bake/art-cycle reset; C-L1 one remains,all parked caps/fullAAA/current package/PSVR2acceptance remain open. Earlier next steps below are historical.


**Current cliff lightmap native pilot — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-lightmap-native/README.md). Saved one unbound LOD0 asset,channel2/res2048; native full overlap/padding and area density5.132texels/m pass. Exact production render basis and original UV0/UV1 preserved; raw FBX tangent mismatch is pre-existing and remains recorded FAIL. Fresh38760 confirms identical payloads,368actors/1310packages clean,then closes. Next Blender MCP preparation of three lower LOD UV channels and native import with explicit build-setting correction: current production LOD1–3 regenerate UVs/normals/tangents and lose full UV precision. Production cliff unchanged. One C-L1 bake remains; all parked caps,fullAAA,current package and PSVR2acceptance remain open. Earlier next steps below are historical.


**Current cliff lightmap source — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-lightmap-source/README.md). UV-only v4/export-v2 LOD0 pilot passes full source overlap, four-pixel padding and FBX production-basis checks;2048 minimum area density5.138texels/m, directional3.750. Original geometry/UV0/UV1 preserved. Rejected v1–v3 and first export retained. Next Unreal MCP unbound import/readback, then all lower-LOD and other affected asset UV/density preparation before production adoption. No new bake; C-L1 one remaining, EF8parked3/3 and all caps unchanged. Blender46428 closed clean. Production scene/lighting unchanged; AAA/current package/actualPSVR2journey remain open. Earlier next steps below are historical.


**Current lightmap UV preflight — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-lightmap-preflight/README.md). Read41meshes/1,701,377triangles unchanged. Five lightmap layouts exceed0..1; three pier meshes have collapsedUVfaces. InteriorCliff02_A occupies only0.14189summedUVarea for21398m2; current resolution4 is inadequate. Density-derived2048–16384figures are provisional P05 diagnostics, not allocation/minimum-density/overlap acceptance. Next Blender MCP UV-only derivative of InteriorCliff02_A preserving positions/topology/UV0/normals/originalUV1; improve packing/density and verify native before rollout. Invalid pier UVs need separate lightmap channels; foliage policy remains to check. Two retired L_Island bake attempts counted conservatively against C-L1cap3: one remaining; no current bake or EF8 reset. Editor47120 closed368actors/1309packages unchanged clean. FullAAA/current package/actualPSVR2journey remain open. Earlier next steps below are historical.


**Current lighting build-readiness audit — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-lighting-readiness/README.md). Native Sun has92unbuilt primitives across41meshes, including beach/cliffs/rocks; all92effective lightmap resolutions are4.10affected unique meshes have onlyUV0. D-G3/P1.C baked indirect requirement remains unfinished. Next current-scene density/UV preflight and bake preparation through MCP; preserve source geometry/materialUV0/normals/routes, validate foliage volume and water exclusion. Original C-L1 cap3 retained; reconcile past attempts before dispatch, no bake attempted here and no EF8 reset. Correct production map is L_IslandJourney_V1. Native19480 closes with368actors/1309packages unchanged clean. FullAAA/current package/actualPSVR2journey remain open. Earlier next steps below are historical.


**Current rock normal-map diagnosis — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-rock-normal-map/README.md). Temporary flat normals on39rock components remove detail but do not cure broad darkness; restored and deleted both unsaved diagnostic materials. Actual GeometryScript render bitangents match source across8LODs, zero opposed corners/max0.462degree; prior ProcMesh flip flag is unsuitable for handedness. Native GI method0/forward1/staticLighting1/forceNoPrecomputedfalse; production MapBuildData read unavailable, so no proof of absent bake. Next inspect unbuilt-light interactions and actual lightmap/build-data readiness through supported editor diagnostics; no fourth EF8/intensity trial. Editor44064 closed with368actors/1309packages unchanged clean. Original normal maps and all prior caps remain. FullAAA/current package/actualPSVR2journey open. Earlier next steps below are historical.


**Current shore-rock LOD correction — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-rock-lod-correction/README.md). Corrected six lower-LOD build settings in two saved shore meshes; importer now preserves source normals/tangents/full UV precision for every LOD. Fresh45972 confirms all8LODs source-correspondent: position0cm, normal/tangent component<0.004, UV<3e-8, matching winding;368actors/1309packages clean. Only2meshpackages changed; map unchanged. Broad darkness persists; this is an integration correction, not a new art variation or AAA pass. EF8 staysPARKED3/3 and prior caps remain. Next verify normal-map contribution via a temporary flat-normal control and source/native tangent handedness. FullAAA/current package/actualPSVR2journey remain open. Earlier next steps below are historical.


**Current beach shading diagnosis — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-rock-shading/README.md). Native Slate viewport Unlit is now verified by UI readback and images: rock base colour is readable; shading substantially darkens faces. Final EF8 intensity1-to3 comparison rejected for pale sand/cliffs and unresolved contrast; baseline restored, EF8 PARKED3/3. Native44420 closes with368actors/1309packages unchanged and clean. Next inspect rock normals/tangents and normal-map contribution with source/native evidence; no fourth lighting trial or fresh relabelled campaign. FullAAA/current packaging/actualPSVR2journey remain open. Earlier next steps below are historical.


**Current beach lighting diagnosis — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-lighting/README.md). EF8 lower-hemisphere fill comparison rejected and fully restored; total2/3 visual cycles. Cliff undersides lift but rock darkness remains. Attempted console unlit diagnostic is INVALID: images remain lit; no albedo inference. Native43864 closes with all368actors/1309packages unchanged and clean. Next discover and verify native viewport view-mode control before a valid unlit/material diagnosis. Preserve saved beach gravel, terrain, routes, background forest and all prior caps. FullAAA/current packaging/actualPSVR2journey remain open. Earlier next steps below are historical.


**Current beach contact checkpoint — 2026-09-08:** [gravel extension audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-gravel-extension/README.md). Saved gravel coverage at the 24 new cliff-foot rocks; existing gravel study source1/native2 of cap3. Three comparative and two fresh views show improved contacts, not AAA acceptance. Fresh41204 verifies368actors/1309packages clean; mapSHA c58a5186455bb8b9e7fa6b9186b382475ba76fcbca92ae7f1431c6e3b1c478a4. Base-pass increase0.002–0.011ms, zero added draws in mono desktop A/B; no stereo90 claim. Editors closed.

Next inspect beach-height lighting, ambient fill and exposure before selecting a correction for dark rock faces; check existing runbook budgets and preserve all parked caps, terrain, rock poses, routes and forest. Larger cliff repetition, fullAAA, current packaging and actualPSVR2journey remain open. Earlier next steps below are historical.


**Current beach/cliff-foot checkpoint — 2026-09-08:** [talus audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-talus/README.md). Added 24 existing shore-rock instances in three landward banks; EF11 total source/native2/3. Fixed and verified a positional Rotator import error before grading the source-matched views. 24 collision positives and both isolated new-rock corridor sweeps pass; added base-pass0.074–0.103ms, shadow0.353–0.644ms, +20 draws; mono whole8.233–8.344ms, no stereo90 claim. Fresh46444 verifies368actors/1307packages clean and two views confirm persistence; mapSHA f6d8bfa36a6c8dc1805e386cfea14d2671b89235d456b4bcf064086ad10fbf0b. All non-map packages unchanged. Editors closed. Dry beach near dock measures22–26m, so island shrink is not justified.

Next inspect and extend the existing beach-gravel contact study at the new rocks (its source/native1/3 remains available). Preserve all39 shore rocks, terrain, routes and prior caps. FullAAA, larger cliff repetition/dark rock palette, current packaging and actualPSVR2journey remain open. Earlier next steps below are historical.


**Current beach-stone native checkpoint — 2026-09-08:** [native audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-stone-native/README.md). Pilot rejected after two native comparisons; source/native 3/2, PARKED. Six unbound candidate assets retained; all original 1,301 packages and 344-actor world restored unchanged, no dirty assets or map save. Editor 40536 closed. Next inspect broad beach composition and cliff-to-beach transition with measured route/flight constraints before a distinct proposal. Small isolated patches do not resolve the broad empty beach or regular cliff shelves. All older caps, full AAA, current packaging and actual PSVR2 journey acceptance remain open. Earlier next steps below are historical.


**Current beach-stone checkpoint — 2026-09-08 19:40 Sydney:** [source audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-stone-source/README.md). One ground-conformed pilot is ready for native preflight: source3/3, native0/3,19,999/5,999/1,500triangles, actor[6500,-18400,0]cm. Final source is beach-stone-patch-conformed-v2; use export-v4 only. Final source reopens clean; FBX topology/position/UV/colour and<0.05degree normal-angle checks pass after fixing opposing smooth normals. Native scene remains unchanged. Earlier export revisions and failures are retained. Blender39468 is closed.

Next inspect the clean latest native baseline and empty destination, import/verify the three LODs and source textures, compile a current-CoastSand/stone blend using vertex colour R, and preview one pilot through Unreal MCP. Check native buffer/mask fidelity, sand contacts, held near/far views, dock/departure sweeps and GPU cost before saving; no wider scatter or fourth source trial. scripts/game/beach_stone_patch.json owns this bounded pilot. Full AAA, complete current package and actual PSVR2 acceptance remain open. Previous next-step statements below are historical.


**Current environment checkpoint — 2026-09-08 19:12 Sydney:** [beach contact audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-contact/README.md). Native inspection and held close view rule out the suspected wetness-height integration fault: water z=0, wetness connected to beach colour/roughness, several sampled wet bands3.3–4.9m along world Y, and smooth close contact. No retuning, save or production change;344actors/1301packages preserved, editor44780 closed normally19:08:24. Capped water/sand studies stay closed.

Next prepare a small ground-conforming beach-stone pilot from inspected CC0 Sand Rocks Small01 (Rob Tuytel/Rico Cilliers). Source is4.6266m wide, one connected sand/stone patch; supplied LODs run739469→92432triangles, so reduce and verify source shape/UVs and blend ground edges before a native trial. No authored candidate yet. Keep walking/boarding/takeoff clearances and current accepted gravel1/1. Blender37552 is stopped after the review returns to the original unchanged publisher file; its opening dirty=true is recorded, not claimed clean. Cliff material3/2 and structural3/0 remain parked; forest remains background. Full AAA/packaging/actualPSVR2 acceptance remain open. Earlier next-step entries below are historical.


**Current environment checkpoint — 2026-09-08 18:55 Sydney:** [structural audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-structure/README.md). Base-wall structural study is PARKED at source3/3, native0/3. Trial1 folds faces; trial2's safe displacement is visually insufficient; trial3 preserves the connected seam but produces rounded relief, not convincing fractured limestone. All are rejected before native import. Original accepted terrain, production map and runtime remain unchanged; saved derivatives reopen clean. Earlier material3/2, scanned-wall3/0, heightfield and cladding caps remain closed. Grove remains reasonable background; beach/cliff quality is still below AAA.

Next inspect the native beach-to-water contact from the saved beach and pier views: measure shoreline heights, current wetness coverage and water rendering before defining a candidate. Existing sand wetness controls already specify70cm top/fade, so diagnose the actual cause of the abrupt visible edge. Do not reset capped sand-base/water-absorption studies. Accepted beach-gravel source/native1/3 remains intact. Full PSVR2 journey, current combined package and actual headset acceptance remain open. Blender helper38616 was stopped after accepted-source clean reopen; no active authoring session remains. Older next-step statements below are historical.


**Current checkpoint — 2026-09-08 18:27 Sydney (supersedes earlier next-step entries):** Native cliff cycle 2 rejected; production restored. The slope blend removes diagonal ledge marks but makes the backing wall flat and pale beside scanned patches. Broad regular shelves and patch joins remain below the requested AAA quality. Source cycles stay 3/3 and native cycles 2/3; park this material study without spending the remaining trial on unchanged tuning. All prior scan, cladding and heightfield caps remain closed.

Unreal MCP preparation compiles the candidate with 8 samplers, 1582 pixel instructions and 357 vertex instructions. Four matched baseline/candidate views were reviewed. RESTORE and CLOSE pass with the original 1,295 package hashes and world bindings preserved, no dirty assets and no map save. Four V2 candidate packages and two earlier V1 packages are retained unbound for reproducibility. Editor 39376 exits normally at 18:27:14 Sydney. No runtime cost or physical headset acceptance is claimed. Main's already completed 21 focused audio-enabled tests remain the latest code validation.

Next: read-only Blender MCP diagnosis of the base cliff profile from the beach and pier, with neutral clay views and measured rim, waterline and walking-route constraints. Determine whether one continuous beach-facing wall section can lose the regular stair profile while preserving the accepted boundary and collision contracts. Document a distinct structural proposal before starting any new geometry campaign; do not relabel earlier capped overlay trials. Keep the grove as reasonable background and focus on beach/cliff quality.


**Controls integrated; final cliff source blend ready — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-slope-source/README.md). Mainbc3097b0 merges audio/control through2d1f7102 cleanly, source equal; build27actions PASS873.03s;21focused tests with audio enabled PASS, zero failures/warnings/skips. No new main headset/package acceptance. Generated irregular limestone source baked through Blender MCP to2048base/approximate OpenGLnormal. Source2 full replacement loses bedding; source3 slope/patch blend retains stratified faces and eroded ledges, selected only for native comparison. Exact geometry hashes preserved; CliffSlope.blend SHA cdbc0e1345dd72651fdeb6bf6361ce1ac8e87fb972c9ed5934dd7e5de990a398 saved/reopened clean. Blender44360 stopped; no authoring process. Source cap3/3 reached, native1/3; next implement/inspect native slope candidate and cycle2 held views, cost/save/fresh only if improved. No fourth source variation. Original production world/material remains restored; two unused native candidate assets retained. Forest work deferred; fullAAA/PSVR2 journey and prior caps remain open.

**Cliff native projection cycle1 rejected/restored — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-native/README.md). Native material compiles with world-aligned colour/normals and preserved tint/depth chain; two isolated assets created, no map save. Four held comparisons sharpen detail but show diagonal ledge bedding and persistent masonry repetition/regular shelves; insufficient overall improvement. RESTORE/CLOSE pass with all original1,295 package hashes, world, foliage and bindings preserved; two unbound candidate materials retained,1,297 packages total. Editor17200 exits. Source/native cycles1/3 each; no runtime-cost or production-save gate claimed. Next source revision must address ledge material content and repetition before another native cycle; do not repeat unchanged mapping/strength tweaks. Controls completed audio/control73eaac39 with evidence2d1f7102 in isolated branch, not yet merged; plan coordinated integration/build/tests. No headset running; GPU returned by controls before this native comparison. Forest detail deferred; old cliff caps remain closed.

**Cliff source colour comparison — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-source/README.md). Blender MCP compares two-axis and three-axis mapping on all five unchanged production cliff meshes, four held renders. Tile19.0114m/tint/light match, normal maps disabled for colour isolation. Three-axis mapping reduces ledge stretching/ghosting but repetitive texture and regular shelves remain; no AAA/native parity claim. Source cycle1/3, native visual0/3. Derivative CliffProjection.blend saved/reopened clean, SHA564670c7eb80b31732e249cfbefa9c768533137032abcf7813b71d5bcdf2d821; original source unchanged, positions/topology verified. Blender40236 stopped after clean save; GPU handed to controls task for focused audio/flight tests at17:31Sydney. Wait for returned handoff before native material comparison. Forest detail deferred; prior cliff caps unchanged.

**Main validation and cliff inspection passed — 2026-09-08:** [receipt](../../../seaplane-vr-game/docs/audits/2026-09-08-main-handoff/README.md). Main's rebuilt modules pass17/17 Journey and PromptLifecycle tests, zero failures/warnings/skips. Native editor45864 confirms the reviewed controls constructor adds only CockpitControls to the prior observed world; every other field and all1,295 native package hashes remain preserved. Current cliff graph inspection passes, confirms the projection/normal concern, and creates no art candidate. Native CLOSE passes and editor exits normally17:21:10Sydney. GPU released for Blender MCP source-material review on existing cliff geometry. Source/native visual cycles remain0/3; forest detail stays deferred. Earlier pending-test/editor statements below are historical.

**GPU handoff and remote save — 2026-09-08:** The user ended the floor-reset-1 headset test; controls closed renderer46372 normally and bootstrap39440 exited. This task independently finds no SeaplaneVR processes and claims the GPU for main focused tests, then cliff inspection and coordinated Blender material review. GitHub main is verified equal local G7fb901cb, including all saved environment assets, the controls merge, build evidence and companion repository bundle through S05bdf17. An initial GH008 rejection was resolved by explicitly uploading the checksum-verified updated70MB bundle; the retry passed. Main focused Journey plus PromptLifecycle tests are now running in session91307 (editor37896); results are pending. No cliff candidate or visual cycle has been used. Earlier statements below about an active headset/upload are historical.

**Current visual priority — 2026-09-08:** The user expects little time among the trees. Keep the grove reasonable as background and direct art work to AAA beach and lagoon cliffs, judged from walking, pier and aircraft views. Further forest planting and close-grove/fade work are deferred; performance and the full Unreal/PSVR2 goal remain open.

**Main editor rebuild passed — 2026-09-08:** G source4eb2c0f9 builds61/61 actions, native2030.65s, finished16:39:06Sydney. [Build receipt and module fingerprints](../../../seaplane-vr-game/docs/audits/2026-09-08-main-editor-build/README.md) retain25C4305 and1C4996 warnings. Controls branch17focused tests are independently read as passing; main's newly built modules still require focused checks after headset handoff. No editor/automation/Blender session opened; no native art change. Live test39440/46372 remains preserved. Main Git/LFS upload is still active; verify it before any follow-up checkpoint push. The next art operation remains cliff INSPECT after focused checks and GPU release, source/native cycles0/3.

**Cliff projection preparation — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-cliff-projection/README.md). The original shader uses A/B as XZ/YZ projection directions; matching textures are intentional, not evidence of a binding fault. Native RockWorldScale implies a19.01m mapping period, not a measured source scale. Prior graph/code expose stretched ledges and a normal-basis concern; a new read-only native inspection is prepared but not executed. No cliff candidate or new art cycle yet. Both authoring launchers now refuse to start over a live SeaplaneVR process; live refusal checks passed. Controls owns the GPU for the current replacement headset test. After verified release: native graph inspection, Blender MCP material review on existing cliff geometry, bounded beach/pier comparisons, cost and saved persistence only after visible improvement. Keep forest work deferred and old cliff caps closed.

**Beach gravel transitions saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-beach-detail/README.md). Blender MCP reviews a measured 3 m coastal gravel source; Unreal MCP blends it around fifteen existing shore rocks. One beach material binding and five new assets are saved, source/native cycle 1/3. Five matched views improve close ground detail; three fresh views confirm persistence. Fresh editor 44988 verifies 344 actors, 1,295 package hashes, clean assets and all foliage policies. All 1,289 previous non-map packages and six unrelated edits remain unchanged. Added base-pass cost is 0.159–0.161 ms with no extra draw calls; this is a desktop measurement, not headset acceptance. The wider beach, cliff repetition/joins, water and aircraft still need substantial work. Next: inspect the main cliff material projection and source scale; both rock colour channels currently use the same generated limestone image, and both normal channels use the same normal. Use that evidence to define a backing-material correction, preserving routes and existing geometry while retaining all parked cladding/scan/heightfield caps. Do not repeat the completed beach comparisons or return to forest detailing.


**Low shrubs and ferns saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-understory/README.md). Blender MCP prepares four shrub and four fern variants; Unreal MCP saves 24 shrubs and 56 ferns in eight groups across five patches. Source cycle 1/3, native cycle 1/3. Six matched views show improved close vegetation; two obstructed distant grove views are excluded. All 16 native mesh levels pass position/topology/UV/normal correspondence, both materials compile, and fresh editor 41964 verifies 344 actors and 1,290 packages clean. All 1,270 previous non-map packages, routes, tree/grass policies and six unrelated edits remain intact. Map SHA256: `493c1bd078e49e2cb244efc5d85371bdac55561f3193d1d8c5b36b38135764dc`. Twelve 240-frame visibility controls measure added grove GPU cost of 0.015/0.144/0.204 ms; shore +0.008/+0.226/-0.112 ms. Whole-scene GPU time is 18.803–18.863 ms in the grove and 8.326–8.610 ms at the shore on RTX 3070/D3D11 SM5/mono; native 90 Hz and stereo remain open. Original sources remain intact; both editors exit normally, last 09/08/26 14:26:20 Sydney. 233 payloads totaling 142,841,918 bytes are archived and hash-verified. Whole environment remains below AAA: broader forest, limestone, ground transitions, water motion and aircraft/cockpit still need work. Current combined package and full PSVR2 journey remain open. Next: improve the rock-to-sand ground transitions around the three shrub patches with a bounded native material/contact study. Inspect current surface bindings and root/contact views first; preserve existing plants, terrain, collision and walking/boarding routes. Then review moving plant readability and fade before wider planting. Keep understory source/native cycles at 1/3, floor cycles at 2/3 and all prior canopy/cliff caps; do not repeat passing import, timing or fresh checks unchanged.


**Forest floor and root contacts saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-forest-floor/README.md). Blender MCP identifies the grove's untreated RearRidge surface, previews a 2.3m scanned leaf-litter tile, and blends the existing crown's pale ground skirt below local12cm. Unreal MCP prepares six assets and changes only four terrain material slots plus the existing64-crown trunk slot. Source2/3, native2/3; first native preview is too pale because the16-bit sRGB PNG is imported as RGBA16 linear. Explicit8-bit sRGB conversion preserves decoded source colour within max0.002517/mean0.000328; second native preview improves detail and root contacts across eight held views. Two preparation API failures are retained and corrected before scene mutation. Twelve240-frame material A/B captures give added close-grove GPU medians0.1725/0.2959/0.14085ms; plateau +0.26525/-0.08090/+0.07830ms. Whole candidate17.344–17.488ms grove,8.182–8.465ms plateau, RTX3070/D3D11SM5/mono; no native90/stereo claim. Saved map a60cdfbe50a5a20456764d0e1a635f068260d0aac8f80992ee48c90faecd7d4a,336actors/1271packages; all1264previous non-map bytes, geometry/collision/routes, tree poses/LODs/foliage shading and six unrelated edits remain intact. Fresh25876 verifies the saved world, materials, texture settings and all bytes clean. Original terrain/crown sources unchanged. Coarse forest, limestone joins, undergrowth, lighting/water motion, aircraft/cockpit and AAA/current combined package/fullPSVR2journey remain open. Next independent environment item: varied low understory and natural ground transitions in the shore-to-pier/rim views, using a reviewed licensed small shrub/ground plant source before native placement; preserve routes and measure added cost. Prior canopy and cliff caps remain closed; no unchanged floor retune, fourth canopy render, broad crown rollout or repeated passing audit.


*Read `GAME-PLAN.md` first. Update this file after every item, before starting the next. This
file, not the conversation, is the memory across sessions and compaction.*

ACTIVE: root01a08190 / task 01a08190-2661-7253-975b-068f6b20dcb2, 2026-09-09T01:12+10:00, owns environment continuation in G/main and S/GAME-STATE after verifying prior environment owner idle. GPU handoff received 2026-09-09 10:07 Sydney; combined build and focused tests precede native authoring. No new visual or bake cycle yet. The current top checkpoint supersedes older queues and PIDs. Preserve all parked caps and the full AAA/playable/PSVR2 goal.

Beach gravel commit: G `e1d5c567`. Archive: 126 payloads / 153,185,628 bytes; ZIP `96ac598d82ea1706d3ecbac2b996fd055c527ac48d2a213fbbac813123412948`. Final fresh editor closes normally at 15:01:16 Sydney.

Understory commit: G `cda428b6`. Archive: 233 payloads / 142,841,918 bytes; ZIP `588b7ac8e528d6a0b3ef142a438932ec813943a5b3a5489cb63512fa5b7b4b20`. Fresh saved map and normal editor shutdown verified at 14:26:20 Sydney.

Forest floor commit: G `5c47d505`. Archive: 229 payloads / 899,808,843 bytes; ZIP `4142bd87f1801ade457c2314683c410b3cfbe2ea757af47cecb3d91036f94fa8`. Both Unreal editors exited normally, last at 13:34:17 Sydney. No engine is left open.

Checkpoint commits: G `fe2193f7` (saved grove distance policy and audit).

Far-canopy audit commit: G `22b3984e`. Archive: 154 payloads / 169,079,325 bytes; ZIP `23e85de82fa56f352104c728bf02c7e2aae4868de6cba0befe9651e84c8a7fec`. Both Unreal editors exited normally; last at 12:39:19 Sydney.

**Distant canopy trial closed — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-crown-far/README.md). Blender source cycle 2/3 rejects five intersecting projection cards (848 triangles). Unreal native cycle 3/3 uses the installed hemisphere baker on copied materials/mesh, preserving exact render buffers for four near levels and appending an eight-triangle far level. Three matched distant baselines and eight candidate views expose pale/washed-out crowns at 250/500m and overhead; reject without cost/motion acceptance. The output-path repair and retained empty LOD sections are recorded. MCP restores the saved grove/scale0.2 and all 336 observations; nine generated assets are byte-archived, checked for external referencers and removed. All 1,265 production packages, renderer configuration, six unrelated edits and 136 installed plugin files remain unchanged. No fourth native canopy trial or cap reset. Next independent environment item: forest-floor material scale/variation and trunk contacts on the existing terrain; inspect bindings and Blender UV/geometry, preserve roots/collision/routes, then a bounded material/ground-cover study with player/wide review and cost only if visually improved. Broader forest replacement, cliffs, AAA, current combined packaging and complete PSVR2 journey remain open.

**Coastal grove distance policy saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-crown-distance/README.md). Nativecycle2/3 changes only the64-crown HISM LOD distance scale1→0.2. Source1/3, geometry/material/source bytes unchanged. Installed5.8.2 source/currentbounds predict old57/125/309m transitions; forced-last control supports earlier transitions, then forcedLOD restores0. Eight held views and12reviewed frames from52 moving captures30.46–180m preserve close detail/distant silhouette with less pale noise. Initial30m view is partly occluded by original coarse foliage; no continuous/stereo claim. Paired240-frame visibility costs drop from6.32–6.37ms to1.4945/1.58415/1.5186ms; whole scene15.749–15.851ms on RTX3070/D3D11SM5/screen100. Different editor processes, same held80m protocol; no wholeforest/native90 acceptance. Fresh46224 explicitly verifies0.200000003 and all other HISM LOD policies,336observed actors/1265packages clean, all1264non-map bytes and six unrelated edits preserved. Mapfceb7845b4f60204334854f1fa3263f6574b6e10c29bcbcea95b7581a7b4f666. Both editors normal exit, last11:41:46Sydney.229payloads/214420937bytes archived, ZIP5044440f65c4a928f9610c24cdddeda87479693c1445c67cad5e3a18739be0f4. Next preserve near geometry and scale0.2; use Blender MCP to prepare a substantially cheaper far-canopy representation because currentLOD3 still has29328triangles. Source-baked silhouette/depth/overhead coverage should permit far lower geometry cost. Review source before the remaining third native cycle, then native far held/moving views and cost before any broader forest replacement. No reset of broadleaf source/native counters or prior parked pine/cliff caps. No repeat of passing policy/source/import/readback/fresh checks unchanged. AAA/current combined package/PSVR2fulljourney remain open.

**Coastal broadleaf grove saved — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-broadleaf-forest/README.md). Blender MCP source1/3 and serial Unreal MCP native1/3 save64 original-tree replacements around [8000,-23000]cm, preserving roots/quaternions/heights, saved64pines, routes and other scene fields. Four native render geometry/UV/normal/role checks PASS; fourteen prepared assets,336actors/1265packages, all1250previous non-map bytes and six unrelated edits preserved. Map26476ddfa8451beb9dcd5fa486e64826f291b3d2786846f5847908ec73b6a763. Eight native comparisons improve textured branching trunks/individual leaves; overhead remains noisy/pale with tiled ground and original small trees. Fresh44892 checks all saved observations/native bytes clean, and two fresh views confirm appearance. Six240-frame visible/hidden captures at80m measure6.375/6.320/6.364ms incremental GPU, whole scene20.610–20.639ms, RTX3070/D3D11SM5 editor. This is too expensive for broad rollout; no stereo/native90 or full-forest claim. Full restoration passes; three Unreal editors close normally, last11:04:31Sydney. Blender38512 explicitly stopped after saved/clean inspection. Initial source-specific scale guard failure preserved; independent planner enforces original native height, oldpine gate unchanged. Next preserve near geometry and prepare a cheaper distant representation under remaining source/native cycles, guided by current LOD/screen-size facts. Review held80m/far moving silhouette and temporal noise, then incremental GPU cost; actual per-instance selected LOD is not yet identified. No repeat of passing source/import/buffer/fresh campaigns unchanged; prior pine/scanned-wall/limestone caps stay parked. AAA/current combined package/full PSVR2 journey remain open.

**Scanned east-wall source campaign closed — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-scanned-wall-source/README.md). Three Blender MCP source attempts are rejected: full Coastal01 contour stretch distorts, intact five-mass assembly is buried, final seven-mass upright assembly leaves separate slabs and open joins. Backing-hidden null identifies burial/gaps. Source3/3 PARKED; native0/3, no export/import/scene mutation. 95 payloads/234739513bytes archived and hash-verified, including original Rock Face01/02 files and maps, saved blends, eleven source images, raw failures and helpers. Rock review/assembly saves retain dirty=true; scoped geometry/UV/normal/transform/camera reopen equality is recorded without a clean-state or full-graph claim. Native map22c926bb/config6edc2cba/current335actors1251packages and six unrelated edits preserved. Next qualify an independent forest representation that improves original coarse crowns while preserving prior pine/EF3 caps. Source silhouette and density first, then bounded native held-view/cost review with current roots/routes. No fourth scanned-wall trial; the cliff outcome remains open.

**Limestone source studies closed — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-limestone-source/README.md). Blender MCP44128 inspects the current EF7 source and licensed Coastal Cliff01. A separate connected42x27m Rock06 surface study has140868vertices/280200triangles. V1 has repeated texture/mottling; V2 has smooth regular bands; V3 still resembles constructed stone. All three are rejected, source cap3/3 PARKED, zero native visual cycles/imports. Ten source images are reviewed, including the initial exposure-3 preview and its explicit daylight correction. The final study is saved/clean; exact owned background Blender44128 stopped09:23:35Sydney. 56 payloads/144632749bytes archived, including three blends, scanned surface maps, scripts, requests/results and pinned CC0 provenance. Current EF7 source, map22c926bb, shadow config6edc2cba and six unrelated edits preserved. No Unreal launched during these studies. This is rejected source evidence, not delivered art. Next evaluate a complete scanned cliff representation whose large forms remain real geometry. The inspected Coastal Cliff01 may supply relief, but its92m-wide/10m-high aspect and dominant undercuts require a coherent whole-wall design. Review a small source example with corner, shore and ridge joins; define any collision/root migration before a native replacement. Do not make a fourth procedural heightfield study, retune the parked cladding or flat edge extensions, or repeat completed shadow/substrate cost controls. Keep the current world until source quality and held native player/wide views improve it. Then address the coarse forest. Use Blender MCP and serial Unreal MCP; preserve existing source/native caps.

**Shadow policy saved and fresh-verified — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-shadow-policy/README.md). r.Shadow.LODDistanceFactor.CascadeScale=1 reduces paired boarding whole-scene GPU medians by 2.985/2.964/2.947 ms (about 23%); candidate 10.009–10.062 ms on RTX3070/D3D11/SM5 monoscopic editor, screen percentage100. Six matched views preserve close/wide shadow shape and two fresh views confirm appearance. Forest shadow controls attribute 4.478–4.526 ms to 18,303 original instances and 0.949–1.069 ms to 64 corrected pines; these separate effects are not additive. All335 actor observations/1251 Content bytes/six unrelated edits preserved; only the sun Color memory address is normalized across processes. Config SHA6edc2cba849373e82f5c195aee5755ffccfd054e3a2672cf5846d29c74e4b69f; map22c926bb5fae946448db231c44fb07e2b9c009d87a236d0933910f3fe00c77dc unchanged. Fresh40716 loads the setting automatically; both editors close normally, last08:50:10Sydney. 154 raw payloads archived, including initial truncated/locked CSV failures. Visual policy1/3 saved partial. AAA/moving cascade transitions/stereo/native90/current combined package/full PSVR2 journey remain open. Next author a coherent limestone surface in Blender MCP, using the current EF7 shell and measured scan joins as source constraints. Inspect the source, define a continuous geological representation with irregular strata and relief, and review a small textured source section before any native replacement. This must address the underlying surface; the parked cladding and flat edge-extension approaches remain closed. Preserve shore/boarding/departure clearance, collision and vegetation grounding; record any required source migration before mutation. Once a source candidate is credible, import through serial Unreal MCP, review held player and wide views, and save only visible improvement with fresh persistence. Maximum three native visual cycles for a documented independent solution. Then address the coarse forest. Do not repeat completed shadow/substrate timing or unchanged persistence campaigns.

**Shore cost/motion complete — 2026-09-08:** [shore cost audit](../../../seaplane-vr-game/docs/audits/2026-09-08-shore-cost/README.md): At the pier, corrected-minus-previous GPU median differences are +0.077/+0.030/+0.016 ms; at boarding +0.019/-0.026/+0.031 ms. Corrected whole-scene medians are 8.698-8.761 ms and 12.921-12.958 ms respectively. Boarding ShadowDepths is about 10.3 ms. RTX3070/D3D11/SM5 monoscopic editor, screen percentage 100; no native 90 Hz/stereo acceptance. A successful 53-image camera sequence retains the continuous shore finish but exposes uniform water, repeated cliffs and simplified aircraft. Initial camera precision failure is excluded; constructed-native-pose readback passes unchanged tolerance. Two cost runs were not repeated. All 335 actor observations, 1,251 native package bytes and six unrelated edits remain unchanged; no visual cycle used. Map 22c926bb5fae946448db231c44fb07e2b9c009d87a236d0933910f3fe00c77dc. Editor 25404 exits normally at 08:03:04 Sydney. Next inspect the directional-light cascade policy and native shadow-casting component groups at boarding through Unreal MCP. Then run a bounded same-view shadow attribution control with full restoration of bindings, shadow flags, camera, Game View, CVars and package bytes. The 10.3 ms ShadowDepths measurement identifies a pass, not a responsible actor. Use that evidence to define the larger cliff/canopy source redesign while preserving nearby contact shadows and all parked visual caps. Do not repeat the completed substrate comparisons or camera sequence.

**Shore material continuity saved — 2026-09-08:** [Shore continuity audit](../../../seaplane-vr-game/docs/audits/2026-09-08-shore-continuity/README.md): The angular lagoon colour patches are corrected. A native water-hidden control exposed the beach/seabed material border; four adjoining substrate components now reuse existing MI_CoastSand. Six matched close/wide views and three fresh views show a continuous finish. Fresh editor 9996 verifies 335 actors, zero dirty packages and all 1,251 packages; only the map changes, with all 1,250 non-map bytes and six unrelated edits preserved. No new assets, water shader, geometry, physics, cockpit or control changes. Map 22c926bb5fae946448db231c44fb07e2b9c009d87a236d0933910f3fe00c77dc. Both owned editors exited normally. Binding correction cycle 1/3; EF1 depth absorption remains closed 3/3. AAA, moving stereo/native 90, current combined packaging and full PSVR2 journey remain open. Next measure the four corrected substrate bindings' incremental GPU cost at held pier/boarding views and review the shore in motion. Use bounded serial Unreal MCP original/corrected comparisons, preserving and restoring current bindings, camera, Game View, CVars and every package byte. Shader statistics of 1,398 pixel instructions, 357 vertex instructions and 11 samplers are not frame timing. Refresh water diagnostic material scope before broader native null-mode acceptance. Do not repeat successful seam/binding/persistence work. Then address the larger cliff/canopy visual gaps with an independently evidenced solution; preserve parked caps.

**Aircraft fittings saved — 2026-09-08:** [Aircraft fittings audit](../../../seaplane-vr-game/docs/audits/2026-09-08-aircraft-fittings/README.md): Thirteen aircraft render fittings now have shaped supports and mounts, paired float braces, dark float finish, wood propeller finish and a thin framed windscreen. Blender MCP source/export and serial Unreal MCP import/material/scene checks pass. Cycle 1/3 is saved and fresh-verified: 335 actors / 1,251 packages, zero dirty packages, all 1,233 previous non-map bytes and six unrelated edits preserved. Revised source has 13,772 triangles; native positions/UVs are exact and rendered normal error is at most 0.0039371. Only thirteen mesh/material assignments change; physics, cockpit, controls, pivots, traversal and gangway observations are unchanged. This is a partial visual improvement; the aircraft and whole environment remain below AAA. Map 1a5befb783bf10af39c4c3de4a9312f1500879652cbae355da0c93a610e051f1. Fresh editor40460 exited normally at07:07:22Sydney. Next diagnose the hard-edged water colour patches around the pier/aircraft. Inspect current material/depth inputs, surface geometry and bindings through Unreal MCP, then use one bounded control to establish the cause before editing. Preserve the physical water provider, wave/MPC parity, saved art and boarding contracts. Define any correction and its maximum three visual cycles before mutation; save only improved held player views and verify persistence. Keep fittings/red finish 1/3, EF6 pier 2/3 and finalforest/EF3/EF4/EF10 parked 3/3. Do not repeat successful source/import/readback/fresh campaigns unchanged.

**Aircraft exterior saved — 2026-09-08:** [Aircraft exterior audit](../../../seaplane-vr-game/docs/audits/2026-09-08-aircraft-exterior/README.md): nine red render parts now have shared 4K paint, panel seams, fasteners and roughness variation. Cycle1/3 is saved and fresh-verified with 335 actors / 1,234 packages and zero dirty packages. All 1,220 previous non-map bytes and six unrelated edits are preserved. Original vertices/pivots are exact; six old triangulations differ and identity remains FAIL, with separate sampled surface evidence below 0.017339 cm. Prepared-source/native topology, UVs and normals pass unchanged limits. Physics, cockpit, controls, traversal and gangway observations are unchanged. The change is a modest close-range improvement; basic unpainted fittings and overall silhouette remain simplified. AAA/stereo/native90/current combined package/full PSVR2 journey remain open. Map e0087e166818f35cfa41911bf6d58fa717785edb45be3c584a7f9f6eb25f31b7. Fresh editor 45624 exited normally at 06:22:43 Sydney after exceeding the initial 20-second close observation. Next inspect current PropHub, floats, struts/pylon and windscreen against the accepted Blender source and native material/geometry facts. Define one coherent construction/material candidate before edits, at most 3 native visual cycles. Preserve collision, mass/inertia, control pivots, interaction anchors, cockpit and boarding. Use Blender MCP and serial Unreal MCP; require source/bounds/material correspondence, held pier/boarding/exterior views, visible improvement before save and fresh persistence. Do not repeat the successful painted-source/import/readback/fresh campaign. Keep the red-finish cap 1/3, EF6 pier 2/3 and finalforest/EF3/EF4/EF10 parked 3/3. Larger cliff/canopy/water gaps remain open.

**Pier structure saved — EF6 cycle2/3:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-pier-structure/README.md). Blender MCP authors posts/cross-beams/stringers/knee braces/fasteners; one new native mesh has3LODs2,672/1,456/624triangles and reuses existing wood/metal. Six matched native views show clearer construction; two final fresh views confirm appearance. Geometry stays below114cm within fixed deck footprint; original walking/query/physics and six gangway bindings preserved. Source export1 normal drift is corrected with exact custom corner normals; all native positions/UVs/roles/winding pass, rendered normal error<=.003935. Serialized FBX sRGB colours match8bit storage; no source-linear float identity claim. First native colour getter unavailable; public Geometry Script copies succeed. Fresh1 catches default collision inheritance; explicit NoCollision profile repair persists in fresh41264 with335complete world observations/zero dirty/all1221package hashes. Two repair comparisons first rejected the intended profile/response changes; raw failures and executed helpers retained, no visual cap increment.1219prior non-map bytes/six unrelated files preserved. Final map65755ca518497f7a0beef9c929f9c0b0e0027d1e7895b7f539c362992c05932e.166payloads archived/hash-verified. Old pier mutation tool is superseded by pier_structure.json; no unchanged source/import/fresh campaign rerun. Next inspect aircraft exterior/source and define cosmetic improvement scope preserving physics, control pivots, anchors and boarding. AAA/stereo/native90/current combined package/full journey remain open.

**Final canopy trial closed — PARKED3/3 (pier queue below subsequently completed):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-pine-forest-final/README.md). Seven held views/48native30–180m samples show detached distant foliage patches and weak silhouettes. Candidate64-group GPU contribution improves to1.070/1.101/1.082ms versus historical1.724/1.734/1.803ms, but appearance rejects it. Serial MCP restores oldmesh/tint/poses and saves; fresh38416 passes complete334world observations, clean state and zero rejected-mesh referencers.1219non-map bytes unchanged, total1220; restored map53383d973a6fa25e238084d533f26390f61ffef9ddf217f3ca59fddcedc19354. Both editors exit normally.180payloads archived/hash-verified. Guards close new trial mutations; no cap reset or broad rollout. Next EF6 pier structure/detail second candidate; preserve walk/boarding contracts. Whole AAA/stereo/native90/current package/full journey remain open.

**Historical distant pine native preparation (final trial supersedes its queue):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-pine-cluster-native/README.md). Serial Unreal MCP saves three4K BC7 atlases, compiled per-instance world-normal foliage material and five-role four-LOD mesh36,184/24,234/2,352/1,262. Manual screens[1,.4,.15,.05] are unreviewed. Four readbacks match positions/UVs exactly and rendered normal error<=.003937; local polygon groups are correlated to independent rendered sections by every native triangle. Initial global-slot assumption failed only the source-group check; corrected verifier passes unchanged limits/assets. Fresh34420 audit passes after moving texture compilation barrier after all texture loads; first32px fallback receipt retained. Ninetyraw/source/process payloads archived. No level referencers or scene edits; no native visual/cost acceptance. ProfilePREPARED_UNASSIGNED pins5packages and closes import/material mutations. Next extend the existing64tree trial guard for five roles and all1220packages, preserving poses/heights/routes; consume only its final third visual cycle. Restore saved partial if appearance/cost do not improve, then independent shore/pier/aircraft work. Full AAA/stereo/native90/current package/journey open.

**Distant pine source checkpoint:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-pine-cluster-source/README.md). Blender MCP derives80 spatial foliage groups/240planes in three4K atlases. V1's18groups were rejected; V2 reduces large sheet artifacts and retains a fuller distant silhouette but remains provisional. LODs36,184/24,234/2,352/1,262; close arrays exact and whole distant branches retained. Four five-slot FBXs/UV0+UV1/normals/roles pass serialized readback; final source reopened clean.1,038payloads archived including failed controls. No native import or cost/appearance acceptance. Source helper mutations disabled. Next prepare fifth native material, correct instance/object-space normal transform, alpha mips and LOD section/threshold guards. Old frozen four-role guards do not cover this candidate. Only after preparation passes use the same64-tree trial's final third cycle; restore saved partial if it fails and advance independent shore/pier/aircraft work. All1215native bytes/six unrelated files preserved.

**User-directed next priority — environment finishing:** Qualify an independent forest representation that improves the original coarse crowns. Preserve the parked64-pine and distant-cluster caps. Review whole source silhouette/density before native preparation, then a bounded native comparison at fixed close/wide views with original roots/routes and measured cost. Scanned-wall source3/3 is now parked; full cliff and AAA outcomes remain open.


**Current environment review:** [saved views and gaps](../../../seaplane-vr-game/docs/audits/2026-09-07-environment-status.md). 335 actors / 1,251 packages remain current. The jagged beach/seabed colour border is corrected; water motion/shore contact, cliff joins, coarse forest and aircraft silhouette/cockpit still fall below AAA. Photos are style/rough shape only; scale is flexible. Current package/full PSVR2/native 90 acceptance remains open.

**Latest diagnostic checkpoint — 2026-09-08:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-08-pine-motion/README.md). D3D11/SM5 RTX3070 editor at2038x788, screen percentage100: whole-scene GPU medians18.47/20.26/19.58ms at30/80/180m. Three80m visible/hidden comparisons of only the64-tree HISM add1.724/1.734/1.803ms. No per-tree or whole-island scaling inference.46serial native captures over1179engine frames document thin crowns/old-forest boundary; image sampling~1.5fps cannot prove transition smoothness and actual selected per-instanceLOD remains unobserved. High-resolution screenshot attempts were excluded after Slate reentry/compile stalls; ordinary MCP viewport capture succeeded. Camera/GameView/throttle/CVars/visibility and full world restored. No Content/config save, trial2/3 unchanged,139raw payloads archived. Do not rerun unchanged diagnosis/source/import/persistence checks. Native editor39300 is closed; no GPU/session approval remains pending.

**Pine native preparation saved and fresh-verified (G9a1bb4f9, 2026-09-08):** [native audit and Unreal comparisons](../../../seaplane-vr-game/docs/audits/2026-09-08-pine-material-native/README.md). Six unassigned assets: four source-aware compiled materials, sRGB4096 mask, four-LOD mesh36184/24234/7762/2082triangles. All four native topology/roles/winding/positions/UV readbacks pass; render-normal error at most0.003937. Fresh44084/43300 reproduce mesh/material/texture/reference facts with333actors/zero dirty; all1211package hashes persist,1205prior bytes and six unrelated files unchanged. New mesh has no referencers; production forest unchanged. Static Mesh Editor comparison removes broad flat branch patches; island lighting, whole-crown/distance/moving LOD/stereo/GPU quality remain open. The first fresh mask check failed before reporting values; a compilation barrier and diagnostic values were added, retry and another fresh session pass without asset edits or relaxed thresholds.118evidence payloads archived. Preparation mutations are disabled; do not repeat successful source/import/readback/persistence work. Prior [source checkpoint](../../../seaplane-vr-game/docs/audits/2026-09-07-pine-material-source/README.md) remains immutable evidence. No new production visual cycle or AAA acceptance; record the subsequent foliage scope before placement, preserve parked caps.

**Final EF3 transition rejected; restoration verified (Gfe314eb0):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-cliff-transition/README.md). Source extension preserves original scan geometry/UV/normals and adds23,980triangles (+2.7175%). Initial unfolded atlas fails textured CPU review; V2 isolates new faces for native three-axis limestone. Material compiles;3meshes have4LODs/two role sections. Native cycle3/3 exposes broad dark flat undersides and hard vertical patch sides; rejected and restored, no candidate clearance/flight claim. Fresh22324 matches all333original actor observations and clean saved state.1205packages:1200earlier bytes unchanged, map reserialized after restoring,4candidate assets with no external saved referencers. All1205fresh bytes/six unrelated files preserved. Camera/Game View restored, all root engines closed22:46:23. Exact finished-test35944/42860 closed22:04:25 with user authorization; controls checkout/package untouched. Profile/tool now refuse new mutations. EF3 joins EF4/EF10 parked3/3. Next native source-material parity for the repaired pine, then a recorded later visual pass, not a renamed fourth trial. AAA/current combined package/actual PSVR2/native90/full journey remain open.

**Canopy source diagnosis and branch repair complete (Gda869c94):** [source repair audit](../../../seaplane-vr-game/docs/audits/2026-09-07-pine-branch-repair/README.md). Matched original/rejected/repaired CPU views prove the broad branch patches are conversion geometry, reproduced before Unreal. Original bark maximum triangle area0.003973m² versus rejected0.482392m²;46 reduced polygons have samples more than5cm from source. Four corrected LODs preserve whole source branches and all other role geometry/UVs. Triangles36,184/24,234/7,762/2,082; free float corner-normal storage passes unchanged tolerance (max2.981e-8), and serialized FBX indices/normals exactly match source. Saved blend reopened; three failed pre-save normal attempts retained, no gate weakened. Missing Col/ramp/box-blend properties now captured. All root Blender processes closed21:22:36Sydney;56 evidence payloads archived. Not imported into Unreal and not a new native visual cycle. EF10/EF4 remain parked3/3; hold source correction for a recorded subsequent visual work pass with native material/LOD/stereo review, not a renamed fourth attempt. Next independent unfinished cliff integration uses current EF7 geometry; grass distance quality remains open.

**Earlier cliff join diagnosis (G4ce0e989; superseded by final transition review above):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-cliff-integration/README.md). Blender MCP inspects the current EF7 source:14,306open-boundary vertices all project to backing;3,666sit more than0.5m toward the lagoon, maximum4.795m. The6m geodesic taper stopped on the first scan before any mesh mutation/save/export:3,019face normals rotated by at least90degrees. The follow-up array calculation finds no new degenerate triangles and four radial sign changes on nearly tangential faces; rotation alone does not prove a fold. Conservative guard retained; candidate not accepted. Original74-object source remains clean/byte-identical, candidate directory absent. Rejected helper is fail-closed,24raw/source/process payloads archived, six unrelated files preserved. Blender22100 closed21:42:47Sydney. EF3 native cycles remain2/3; next source transition should preserve original scan relief, then native review/clearance/persistence when GPU access is coordinated. Full environment/VR acceptance remains open.

**Historical low-grass source checkpoint (Ge01198c; superseded by EF12 below):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-groundcover/README.md). Five licensed Grass Medium02 static clumps,15.7-40.3cm high, authored via background Blender MCP42656 while controls owns Unreal.20 FBXs/four LODs per variant preserve whole blade geometry and exact surviving UVs; source normals differ at most0.00336 per component after reconstruction. All bounds/triangle/material/unit checks pass; saved source reopened. CPU-only contact sheet shows distinct wispy clumps without visible rectangular atlas patches; diagnostic actors discarded and Blender closed. Source material's nested Value0.49999991 must carry into the native recipe; native shader/tangent/LOD/stereo equivalence remains unverified. Initial addon readiness and changed Blender5.2 modifier-property API failures retained. All1181 Content/six unrelated files unchanged.0/3 native visual cycles. Resume EF11 rock placement first on controls release, then source-aware grass material and small HISM groups around rocks/tree roots; preserve route and inspect fresh pixels. This does not pass the AAA gate.

**EF12 grass saved and fresh-verified (map baseline G2f920d84):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-groundcover/README.md). Ten packages, five four-LOD meshes, source-aware masked foliage material,581clumps/5HISMs. Fresh45196 asset/scene audits PASS:333saved observations,581poses, native shader/LOD facts, public bounds, zero dirty packages. All1201native package bytes and6unrelated files unchanged after exit. Legacy private cluster counters remain unavailable; no bypass or tree-inspector pass claimed. First distance approach crosses a ledge and is excluded; clearer approach shows grass at5m but little at20m, before35–45m fade. Static40/48m absence does not prove smooth fade/actualLOD selection; cause unproven. No new mutation, cycle1/3.46raw/source/process/capture files archived in fresh-1. Camera/Game View restored, editor exited20:25:21Sydney. Controls headset game remains open; source canopy diagnosis/repair is now complete as recorded above. Grass distance/stereo quality remains open. Not AAA acceptance.

**EF11 shoreline persistence verified (initialG214a1d5b; fresh receipt in audit):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-shore-rocks/README.md). Hidden NoHMD31492 AUDIT passes all328saved actor observations and both four-LOD rock assets, clean. All1191native package bytes and6unrelated hashes unchanged before EF12 grass import. Fifteen rocks remain saved after one visual cycle; added collision positive controls and dock/departure sweeps passed previously. The same editor subsequently saved5grass groups while preserving all328prior observations, then closed. Follow EF12 for current333actor world; do not repeat old shore AUDIT against a larger world without accounting for additions. Full visual/device/package gates remain open.

**Audio listening revision (G7ac22894):** User-requested softer waves and quiet occasional breeze implemented by the audio task. Waves reduced7.3dB, peak breeze10.5dB with silent stopped gaps; native build/focused checks and live schedule readback pass. Birds/engine unchanged. Controls task is incorporating the revised audio into its replacement package; this does not accept headset mix or environment quality.

**Latest experiment — EF10 pine pilot PARKED 3/3 (G7bd924d0):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-pine-derivative/README.md). Blender MCP derives four LODs25,838/13,888/3,558/652 triangles from licensed Pine Tree01 B. Native cycles1/2 expose white atlas leakage; a shading-model control does not fix it. Source UV-union mask atlas fixes that defect in cycle3, but close review exposes broad pale branch triangles; whole pine rejected. Render-buffer section counts/UV ranges match roles, remaining material/geometry cause unresolved. Original 1,241 pilot bindings restored. Fresh43352 matches all313 actor observations after verified editor-icon identity/Color-address normalization; unused candidate native facts persist.1181packages:1160previous unchanged, map reserialized after restoration,14unassigned pine assets,6separate audio assets. Six unrelated tracked files preserved; all three pine editors/two Blender sessions closed. Profile/tool guard enforces PARKED. Next shore boulders/low scrub; later source material/geometry parity audit, no fourth current pilot. Full forest/AAA/native90/current package/Sense/journey open.

**Separate authorized audio checkpoint:** [audio audit](../../../seaplane-vr-game/docs/audits/2026-09-07-island-audio/README.md). Audio task saves six CC0 SoundWaves and a production-only native subsystem. Its editor build, focused audio test and three related tests pass clean; fresh assets,78shore segments,10,763tree points and a nonzero live master mix are verified. It changes no production map, saved actors or physics. Headset mix, a performed engine-start journey and packaged integration remain separate. Serial engine handoffs completed and both audio editors closed. Audio files are outside the pine commit.

**Historical tree asset source inspection (superseded by EF10 below):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-pine-source/README.md). Complete CC0 Pine Tree 01 and 18 texture dependencies downloaded/hash-verified (627 MB); Blender MCP 35788 inspected all 62 objects with scripts disabled and left source clean. Three supplied lowest LODs still have 416,451 / 267,343 / 347,991 triangles. Variant B foliage has 6,665 connected pieces and unchanged UVMap/opacity mapping; prepare efficient twig geometry plus distant LODs before any rollout. No source authoring, native scene change or visual cycle used. Metadata User-Agent correction and unavailable modifier IDProperties probe retained. Blender closed; the old procedural twig pilot stays PARKED 3/3.

**Latest environment checkpoint — EF9 (G8c1fd38e):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-canopy-coverage/README.md). Unreal MCP saves scale variation across 21 groups / 18,367 trees; median height 4.71 to 8.70 m. All EF7 roots/rotations and all other scene fields remain fixed. Four Game View comparisons improve forest coverage and skyline; close view still exposes coarse polygon foliage. One visual cycle used. Fresh 31860 matches all 313 actors and native mesh/LOD/cull facts. Only map changes among 1,161 packages; 1,160 others and six unrelated tracked files preserved. All three editors closed. Conservative all-LOD bounds avoid dock/departure prisms; this is not flight or collision-query acceptance. Increased LOD/overdraw cost needs stereo measurement. Initial decorated captures retained/excluded. Next finer tree assets, then shoreline dressing; full AAA/package/PSVR2/Sense/journey/native 90 Hz remain open.

**Previous environment checkpoint — EF8 (Gdf5f0329):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-daylight/README.md). One global daylight rig now uses bearing 225°, elevation 48°, illuminating the beach-facing cliffs and native water highlights. Intensity, sky, materials, terrain and runtime fields are preserved. One visual cycle saved; four fresh views reviewed. Fresh editor 39576 matches all 313 observed actors and extended lighting state. Of 1,161 Content packages, only the map changed; 1,160 others and six unrelated tracked files are unchanged. Both editors closed cleanly. Stored EV13.5 is inactive under observed r.EyeAdaptationQuality=0; no exposure calibration or headset comfort claim. Full AAA, package, PSVR2/Sense, journey and native 90 Hz acceptance remain open. Next canopy coverage/asset quality, then shoreline dressing.

**Previous environment checkpoint - EF7 (G759d620d):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-lagoon-reshape/README.md). Blender MCP saved 74 source objects/38 terrain and scanned parts with a shared continuous reshape across render/query/aircraft-safety surfaces. Shoreline vertices <=3.2m and heights unchanged; no new degenerates. 4,519 existing HISM instances and 12 coastal trees follow original ground triangles, with no source ground misses. Native three wall positive controls, two changed-geometry route sweeps and 33 root ground samples PASS; maximum ground error 0.001296cm. Profile uses 12m top retreat versus 53-136m old shelves and smooth plateau/entrance transitions. Import naming and LOD material slots repaired; derived instance digest normalized after full pose verification. One geometry/render/review cycle saved. Fresh 45768 verifies 313 actors/all 38 native asset facts; 1,161 packages = 38 new + map changed + 1,122 unchanged. Six unrelated tracked files preserved; both editors/Blender closed. Capture helper now draws a warm-up at the held camera before retaining an image; incomplete first beach capture retained separately. Wall silhouette improves but remains below AAA. No C++ or unchanged broad runtime suite; package, physical PSVR2/native90 and full journey open. Next lighting/sky/water highlights, then varied canopy and shore dressing.

**Previous environment checkpoint — EF6:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-pier-finish/README.md). Blender/Unreal MCP saved138 fixed deck planks, bevels and recessed fasteners;3 render meshes/6 materials and instances. Native LOD0 triangles1040/368/6584; each LOD1=12. One visual cycle saved.13 material components change;3 fixed visual meshes change. All physical and moving gangway meshes/fields preserved. Fresh32392 verifies313 observed actors, native geometry/LODs/tints;1123 packages:9new+map,1113others unchanged. No C++/build/unchanged runtime suite. Both editors and Blender closed. Instant-pose CaptureViewport caused observed far-cliff holes; holding the actual camera before capture removes them on identical assets. New scripts/game/capture_environment_views.ps1 holds2s per pose and restores camera. Five reviewed held-camera views retained. Environment remains below AAA; next broad cliff/canopy quality and shoreline dressing. Package/stereo/Sense/full journey open.

**Previous environment checkpoint — EF5:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-beach-surface/README.md). Blender/Unreal MCP prepared and saved scanned 4K sand, tree-root litter and a wet shore transition on one beach slot. Three visual cycles consumed: pale first, brighter-detail second, third saved at brightness 0.28. Fresh38120 verifies all313 observed actors and shader values; Color/LinearColor allocation addresses normalized only.1114 packages:5 new+map;1108 others byte-identical. No geometry/collision/runtime change or unchanged native build/tests. Both editors and Blender closed. Far-cliff holes in first editor disappear after fresh reopen; streamed captures retained, cause unproven. Near sand improves, but terrain/canopy/pier/aircraft/lighting remain below AAA. Next pier construction/detail and shoreline dressing. Package/stereo/Sense/full journey remain open.

**Previous environment checkpoint — EF4 (G8ae531f9):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-coastal-vegetation/README.md). Blender/Unreal MCP prepared and saved15 licensed coastal trees:3 beach/12 cliff and plateau,10 textures/3 compiled materials/1 mesh. Four LODs127587/64579/26306/12493 triangles. Three visual cycles:1 wrong pitch/poor framing;2 named yaw and surveyed beach poses;3 restores missing distant trunk while preserving closer FBX bytes. All LODs retain three material roles and wood-only collision. Source-derived positive trunk ray hits; added-only dock/departure sweeps clear. Fresh14076 reads exact saved native values and all298 previous actor observations (Color allocation address normalized only);313 full/306 editable actors, clean.1109packages:14new+map;1094others byte-identical. Two Blender/three Unreal sessions closed, second editor required clean owned termination. No C++ or unchanged runtime tests rerun. Three visual cycles consumed; old pine pilot remains separately PARKED3/3. Navigation-only exporter refused this destination; no full native-buffer export claim. Saved near views improve; bare sand, root integration, coarse canopy, terrain terraces/pier/aircraft and lighting/water still below AAA. Next ground/litter/scrub/shoreline and pier dressing; package/stereo/Sense/full journey remain open.

**Previous environment checkpoint — EF3 (G663e6550):** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-scanned-cliffs/README.md). Three scanned rock sections and a compiled 4K PBR material add irregular lagoon wall detail. Cycle1 exposed reversed winding; wall-visibility and two-sided controls diagnosed it and were restored. Cycle2 corrected winding in Blender without vertex/triangle-membership changes; streamed native captures show the saved improvement. Four LODs; lowest added vertex325cm. Three native positive collision controls hit the additions, while added-only departure/dock sweeps are clear; conservative source prism check also passes.1095packages:7new+map;1087other EF1 packages and all original actor observations unchanged. This remains below AAA; broad terraces, patch joins, sparse/coarse canopy and bare shore/pier/aircraft need work. Package, diagnostic scopes and stereo performance remain unverified/stale. Next canopy/shore finishing. EF2 cladding is PARKED3/3; all15failed native meshes and3backward scanned candidates archived/deleted after zero referencers. Fresh37952 reopen confirms all saved observed fields, three source-bound meshes, four LODs and repeated added-only native query passes; final291editable actors/298full-observer actors are clean, all editors/Blender closed.

**Previous environment checkpoint — EF1:** [audit](../../../seaplane-vr-game/docs/audits/2026-09-07-environment-finish/README.md). The new depth-driven sea material removes the square seabed boundary in matched aerial/exterior views; five underwater sand slots now give turquoise shallows. Blender MCP authored original 2048-square soil/litter/grit and normal textures; Unreal MCP applied irregular ground cover to three plateau meshes. Seven new assets, one map, nine material slots changed; other1080 Content packages and all other exposed fields on410components unchanged. Both material shaders compile; fresh30768 readback has0observation errors and clean map; seven Game View captures retained. Water3/3 new depth/substrate cycles saved, ground1/3 saved. This is visible progress, **not AAA acceptance**. Cliffs remain uniformly terraced, canopy still coarse/sparse, beach/pier dressing unfinished; stereo GPU cost unmeasured, package and old diagnostic material scopes stale. Next Blender-authored irregular limestone masses/ledges for the beach/pier view, preserving route and physical collision; then canopy and shore dressing. No new native gameplay test/build required for these material-only edits.

**Previous Pass3.I dock-access checkpoint (G766f3fdd):** G/docs/audits/2026-09-07-dock-route/README.md
supersedes the raised-exit finding below. Approach and two exit floors now bind to the
fixed dock hinge in production/gangway/recovery maps: deck Z120cm, both native standing
centres Z210cm. Only four fields on each gangway changed;1078other Content packages,
mass/forces/geometry/seat markers remain unchanged. All1081packages match the new audit
baseline. Build1/2/3 native0 (102.12/10.24/6.47s), proofca45f7e1. Focus1 fails58checks
because both loaded meshes are still compiling; focus2 finishes compilation and passes
54exits/27poses, but2controls fail after losing the collision profile during a null.
Focus3 restores the full profile and passes0errors/warnings in0.030784s;3cycles consumed.
Broader37952 native0,27/27PASS with one unrelated LogHttp connectivity timeout warning.
MCP preflight1 read-only fails on a Color allocation address;2uses existing normalizer.
APPLY1 saves only3maps; fresh39836 AUDIT1 verifies all observed fields. LIVE1 uses the
actual production player and exact native runtime queries:2exits x2supplied head heights
pass, no player/body pose writes. Player is Suspended without tracking; this does not
execute movement/boarding/calibration/fade/Sense/exit actions. Geometry grid is not
permission/proof of compliant motion. StopPIE restores clean288actors; all3editors close.
Coverage27valid editor/3stale legacy clients remains FAIL/productUNVERIFIED; seven
rendered campaigns and package are stale/unverified. AAA/native90Hz/full journey open.
No fourth focus, parked component, flight, wrapper, art, startup, taxi, depth or convex
attempt. Next actual zone/motion requirements and automatic recovery within I/J; later
integration must prove the complete player/mooring/fade/return transaction. Goal active.

**Preceding Pass3.I compound-collision checkpoint (Gbb4ccc19):** G/docs/audits/2026-09-07-aircraft-collision retains295payloads11,463,529bytes/150active sources;448actual Git-index entries including4LFS objects verified, six unrelated tracked changes preserved. It retains the failed new-convex derivation3/3 (enclosure0.006365cm; inflation70.149cm refused; depth6 tail fit2.472724cm exceeds2cm), no saved derived asset/source mutation. Existing26 UCX Blender audit and fresh native audit PASS; no generator-gate promotion. Managed single-body cooked collision and actual-geometry recovery queries implemented. Build1 native6 typing/include failures; build2 native0/71.19s/proofac707a3b. Focused1 native0/0.112683s:26native shapes on one actor, full-step clearance, wing obstruction, actual impact, invalid-input/mass/recreation checks. Broader40168 and post-save39952 both native0/27clean/inputs unchanged. MCP preflight1 relative-path normalization failure before mutation; preflight2 PASS; APPLY1 saves only DataAsset collision reference8256bc40→1eb679788fcb52e5b8deaaf9993a81e9c7a0b26f4922c46824a1ded6371eea58. All other fields and1080other Content unchanged; asset4216b5fe unchanged. Fresh24948 AUDIT1 PASS. Changed-body berth1 collects200samples/20.003557solved seconds,0hits with all dock collision enabled, mass1400kg/COM/principal frame/inertia intact; finalroll-0.001792deg/pitch4.892766deg/bowZ59.273504cm. Firstsleep0.911607s: no dynamic bob/soak or full route acceptance. StopPIE, clean288actor inspection, all3editors normal close. Comparison analyzer retained2legacy-schema failures thenthird PASS; no native repeat. Exit floor points154.558/158.826cm remain above120cm dock. Current baseline is the compound audit; current coverage27valid editor/3stale legacy clients = FAIL/productUNVERIFIED, seven rendered campaigns/package stale. Next route/zone/capsule support and semantic mooring/recovery; preserve all earlier caps. No AAA/Sense/native90Hz/full journey acceptance. Goal active.



**Pass3.I berth-clearance checkpoint (G006a0e8d):** G/docs/audits/2026-09-07-berth-clearance retains238payloads8,657,374bytes/139active sources, all match actual disk/Git index; script-byte attributes preserve executed mixed endings without editing code after build. Build1 native0/530.795s, focused1 native0/0.089717s real-floor contact and bounded lifecycle cleanPASS; broad40648 native0/27clean/inputs unchanged, proof97449598. Probe1 unsupported Python sparse delegate fails before release; production2 MCP39192 records35BoardingStepVehicle hits, summed vertical impulse-427.769Ns, firstsleep1.110732s, roll0.691601deg/bowZ59.397768cm. Explicitstep-null3 MCP12012 has0hits, firstsleep0.941162s, roll-0.001843deg/bowZ59.405133cm. All other collision retained; notification/step flags restored, StopPIE, clean288actor inspection and normal editor closes. Both200sample/20s traces mostly asleep: no dynamic bob/equilibrium/boarding acceptance. Blender8380 survey1 unchanged86objects/source491bf412;135rays/134Hullhits, sampled gap7.061..56.556cm where broad box reaches step edge. Exact prior Hull vertices/triangles match. Both shore exits rise to154.660/158.943cm versus120cm dock top; measured collision/route design required, no global box shrink or shipping null. All1081Content unchanged, six unrelated preserved, no asset save. Current coverage27valid editor/3stale clients = FAIL/productUNVERIFIED; seven rendered campaigns/package stale. Diagnostic sequence complete3/3, no fourth; older component/flight/wrapper/art/startup/taxi/depth caps preserved. Next independent collision representation and actual dock/route/zone work; semantic mooring/recovery and populated return remain open. Goal active.

**Pass3.H JSBSim assessment checkpoint (Gc1bd2842):** G/docs/audits/2026-09-07-jsbsim-assessment retains official revision506773ad3790a5a621445631613faf51a15284e7. Unmodified library build1 native0/18.494s with4807 warning lines;135 headers/416 resources match source. UE5.8.2 wrapper attempts1/2/3 native6 at UHT: reflected EngineCommand collision, missing categories, then our invalid trailing comma in an empty UPROPERTY. Wrapper PARKED3/3; corrected candidate retained unbuilt, no C++ wrapper compile/load/package success. Independent public-model force probes1/2 native0: two instances each10800 fixed1/180s steps, maximum force error2.8422e-14lbf, JSBSim pose/velocity/rates exactly unchanged. Probe2's separate variable-dt diagnostic confirms cached filter timing:0.5s executive time yields0.863911454 lag versus0.632120559, error0.231790895. Arithmetic fixture only; no authored S.21, allocation instrumentation, Chaos callback, runtime integration or headset acceptance. All130 active native sources/1081Content/six unrelated changes unchanged; strict current source/config/cooked/archive package check PASS, no launch. Audit60payloads21,363,171bytes includes303 pinned source files, DLL/importlib/probes, attempted wrappers/logs and manifests. Stock component owns actor pose and game-thread ground callbacks; prospective air provider must retain one Chaos integration, hydro/powerplant, exact COM/axes and lifetime/time contracts. Assessment recorded before more custom-air tuning. Next independent zone/player/clearance/recovery work within existing caps; diagnosed fallback adaptation belongs to an explicit later integration boundary. No fourth wrapper attempt or reset of earlier caps. Goal active.

**Pass3 current-package/full-audit checkpoint (G4eb3ee52):** G/docs/audits/2026-09-07-pass3-checkpoint retains build1/native0 in484.934s; strict1272-package/nine-map/27-input/three-teleport cook and51-file1,647,743,140byte archive PASS. Package receipt24030fa1. Exact packaged Flight.Smoke nativeUAT152/FAIL at11.8m/s1m; InputReplay/Lifetime native0PASS with warnings. Fullaudit1 238.720s:45PASS/15FAIL/71SKIP,131rows,27editor+2legacy clients cleanPASS,Flight.Smoke native255FAIL2errors; allinputsunchanged, proofc04e716b. Coverage30identities valid is29passes, seven rendered selections UNVERIFIED. MCP3944 initial7captures lackedGameView, retaineddiagnostics; explicitGameViewsecond7opened/reviewed, sixstyleFAIL/VRUNVERIFIED. All1081Content unchanged; originalGameView restored, finalclean288actors, normalclose. Strictpost-test package andlauncherDryRunPASS; no startup/Sense attempt. D-G5fallback overdue, PLAN consolidated current statuses and restored fallback requirement; upstreamcompatibilitychecked, localintegrationnotdone. Archive270payloads45,411,628bytes/130active sources verifies actual disk/index/LFS.62 pre-existing LF-index/CRLF-working differences are pinned via rootattributes and exactindex refresh; compiled workingbytes unchanged. Next pinned-source fallback assessment beforemorecustom-air tuning, thenremainingmooring/player/clearance/route. Allcaps preserved; no L3/release/headset/AAA acceptance. Goal active.

**Pass3.I component/berth checkpoint:** G/docs/audits/2026-09-07-mooring-component retains candidate source and3failed focused attempts: build1 PASS98.30s then abstract requester fixture ensure; build2 PASS7.08s then combined completion assertion/cleanup warning; build3 PASS7.92s then split exact-zero force/trim assertion,0warnings. First capture passes actual World tick PostPhysics/next-frame PrePhysics validation/application and resulting fresh pose/neutral router/reused joint;200 intended transitions and lifecycle cases do not complete. Twelve-decimal diagnostic renders all three failing-predicate scalar values as zero, so exact residual source remains unresolved. Candidate PARKED3/3, no fourth. Active native bytes restored to Ge07d37b9; restore build39.79s/proofa3e6c283733959c5377894456514d89da9dc3d165ae62440302cb9dfbdf3f0d0; restored broad PID5304/native0,27/27clean,inputs unchanged. Independent fresh MCP6640 stationary probe1 releases only transient fixture, records200rows/20.004279sim: body(8665.824934,-15563.832051,20.971063)cm, bow(8665.857669,-15175.697017,59.392338)cm, pitch4.918795deg/roll0.702050deg; bodyZ+9.304062cm/bowZ+42.725338cm. Final4.983434s zero motion, buoyancy13864.835N, native1400kg/conditioningfalse. Existing collision retained; sleep/contact state, natural equilibrium, soak and boarding clearance unverified. StopPIE, all3worlds/all1081 Content saved audit and final clean inspection pass. Owned close requires verified termination; no process remains. Audit69payloads31,923,227bytes, five active source bindings; candidate is retained evidence, not active runtime. No saved geometry/anchor/asset, package, rendered campaign or headset change. Next J package current restored runtime and pass audit; retain all parked caps and goal active.

**Pass3.I adapter bridge checkpoint (Ge07d37b9):** New neutral-epoch POD mooring edges return generation/epoch/sequence/kind tokens; adapter requires completed acknowledgement, a later external frame and explicit GT completion before neutral resume. Duplicate application, stale identity, normal-reset cancellation, rejected publication/output faults and retirement are refused; no UObject/constraint enters Chaos. Build1 PASS176.04s/existing SetBase deprecation; host proof noncanonical snapshot-path refusal recovered from unchanged original canonical prebuild snapshot, proof1e16cb0d. Review adds immediate producer-fault revoke; build2 PASS18.21s/proofba7551091437adacb5372b470cf792f8f3d25b948103fb495e757ad2e3e1ebfa. Focused physics1 native0/2.474628s:8 successful tests,7clean/1FlightComponent external Google HTTP timeout warning; AdapterExecution and ResetBarrier clean. Broad PID27112 native0,27/27 clean,inputs unchanged. Native adapter100 alternating token completions/103 observed events include cancellation, rejected-publication and retirement controls; these are100 transitions, not100 physical moor/release cycles. Explicit isolated external frames only, no actual scene application/player fade/production component scheduling. Audit G/docs/audits/2026-09-07-mooring-bridge retains30payloads6,768,115bytes/5active sources, all match disk/actual Git index/LFS, current saved asset verified. All1081 Content and six unrelated tracked changes unchanged. Engine-relative report path normalized without resolving Saved junction; verified misplaced copy/empty parents removed and native report unchanged. No native owner, rendered campaign, package or asset edit. Next flight-component semantic ingress/hold/completion, native zone/component and actual scene/player/recovery integration. Prior fresh MCP12652 remains latest production observation: actual body conditioning=false but rigid world fixture persists. All7 rendered selections stay UNVERIFIED, historical outcomes/caps retained. Goal active; populated return/Sense/AAA/stereo/native90Hz remain open.

**Pass3.I mooring/inertia checkpoint (Gac0ec59f):** build1 PASS9.77s/focused1 PASS0.071308s; conditioning correction build2 PASS60.66s/focused2 PASS0.067170s; broad PID4680 native0,27/27 clean,zero warnings/errors,inputs unchanged. Current proof39f660d7b7ce11163cfbddff7dc627e8a2d7deb8ecfa433faee7225096afa623. Native separate two-body tether permits40.000000969cm heave,1.858222307deg roll/1.134011478deg pitch and100 mechanical bind/release cycles with one joint/unchanged mass/release velocities. Full-tensor capture checks72.625J→47.5J and rejects coupled-inertia energy increase. Negative control actually enables conditioning, verification refuses; correction/recreation retain nativefalse. Fresh Unreal MCP12652 SIE verifies nativefalse,1400kg/fullmassframe; production still has all six axes locked to world/null secondbody, joint mass conditioning/projection=true. Bow body(390,0,5)cm; held bodyZ11.667cm produces20011.594N buoyancy versus13729.31N weight, so measure settled berth/gangway geometry before integration. Saved-data audit verifies all3worlds/all1081 Content unchanged; baseline remains keel-pressure/DA8256bc40 and maps11301bda/a4cfe514/5c6bb6ec. Editor closes normally, no native owner remains. Audit G/docs/audits/2026-09-07-mooring-primitives retains65payloads31,033,674bytes/16active sources, all match disk and actual Git index/LFS; current asset index verified. Two unchanged Journey/recovery sources need byte-preserving attributes/exact restaging; no compiled bytes or behavior changed during staging. All7 selected rendered receipts now UNVERIFIED against current sources, historical outcomes retained. No rendered flight/package/asset mutation this checkpoint. Queued capture/release, actualzone/component/fade/clearance,10min buoyantbob,100semanticcycles, compliant recovery/populated return/Sense/AAA/stereo/native90Hz remain open. Prior flight/taxi/depth/startup/gangway/art caps unchanged; goal active.

**Pass3.H local keel pressure checkpoint (Gb63e4893):** v5 saves10 measured longitudinal symmetric-strip normals; kernel uses local tangent/incidence and inward pressure direction, retaining mass/powerplant/controls/v4 positions/closed buoyancy/drag/damping. Build1 PASS85.86s; focused FlightComponent1 PASS1.621552s/0 test warnings/errors, analytic5334.154707N and81 passivity samples/55 positive. MCP24068 PREFLIGHT/APPLY1 and fresh35368 AUDIT1 verify shared DA8256bc40f77351a2515afc804177545d5440a7eb7ad163e49d35fcf761fb2611, all3worlds and other1080 Content unchanged. Initial discovery before server readiness refuses connection; later discovery succeeds. Both clean editors require verified owned termination after ignored normal close; no owner remains. Saved-input build2 PASS1.14s/proofc6bc94a99d8f8435834c0129b40a84398ce48098be9aa8e6bb4db0bf91fc6358. Broad13528 native0/inputs unchanged:27 successful assertions,26clean/1AdapterExecution external3s HTTP timeout warning. Stationary keel-balance1 completes24rows/18 converged unclamped; all24 flat-normal control states exactly match historical v4 DLL. Full-power low-pitch branch has+2930N forward at35m/s. Rendered p3-mass-flight cycle3 PID25520 FAIL170.000615sim/native255: takeoff40m/s+100m45.065s,360.002deg circuit/engine cut122.882s, peak52.817m/s/124.742m; stable landing missing. First returning wet sample169.986220s, only0.014395s observed contact before deadline; final31.691m/s, descent1.041m/s,pitch9.801deg,roll0.101deg. No clamps/nonfinite/engine-limit intervention; all inputs unchanged and body detached. Native failure string empty but Automation names stable-wet assertion. Campaign now PARKED3/3; do not extend deadline or relabel a fourth attempt. Canonical Content baseline G/docs/audits/2026-09-07-keel-pressure/baseline.json; maps remain11301bda/a4cfe514/5c6bb6ec. Audit113payloads131,894,880bytes/19active sources; all match disk and actual Git index/LFS (3 LFS objects verified including current saved asset). Current selected Chaos CURRENT_FAIL, six others UNVERIFIED. Six unrelated tracked modifications preserved. No package,populated return,physical Sense,moving stereo/AAA/full-route90Hz acceptance. Next independent I/J work and retained approach/flare timing diagnosis for next work pass; all parked caps preserved, goal active.

**Pass3.H panel datum checkpoint:** Gdc31e3e5 corrects10 dynamic station Z coordinates by-0.150000009537m (measured Blender physics-datum shift); all other settings/closed buoyancy retained. MCP35072 PREFLIGHT/APPLY1 saves shared DAa313f14b→fe0b9cda3532c10918ce75a9d5e33e935685327a53b62a4f7ed9e79d036d365f; fresh7412 AUDIT1 verifies exact readback, all3worlds and other1080 Content unchanged. Build1 PASS7.92s/prooff1f07f79b8911a44cb32fc8c6615960ae246c5c19c0fa9172d3590ca5f15a9b3. Focused FlightComponent1 PASS1.640s/zero test warnings: prescribed shallow pose yields10530.48N planing versus retired-datum0, unchanged485.35N geometry buoyancy/no clamp; external HTTP timeout after test queue completion retained. Broad28708 native0/inputs unchanged:27 assertions succeed,26clean and1AdapterExecution external3s HTTP timeout warning. Stationary native branch study1 retains20rows then aborts on clamped search guess; exact diagnosis native0/one clamp. Study2 resumes20 without reevaluation, records clamped search evaluations, completes144rows/97converged/no endpoint clamps; nonconverged rows not accepted. Study now2/3,no unchanged third. Full-power negative-pitch branch remains:15m/s -5.77deg/+668Nforward;20m/s -8.71deg/-4222Nforward,zero planing. No successful acceleration/flight proof. Read-only normal survey finds forebody keel slopes0/4.45/12.38/25.29deg versus uniform body-up pressure normal; three ray spacings agree, transverse triangle normals retained but not suitable as one-sided whole-strip forces. This remains unapplied. First editor clean owned termination after ignored close; second normal close; no native process remains. Canonical Content baseline G/docs/audits/2026-09-07-panel-datum/baseline.json; maps/world baselines remain tachometer. Audit92payloads88,576,385bytes and13active sources match disk/actual Git index/LFS; current saved asset and all1081 Content verified; six unrelated tracked changes preserved. Same flight campaign2/3/all7rendered receipts UNVERIFIED. No package,populated return,Sense,AAA,moving stereo/full-route90Hz acceptance. Next measured longitudinal pressure basis and native/powered verification, then reserved flight3; all parked caps preserved; goal active.

**Pass3.H closed hull buoyancy checkpoint:** Ge4ed307 implements geometry version1/hydrodynamicsv3. Blender MCP38256 derivation1 loses2.79% float volume;2 PASS447vertices/882triangles, original86-object source491bf412 preserved. Compact/full384 comparisons PASS (maxCB7.43mm,moment178.99Nm); native/independent384 PASS(max2.58e-14); invalid/analytic controls and real unit-cube Chaos impulse PASS(actual0.04903749 vs0.04904711m/s). Build1 PASS80.03s with existing SetBase deprecation; focused1 PASS1.620s before saved enable. MCP36664 PREFLIGHT/APPLY1 changes only three buoyancy fields on shared DA,c4df83fd→a313f14bda878eec99c31452d48a87bc33d737dbbf01ad13758929fd76ec3d9b. Build2 PASS6.85s/proof0261b7fbff2ba356d22f73c9275b93a52285f2fbecda035a7f4bc76e4b206ab3; focused2 PASS1.614s/production enclosed5.796623216m3. Fresh14868 AUDIT1 verifies exact saved geometry, all3worlds and other1080 Content unchanged. Broad30436 native0,27/27 PASS,zero test warnings/errors,inputs unchanged. Background Blender/first editor closed by verified owned termination; second editor normal close; no native owner remains. Canonical Content baseline G/docs/audits/2026-09-07-hull-hydrostatics/baseline.json; all map/world baselines remain tachometer. Audit136payloads90,561,406bytes and30active sources match disk/actual Git index/LFS; current saved asset and all1081 Content verified. Raw-output whitespace and one metadata line-ending normalization were handled without changing native inputs. Initial powered static study64CSV rows completed but JSON serialization failed; recovered report retains nonconverged flags, no repeated force calculation. It does not prove full-power takeoff. Read-only panel-datum-survey1 independently measures every dynamic station0.15m above actual mesh bottom, matching old datum shift; still unapplied. Geometry derivation2/3; no new rendered flight attempt, same campaign2/3; all7 selected rendered receipts UNVERIFIED. No package, populated return, physical Sense, moving stereo/AAA or90Hz acceptance. Next measured panel-datum correction through MCP, native planing/powered pitch/procedure verification, then reserved flight3. All parked caps and six unrelated tracked modifications preserved; goal active.

**Pass3.H current-mass flight checkpoint:** Rendered campaign now loads the actual shared DataAsset/full mass frame and records engine observations; speed PI replaces retired-thrust pilot feedforward. Build1 PASS7.99s/proof03cc6097. Cycle1 PID24896 FAIL60.0003sim/native255: capsizes during acceleration,17.157m/s peak. Blender MCP23188 measures unchanged86-object source: closed Hull5.493131935m3, each float0.159983754m3 versus native0.08. Independent BMesh volumes agree; static production-kernel and closed-mesh clipping controls show inadequate righting moment. MCP31472 PREFLIGHT/APPLY1 and fresh38832 AUDIT1 preserve all3worlds and other1080 Content; only two float volumes change. Shared DAc4df83fdf6929ae0043b3eb9ee26050aadeb724405d9879d50ba21557322fbbe; mass/engine/panels/drag/geometry unchanged otherwise. Build2 PASS7.56s/proof13d0ede3bfd03e4867f9da7a05bae50021a8b6d94b89aa9b7ee84ab68200c339. Cycle2 PID29724 FAIL60.0012sim/native255: no capsize,roll within4.851deg, but14.322m/s peak and-8.26deg pitch despite full elevator; zero planing at endpoint. Both clients preserve inputs/no observed engine limit/overspeed. Broad13320 native0:27 successful assertions,26clean and1AdapterExecution warning from external HTTP timeout; not warning-free. Host40reader/13reporting controls PASS. Selected Chaos CURRENT_FAIL, six other rendered campaigns UNVERIFIED. Full Content baseline now G/docs/audits/2026-09-07-mass-flight/baseline.json; maps11301bda/a4cfe514/5c6bb6ec retain tachometer world baselines. No native owner remains. Same flight campaign2/3; reserve3 for a measured correction. Next hull hydrostatics/powered pitch: current static datum sits0.287m below closed-mesh equilibrium; elevatorZ0.72..0.78m barely meets prop disc bottom0.75m, so do not invent strong uniform elevator propwash. No new runtime C++ force, package, populated return, Sense/AAA/stereo/90Hz acceptance. Prior worksheet3invocations and all parked taxi/depth/water/detail/startup/gangway caps remain. G2bcf6512 retains G/docs/audits/2026-09-07-mass-flight:129 payloads120,612,688bytes match disk and actual Git index/LFS;18 active byte-bound sources and all1081 Content verified. Six unrelated tracked modifications preserved. Goal active.

**Pass3.G/H mass/balance checkpoint:** Initial SIE2872 measures live1,400kg,COM0 and uniform-box inertia396.667/8073.333/8012.666kg m2. Blender MCP28388 derivation1 fails float quaternion reconstruction;2 PASS double precision with unchanged86-object source491bf412. Estimated operating-weight candidate COM(0.007243641,0.000000290,0.749754944)m and full tensor includesIxz284.282kg m2. Native managed body preserves mass/principal frame on recreation/recalculation; flight neutral generation and spatial recovery tested. Kernel transfers aerodynamic reference moments to liveCOM exactly once, retaining distinct prop/hydro terms. Build1 FAIL92.21s missing include/shadow names;2 PASS19.54s/proof4a3393162921535cc734fa702e3f871f829ad4cb194b44f0bb1b27454968ac60. TorqueComImpulse1 PASS0.034876s (3rotated impulses, invalid/ignored-frame controls); FlightComponent1 PASS1.630567s (force/moment identity and lifecycle). MCP19832 PREFLIGHT1 PASS; APPLY1 saves then fails exact quaternion readback; APPLY2 reflected-double repair PASS. Fresh38420 AUDIT1/SIE live2 PASS actual mass/frame. Only shared DA changesd4530e1e→5451ed0825be6662cbfca45fac879c6f86c750405d315614a3d29be93d2075ef; full3worlds/all1081 Content verified; maps11301bda/a4cfe514/5c6bb6ec unchanged. Worksheet1 host-path FAIL,2 box PASS,3 newmass PASS:12balanced/5outside trim/3no power/1no attached lift; maxresidual0.001096N/0.000567Nm; no fourth worksheet. Existing trim retained5degrees;50m/s needs4.724degrees,40m/s7.511degrees requires stick. Pitch neutral acceleration around-50deg/s2 remains a dynamic-validation concern. Broader27/27 PASS0test warnings/errors, native24260 exit0/inputs unchanged. All owned processes exited cleanly or by verified owned termination; editor3 closes normally. Current Content baseline advanced, old world baselines retained. No new package, actual controlled flight on this model, populated return, physical Sense, moving stereo/AAA or90Hz acceptance. Preserve all7 historical/unverified rendered campaigns and parked taxi/depth/water/detail/old startup/gangway caps. G2ef5452c retains G/docs/audits/2026-09-07-aircraft-balance:187 payloads110,934,164bytes all match disk and actual Git index/LFS;28 active byte-bound paths checked. Exact executed Python recipe retained before a one-space cleanup; no native input changed in staging. Next changed-model flight/water-stability validation, then populated route and remaining visual/device work; goal active.

**Pass3.G/I tachometer checkpoint:** Blender MCP25284 preflight/author/export/preview1 PASS: preserved84 other objects/12,874 Panel polygons, replaced990 RPM lettering polygons, added0–3000 scale/2100 warning arc and sixth needle. Saved source491bf412, exportf1043d8b, two meshes23,180triangles. Clean background Blender owned termination. Unreal MCP8256 inspected12 maps; exactly production/gangway/recovery have presenters. Import1/apply1 PASS; fresh36952 audit1 verifies all3 complete worlds and1,081 Content. Only2 new assets+3 maps differ; five needles/DATA/materials/controls/physics preserved. Maps11301bda/a4cfe514/5c6bb6ec. Native presenter consumes completed EngineRpm, rejects negative/nonfinite values and shares Panel bounds/invalid-data behavior. Build1 PASS15.08s/proofce788880123ea930fde5670b3f8c49af8c6d4c4ffbfae2fd3cea19209e20ca00; focused PresentationMath1 PASS0.366432s with1,080 real six-needle observations (RPM0..1561.030822) and180 engine-off coast observations1547.524185→585.107522. Broader27/27 PASS0test warnings/errors,37592 exit0/inputs unchanged. Fresh SIE actual world scheduling at rest, six visible needles and matching completed RPM; inspected nominal-eye Game View image. Stationary diagnostic camera, not boarded/HMD/moving-pixel proof. Both Unreal editors close normally. Current binding/gangway audit baseline advanced explicitly and verified. Panel tangent/bi-normal messages and exact native corner/stereo/AAA gaps remain. Audit G/docs/audits/2026-09-07-tachometer retains146 payloads218,872,132bytes; all146 match disk and actual Git index/LFS bytes. Committed G9f14ce0a. Hash-preserving attributes keep three MCP/export recipes byte-identical in the index; the initial normalized index was corrected without a native rerun. No new force model, package, physical Sense, full populated flight/return, AAA or90Hz acceptance. Preserve all parked caps and all7 historical/unverified rendered campaigns. Next changed powerplant production mass/COM/inertia and thrust-height pitch/trim/water/flight validation, plus moving rendered hub/RPM and stereo. Goal remains active.

**Pass3.G/H stateful powerplant checkpoint:** Production now integrates version1 estimated450kW/1900rpm/12kg·m² torque/inertia and blade-element/momentum loads in the existing solver callback. Off/Prime/Crank/Run/Stop, actual shaft phase/RPM, propeller-position moment, mount reaction and gyroscopic cross product feed one SI wrench. Ordinary off/neutral epochs retain coast/windmill; new-body spatial recovery explicitly initializes the shaft. Boarding/exit, gangway and mooring require switch/throttle neutral plus fresh completed shaft state; actual zero-RPM producer-stall refusal/recovery is native-tested. Hub consumes completed phase; tachometer remains INOP. Standalone1 FAIL577.692rpm at8s,2 PASS with12s observation/applied-load accounting,3 PASS with authored physical-X rotation sign:17763checks0failures, idle597.843/full1924.318/first-off633.315/final0.0423rpm,50m/s windmill964.547rpm. No fourth model probe. Three editor builds PASS147.04/22.55/74.90s, final proof1329f17f86c3701a2405d69432b60859153e2723769c6698eba3a05c730b1a98. Focused FlightComponent1 PASS1.6431s, final2 PASS1.6108s; AdapterExecution PASS0.7099s; native torque/COM PASS0.0308s proves61.659N thrust,1.75m live COM arm,107.903Nm physical+Y and283.328Nm+X response using actual inertia. Both broader suites27/27 PASS0test warnings/errors; final15172 native0/inputs unchanged. No all37 coverage claim. Unreal MCP30272 clean inspection2 after reused-run-ID refusal; actual production DataAsset read matches25 design parameters,28 changed-field negative controls rejected. Both complete worlds/all1079 Content unchanged, productionff410933/fixture67342b71. No asset mutation; exact reflected defaults already present. Clean editor normal close ignored, then verified owned termination. Three host archive errors (compact receipt key, relative path, Saved junction to D:) corrected as bookkeeping without more native campaigns. G67046c49 commits runtime/docs/audit124 payloads33,811,115bytes, all disk/actual-index verified. Six unrelated tracked G paths remain unstaged. Design is fictional/unaccepted; real thrust height requires new engineering/trim/water/flight validation. Historical flight PASS is not current force-model acceptance; seven rendered receipts remain unverified. No package, moving hub/tachometer pixels/stereo, full populated return, physical Sense, AAA or90Hz acceptance. Next asset/presentation work and required engineering validation; parked taxi/depth/water/detail/old startup/gangway caps remain binding.


**Pass3.G/H powerplant preflight:** Native editor11028/MCP verifies actual production DataAsset:1400kg,1.225kg/m3,8000N,falloff0.5/reference90m/s,visual1900RPM,2.4m disc; actual PropHub(-0.95,0,1.95)m, saved COM nudge0. Initial generic hub query cannot read AttachParent; corrected read2 and existing fixed world audit1 PASS, both complete maps/all1079 Content unchanged. Final inspect clean; normal close ignored, verified owned PID terminated. Host identity guard first refuses a DateTime/string timezone conversion; exact native/receipt starts agree before corrected close. Engineering worksheet1 FAIL repo-parent index;2 equations PASS but title encoding corrupt;3 equations and inspected plot PASS. Independent momentum/energy/static identities agree; T*V-only negative control rejected. Minimum ideal shaft power214.929kW static,340.062kW at50m/s,375.383kW at90m/s; full-thrust tail above90 has unbounded power demand. Assuming design box-origin COM, missing thrust-position pitch moment15.600kNm static/11.267kNm at50m/s. Current kernel applies thrust at COM, no shaft state/load/reaction; visual RPM reconstructs thrust. No C++/runtime/asset change or engine acceptance; proof0ee62a66 still valid. BuildScripts/Engineering/powerplant_preflight.py and docs/vr/POWERPLANT_IMPLEMENTATION.md define the next required migration. Worksheet scope complete3 invocations; stateful engine implementation has not begun. Preserve parked taxi/depth/water/detail/startup and prior native flight result. Gd793cf49 commits audit G/docs/audits/2026-09-06-powerplant-preflight:45 payloads/20,471,874bytes all match disk and actual Git index. Six unrelated G tracked modifications preserved; goal incomplete.

**Pass3.G/I instrument motion checkpoint:** Fresh read-only MCP binding1 PASS in editor27612 verifies seven saved meshes/poses, one presenter, complete production world and all1079 Content. Normal close ignored; clean owned PID terminated. Three build invocations:1 no-op after host authoring assertion,2 compile FAIL pointer conditional,3 narrow common-base repair PASS9.21s/4actions. First native PresentationMath PASS0.141862s: actual production DataAsset/meshes/presenter follow1080 completed Chaos observations at60/90/120Hz via normal router; independent unit/mesh-pose checks and real producer stall/neutral-reset recovery pass. Airspeed0.11..68.48kt, altitude328.08..504.37ft, VSI0..3302.27fpm (dial clamps), heading0.001..47.87deg and beta-25.02..19.67deg. Dry zero-gravity/manual boundary fixture is component evidence only; no rendered moving pixels, world scheduling, normal player input or headset acceptance. Broader9 Journey tests PASS0warnings/errors. Current proof0ee62a66 validates; all1079 Content unchanged after tests, productionff410933/fixture67342b71. Mooring text now factual; existing8s visible expiry was already present, earlier stale text was retained telemetry. No control/physics/asset change beyond this notice. All seven selected rendered campaigns now UNVERIFIED against the enlarged source inventory, with native historical results/caps retained. G4503b49f commits audit G/docs/audits/2026-09-06-instrument-motion, 54 retained payloads/11,883,619bytes all verified on disk and actual Git index. Six unrelated G tracked modifications remain preserved. No new package or AAA/device acceptance. Next: moving rendered/stereo instrument evidence and actual engine/RPM/control work, preserving all parked caps.

**Pass3.H powered taxi / propwash checkpoint:** New ClientTaxi makes seven rendered campaigns/37 total identities. Cycle1 native FAIL19.993s: full rudder,~5deg heading change/28.50m travel, first-turn path refusal. Shared SI kernel now adds rudder-only ideal far-wake pressure from actual2.4m disc and bounded0.7 coverage candidate; no extra pose/force owner or water tuning. Build2 PASS341.53s/28actions, focused FlightComponent PASS0.1491s and27/27 editor PASS0test warnings/errors. Cycle2 FAIL75.831s after both turns/162.27m route progress/184.05m sampled travel: engine-off stopx3.184m/heading84.347deg misses2m/5deg limits. Test-pilot slower approach and real lateral/yaw cut guard: build3 PASS13.60s/4actions;9 Journey PASS. Cycle3 FAIL76.038s/184.65m travel: shutdown guard never fully agrees, continued powered movement exceeds endpoint corridor. PARKED3/3, no fourth attempt or relaxed thresholds. All three clients exit255; inputs unchanged. Fresh serial MCP26592/39784/34192 verifies complete worlds/1079 Content, latter two actual DataAsset/geometry; productionff410933/fixture67342b71 unchanged. First editor closes normally, latter clean owned terminations. Existing isolated rendered Chaos campaign2 PID18416 PASS160.802sim/161.622wall seconds,360.0004deg circuit,120.495m/50.628mps peak, engine-off stable landing;130245 completed records, actual new data fields, native0/inputs unchanged. No further flight repeat needed. Current proof11e141e8; selected reader CURRENT_PASS Chaos/CURRENT_FAIL Taxi, five UNVERIFIED historical receipts. Host74 completion/29 reader/13 gate/23 coverage pass; first missing-Taxi gate loop failure retained. No populated takeoff/return, physical Sense, current package or AAA/device acceptance. Audit G/docs/audits/2026-09-06-powered-taxi retains407 payloads117,679,098bytes, all verified against disk and actual Git-index bytes. G51e62b25 commits runtime/test/harness and archive; six unrelated G tracked modifications remain preserved. Retained mooring-release text was observed in taxi telemetry; subsequent source audit confirms the visible notice already expires after8s. The factual wording correction is tracked above.


**Pass3.H departure survey checkpoint:** G/docs/audits/2026-09-06-departure-clearance retains three attempts:1 native Python signature failure;2 incorrect direct-parent assumption for nested propeller disc;3 native sweeps/depth collected, full survey FAIL because30/111 rays have no bed within20m. Four straight900m PhysicsActor box sweeps (hull, full aircraft bounds, both runway edges) clear; exact real dock collider negative control detected.81 bed hits7.2896–19.9196m; no hit shallower than6m, but deeper water versus absent bed collision remains unresolved. No rotating turn, berth connection, aircraft movement or flight acceptance. All1079 Content bytes unchanged, productionff410933. Editors29892/39580 inspected clean then owned termination after ignored normal close; no process remains. Python audit only, no C++/asset edits or rebuild; c934e862 compiled provenance still validates. PARK this survey3/3, no fourth attempt. Next independent powered taxi after mapped board/STOW/unmoor, including actual berth-to-lane turn, then populated flight/moving gauges and return. Existing water/detail/old Pass2 startup/gangway caps preserved. G4f22aea3 retains42 payloads1,653,570bytes, all matched against disk and actual Git-index bytes. Six unrelated G tracked modifications preserved.


**Pass3.G throttle target checkpoint:** Actual saved rail18cm versus static acquisition radius12cm meant the full-power lever lay beyond its idle grab target. Shared ThrottlePose now drives acquisition and presentation; hand delta projects onto the authored rail. Retains0.75/0.25 hysteresis, release barriers,12cm acquisition,4cm clearance query and60cm hard travel from idle. Native regression reproduces the old mismatch, checks five retained settings/no jump,9cm pull to half power, transverse motion, clamps and a banked/moving body basis. Build1 PASS48.19s/8actions; focused PresentationMath1 PASS0.008048s; broader9/9 editor Journey PASS0warnings/errors. Provenancec934e862 validates after work. Fresh serial MCP20212 AUDIT1 reads the actual CockpitClose_V1/Throttle direct PhysicsBody parent/nonphysical state, idle origin approximately(120.000008,-45,40)cm, matching18cm presenter/explorer travel and12cm reach; full saved world/all1079 Content unchanged, productionff410933. Derived rail rows are predictions, not tracked-hand observations. Editor normal close ignored, then only verified-clean owned PID terminated; no owned process remains. No asset/screenshot/new package/physical grip loop/moving-flight/AAA/device acceptance. Current six rendered receipts all UNVERIFIED against new source inventory; native historical passes preserved without repeat. Next populated departure/moving gauges and real tracked-control acceptance. Audit G/docs/audits/2026-09-06-throttle-regrab retains39 payloads1,554,569bytes, all verified against disk and actual Git-index bytes. Committed Ge9880456; six unrelated tracked modifications preserved.


**Pass3.I full STOW/unmoor checkpoint:** Added the sixth explicit rendered campaign ClientUnmoor, preserving27 editor/common+3 legacy tests (36 identities overall). Build1 PASS28.83s/4actions; native client1 PID9156 FAIL near vertical/native255/9.954766s, bound inputs unchanged. Installed Quat::Rotator pole branch and SceneComponent Euler regeneration reproduce the snap at89.95deg in an actual transient hierarchy. Single-axis public rotation-cache repair retains0.02cm/1e-4rad/rigid/collision limits; build2 PASS55.24s/7actions; native GangwayMath PASS0.011958s/zero warnings, including2,001 real hierarchy moves89..90..89. Current provenanceead348cf. Fresh MCP38388/9556 verifies complete saved worlds/clear supported start/all1079 Content hashes. Both clean owned editors ignored normal close and were then terminated with PID/start checks. Client2 PID20044 PASS11.545367s/native0/zero test warnings: full90deg/all6 scene+4 native poses, held raise barrier, actual mapped M release, reset epoch2→3 acknowledged,255 distinct completed frames neutral with held/released M and no recapture. Both native clients exited; inputs unchanged. No screenshot/taxi/flight/compliant tether/shore return/AAA/package/Sense/90Hz acceptance.64 completion,28 reader,13 gate and23 coverage host controls pass; old five-count assertion and early/host MCP orchestration failures retained. New Unmoor CURRENT_PASS; explicitly selected prior Pass3 Gangway PASS is correctly STALE after source change, other four UNVERIFIED. Do not repeat passing scope or use cycle3. G/docs/audits/2026-09-06-gangway-unmoor retains98 payloads43,412,322bytes; all98 verified against disk and actual Git-index bytes. Committed Gbae4f7eb. Six unrelated tracked modifications preserved. Next populated departure/moving controls and gauges; full return/capture/lower/exit, compliant mooring and PSVR2 remain required.


**Pass3.I gangway precision checkpoint:** Validate finite/rigid transforms first, then normalize before angular comparison; original0.02cm/1e-4rad limits retained. Exact retained false-fail pair,91 actual float conversions, quaternion sign, below/above-limit real angular/position errors and corrupt nonunit/scale regressions pass native GangwayMath. Build1 PASS247.60s/8actions; focused test1 refused missing EngineRoot, test2 PASS0.007737s/zero test warnings. Provenance preflight2 refused noncanonical snapshot; canonical up-to-date build3 PASS1.01s, provenance1f78d2fe. Fresh MCP18424 AUDIT1 matches full production/fixture worlds, clear supported capsule and1079 Content hashes; no asset changes. Direct launch auto-review blocked generically; guarded project launcher succeeds. Normal close ignored, then only verified-clean owned editor terminated. Native ClientGangway Pass3 cycle1 PID36748 PASS9.7658s/native0/inputs unchanged: obstruction refusal/removal, actual15.1505degree raise, all6 scene/4 native poses agree, actual minimization/198 stopped frames; mooring stays engaged. No screenshot/full STOW/unmoor/focus restoration/Sense/full journey or package acceptance. Retain passing campaign without repeat; next independent full-STOW/unmoor sub-item. G/docs/audits/2026-09-06-gangway-pose retains53 payloads22,013,069bytes; all53 verified against disk and actual Git-index bytes. Committed G6a910c10. Six unrelated tracked modifications preserved.


**Pass3.F detail pilot parked:** Five CC0 pine textures retained with exact source provenance. AUTHOR1 numeric type failure after four unaccepted texture outputs; AUTHOR2 refused after blocked factory reset; supported home-file reset succeeds; AUTHOR3 fails visible RGB round-trip0.287145 versus0.01 before geometry. Read-only null identifies double sRGB interpretation: linear median0.0599536→0.00489159, alpha maxerror0.000007645. No tree/export/Unreal import/placement. Profile blocks a fourth attempt. G/docs/audits/2026-09-06-canopy-detail retains raw calls/failures and asset provenance. Production1079 Content files unchanged; Blender39672 exited. Next independent native gangway pose repair in Pass3.I; all visual/device/journey acceptance stays open.


**Normals archive/commit verified:** Gc394ed09 retains913 raw/source payloads298,051,551bytes. All913 match disk; actual Git-index ordinary bytes/LFS objects additionally verify all913 payloads plus22 saved Content changes (935 entries:828 ordinary,107 LFS). Six unrelated tracked modifications remain preserved in G; no owned engine process remains. No pass exit/tag or whole-game completion claim.

**Pass3.F normals saved/fresh checkpoint:** AUTHOR2 candidate1938abe1 preserves originals and smooths2969 supported lobes/117226 polygons;80 unrepresentable lobes remain original. EXPORT1 all84 FBXs pass actual serialized normals (maxerror0), eight negative controls rejected. Native collector adds explicit CanopyNormals_V1 scope while retaining old scopes; editor build373.33s/5actions PASS, SeaplaneTools.FoliageCollectorScope PASS0warnings/errors (tool-only test; unchanged27 product inventory). Unreal34368 pilot/rest imports21 assets; all84 MeshDescription/render streams and per-triangle materials pass host correspondence. Fresh32984 audits all saved assets/LODs. Scene APPLY/RESTORE/reapply/SAVE1 changes only21 mesh references, preserving18367 poses, palette,0/220000cm culls, automatic4LODs, all other scene fields. Final28868 AUDIT matches complete saved world/all1079 package hashes/native completed HISM trees.14 Game View images opened: closed lobes shade more smoothly; coarse leaf cards/silhouettes, repetitive trunks, streaked ground, water boundary/shallows and aircraft/dock quality remain AAA FAIL. Map f6daa676→ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb;21 new packages, all1057 other originals unchanged. One visual control used; no new package, populated route or PSVR2/performance claim. Archive G/docs/audits/2026-09-06-canopy-normals being finalized. Next F detail candidate must improve pixels materially, not repeat normal tuning.

**Pass3.F normals derivative:** Blender MCP38828 opens exactcd76d3aa84-object source. Preflight2 bounds requested normal change to60deg; first unrestricted calculation/failure retained. AUTHOR1 refuses before saving because5 first-tree corners differ by up to0.005187 from requested normals. Update/input feedback/sharp-flag probes do not resolve it; no tolerance is widened. AUTHOR2 preserves each entire disconnected lobe that fails0.002 native conversion, including its original normals/smooth/edge flags. Saves/reopens1938abe1 candidate:2969 authored lobes/117226 polygons,80 lobes preserved, all84 meshes with geometry/topology/UV/colour/material/transform unchanged; native max0.001993. EXPORT1 all84 FBXs in explicit cm/axes, triangulation only on temporary copies, oriented topology/materials and normals compared before export. Actual serialized FBX/native import/render verification pending. Originalcd76d3aa source remains byte-identical. No visual or gameplay acceptance; current Content unchanged. Evidence gates/p3-canopy-normals and artifacts/environment/canopy-normals-v1/cycle-2 (not yet archived).

**Pass3.F source/LOD diagnosis:** Blender MCP6676 opens exact9b33bc0b source read-only:21 prototypes,106,906 flat leaf polygons,320,718 effective corner normals within0.041deg of face normals (100% under0.1deg), no modifiers/unit scale. Source remains clean/byte-identical; Blender exits. Native BEGIN1 counted49 hidden historic groups as active and refused before mutation; BEGIN2 verifies49/8086 hidden groups and21/18367 visible groups explicitly. Unreal38256 FORCE0/RESTORE-1/FINISH pass; three close Game View images inspected, foreground faceting remains. Actual per-draw GPU LOD/normal buffers were not captured. One visual diagnostic used. Native complete scene/all1058 saved Content unchanged, normal automatic LOD/camera/Game View restored, clean editor exits. No saved asset/runtime change. Archive G/docs/audits/2026-09-06-canopy-shape retains57 raw/source payloads10,313,282bytes. Committed Ga4c4d7e; all57 raw payloads verified against disk and actual Git-index bytes, all1058 saved Content hashes rechecked unchanged. Next inspect closed lobes versus flat cards before a source normal/detail derivative; no unchanged LOD null repeat. Shape/coverage/full journey/AAA/PSVR2 remain open.


**Pass3.F palette checkpoint:** Native CREATE2, APPLY1/RESTORE1/reapply/SAVE1 and fresh AUDIT1 PASS. Two MI_Leaves_Mid duplicates change only three vector parameters each;32 base fields,16 disabled overrides, parent/scalar/texture values verified.28 slots across21 groups gain olive/deep roles; Mid/bark unchanged. All18,367 transforms, geometry, collision/LOD and0/220000cm culls preserved. Only map and two new assets differ; other1055 original Content files unchanged. Saved map f6daa6761ddc67e897869f8a08a45298db6a9fcddcd6839409c822c00218841e; fresh31712 matches39336 complete world/all1058 hashes.15 Game View images inspected; closer restoration control isolates warmer/deeper variation, but chunky leaf lobes, repetitive trunks and streaked ground remain below target. One visual candidate used; no second tuning required for this scoped change. Both editors restore camera/Game View and exit cleanly. CREATE1's vector setter false-return stopped before save; installed C++ and readback prove unconditional false after write. One unsaved duplicate discarded with39396, all1056 original Content bytes unchanged; exact failure/source retained. Read-only39780 also exited. Archive G/docs/audits/2026-09-06-canopy-palette retains129 raw/source payloads68,547,541bytes. Committed G62e45928; all129 raw payloads verified against disk and actual Git-index bytes, all three saved Content LFS pointers verified. Current package/native runtime receipts predate these assets; no new suite/package or PSVR2/AAA acceptance.


**Pass3.F distance checkpoint:** native unlimited-distance null restores far exterior canopy; restoring1500m reproduces its disappearance. Bounded2200m candidate saved and verified in fresh editor37948 after17888. All21 HISM groups/18,367 transforms, materials, collision and geometry preserved; only map changes to a00e0d43464dfb65940249d97656856f4e727a04ea0cb403dc02b262b181e2c8, other1055 Content files unchanged. Native getter/property readbacks agree; root+fullLOD bounds reach1824.126m in three pinned framings, baseline guard fails and saved/fresh passes.15 native Game View images inspected. Camera/Game View restored, both editors exited. Scoped culling PASS2/3; no third repeat needed. Archive G/docs/audits/2026-09-06-canopy-distance retains104 exact raw/source payloads190,441,875bytes. Committed Gd85f009; all104 raw payloads verified against disk and actual Git-index bytes, current map LFS pointer verified. No new runtime suite/package, moving-pop, stereo or cost acceptance.

**Pass3.F composition orientation:** current transforms match21 source prototypes/18,367 unit-scale instances. Weighted equivalent XY bound diameter p50=5.288m/p90=6.718m; height p50=4.702m; nearest-root spacing p50=4.088m. Bounds are not measured crown silhouette coverage. All leaf roles map to MI_Leaves_Mid. Host audit1 stopped on a duplicated complete object path before output; corrected audit2 passes, source retained. Continue actual shape/colour/coverage diagnosis; altered footprints require renewed ground/route clearance. Historical foliage_runtime_v1 remains frozen; game_tunables now points to the saved canopy_distance.json overlay. No clean-clone reproduction claim.


**Pass3.E control3 —14:10:** Blender MCP35744 authors/exports40,401-point80,000tri backing grid, exact native original affine UVs. Unreal preflight1 refuses unavailable procedural-mesh reader before mutation; preflight2 uses actual MeshDescription. Import1 PID36684/fresh asset BEGIN38200 pass: all source triangles/lattice/UVs agree, maxposition0.000001908cm/UV0.000000043. GPU-buffer normals/UVs remain unverified. Sole mesh APPLY1/RESTORE1/FINISH1 pass full world and Content guards; nine Game View images inspected. Grid reduces exterior wash but retains/inverts aerial square; grey shallows unchanged. Rejected scene assignment, original Engine Plane restored, no map save. One unused grid asset saved; all1055 original Content bytes unchanged, total1056. Native camera/Game View restored, owned editors36684/38200 and clean Blender35744 exited. Archive G/docs/audits/2026-09-06-water-backing retains147 exact raw/source payloads397,403,234bytes, plus canonical diagnostic source/assets. Water visuals PARKED3/3; no fourth tuning control. Committed G58535c9; all147 raw payloads verified against disk and actual Git-index bytes, all four candidate files/pointers match exact hashes. Next F. No new suite/package or gameplay/device acceptance.

**Pass3.E control2 —13:50:** Native PID34260 reads r.VertexFoggingForOpaque=1 (string/int agree). BEGIN/MATCH/RESTORE/FINISH verified: only GEN_DeepOcean material temporarily matches MI_Sand_Island; full world outside its material arrays and all1055 saved Content bytes unchanged. Nine explicit Game View images inspected; square boundary persists, grey pier shallows unchanged. Original MI_DeepOcean, camera and Game View restored, editor clean. No persistent material match accepted. Raw/source copies under G/gates/p3-water-backing and gates/mcp/p3-water-backing-*. One water visual control remains: subdivide the opaque backing to test vertex fog interpolation, without changing global fog or physics.

**Pass3.E diagnosis1 —13:36:** Native probe PID19184 COMPLETE_EXPOSED_FIELDS/zero observation errors; water per-pixel fog still true, existing graph/neutral MPC/FlatWaterProvider0cm. Surface colour is constant, opacity0.44→0.94 by Fresnel; no depth absorption branch. Source/native projection pins the visible exterior corner to2.4km SM_NAV_DeepSeabed at normalized screen(0.41217,0.27777), whereas20km sea corner lies(0.35240,0.11384). Control1 hides only observed render component219, then restores exact visibility/mesh/material properties; square disappears while near-pier grey shallows remain, and restored exterior reproduces square. Seven editor diagnostic images inspected; Game View not verified, editor decorations visible, no formal visual/stereo acceptance. Only map dirty after native visibility toggle; editor discarded without save. All1055 saved Content bytes match dock checkpoint. G/docs/audits/2026-09-06-water-boundary retains54 payloads16,453,927bytes (Gba398941; disk and actual Git-index bytes verified). UE source defines read-only r.VertexFoggingForOpaque default1 and forward shader/platform selection; actual process value not yet read. Sparse opaque backing fog versus material response is the next hypothesis, not a proven root mechanism. No global fog, geometry, physics or persistent scene change; no new suite/package. Keep two remaining controls in this Pass3 water campaign.

**Pass3 B/D checkpoint —13:12:** B native snapshot verifies zero gen:perf,288editable/295total actors,21canopy groups/18,367instances and clear supported shore capsule. D native preflight2/import2/fresh asset AUDIT1 PASS; all32 fields equal same-parent defaults and16 override flags off. Scene preflight1 refused unavailable transform accessor before mutation; corrected preflight2/APPLY1/fresh AUDIT1 pass. Only13 render material arrays change, complete scene state otherwise preserved. Current map91038c1c25f7949ea5dab32387716957440834c92b68ed5bb50577de768f3625; five new assets saved, verified and tracked with Git LFS. Nine matched native views retained; fresh pier/cockpit/deck inspected. Wood grain/seams improve, but pale repetitive wood and solid block geometry remain below target. Shader observations1313pixel/354vertex instructions/8samplers are not VR-cost acceptance; moving/stereo UV check open. Camera/Game View restored. G/docs/audits/2026-09-06-dock-wood retains129 raw payloads131,568,561bytes including failures. Exact source for first failed native override control was not separately snapshotted; native output/hash retained. No C++ changes/build needed.

**Post-wood host-only audit —13:12:**13 PASS/44 FAIL/72 SKIP across129 rows, all reviewed. Earlier30 native test outcomes remain PASS but exact Content bindings omit five new assets and reference old map; coverage now FAIL/UNVERIFIED. All five selected campaigns UNVERIFIED against current Content, including earlier successful Chaos/recovery. A's48/11/70 and2/5 remain its pre-wood snapshot, not current acceptance. No new runtime regression inferred; no engine launched or passing campaign repeated. Retained package p2-recovery-1 also predates wood. Prior Pass2 gangway/startup stay PARKED3/3. C bake prerequisite remains open; E is next. Committed G4784393c; all129 archive payloads verified against disk and actual Git-index bytes, all six saved Content LFS pointers match their native hashes/lengths. Six unrelated tracked modifications preserved.

**Pass3.D wood — preflight2 PASS, import1 FAIL before save:** all32 native fields match same-parent defaults, all16 override flags disabled. Native flag/nested-value controls now use detached struct copies; preflight1 exposed owner-backed refresh and was retained.143 source/25 registration controls pass. Import1 in38580 imported three textures/created master but refused unexposed MaterialInstanceConstantFactoryNew.InitialParent before instance creation. Native inspector confirmed only those four new assets dirty, zero saved files, all1050 existing Content bytes preserved. Owned38580 force-exited to discard them. Installed Factory header confirms InitialParent has no editor visibility; remove that redundant write and use existing verified MaterialEditingLibrary.set_material_instance_parent in build_instance. Next fresh-editor import2/3; no scene assignment or visual acceptance yet. All failures retained under gates/mcp/p3-dock-wood-*.

**Pass3.B scoped fresh inspection PASS —12:48:** serial Unreal MCP discovery/inspect/recovery AUDIT1/inspect PID38580. Full production graph agrees with the saved authoring checkpoint;288 editable/295 total native actors (seven engine-managed actors), zero gen:perf,21 active canopy groups/18,367instances. Production4549fc45 and all1050 Content packages preserved. Actual native shore capsule query has blocking floor/no initial overlap/no blockers. Full per-component render/collision/material/transforms retained; registered state unavailable/null, no new geometry correspondence or moving route acceptance. Evidence gates/p3-world-preflight and gates/mcp/p3-production-world-audit-1. Source900x30m departure corridor remains historical geometric evidence; full route depends on I. C bake remains prerequisite-parked until surface/foliage/assembly changes settle; no stale34-count claim as new measurement. Next independent D: compare all32 native base-property fields (including nested displacement fields) against same-parent defaults; preserve every override guard and transient negative controls before wood import. Existing tool names unchanged; no C++ changes or native build needed.

**Pass3.A completed scope —12:39:** strict selected-receipt reader passes27 synthetic/13 gate/7 retained-build controls. Recovery CURRENT_PASS with original46b4601e archived proof, complete current source/products unchanged. New rendered Chaos campaign1 PID8400 native0/zero warnings,164.244wall/160.964sim seconds, climb36.792s,360.003degree circuit/engine cut111.764s, stable wet landing160.964s. Peak50.627m/s/120.483m; pitch−0.017..11.433degrees;127,587 finite ordered native records, no clamps, maxphysics0.005555556s. Trajectory opened/reviewed; isolated source-default body and feedback pilot only, not player/populated lagoon/Sense/stop/mooring/visual/perf acceptance. Host-only aggregate48 PASS/11 FAIL/70 SKIP, current30/30 automated+2/5 campaigns; Boarding/Gangway/Teleport remain UNVERIFIED for incomplete current bindings. No automatic launch or restamp.160 raw payloads39,778,046bytes retained under G/docs/audits/2026-09-06-current-campaigns. Legacy capture/world/package adapter gaps named; B supplies current production-map/absence-of-gen:perf proof, J current package/startup contract. No unchanged native suite or old capped campaign rerun.

**Pass3.A started:** Replace five unconditional pending campaign rows with a strict read of explicitly selected evidence. Existing Boarding/Gangway/Teleport/Recovery receipts use journey-client-launch-v1; older Boarding lacks the scenario field, and historical ChaosJourney was produced in an isolated B checkout. Stale/foreign/incomplete records must remain unverified, and a native failure must never become PASS. Current build provenance was refreshed by the Pass2 audit; no historical receipt is silently restamped. Keep native run IDs, all source/assets/output hashes, scene/PID/identity checks and separate scopes.

**Pass2 work exit — 11:50:** Corrected full suite cycle2 runs01:42:22–01:45:58UTC:47 PASS/13 FAIL/69 SKIP across129 gates. Native27 editor+3 clients PASS0warnings, current exact30/30 source-bound coverage PASS; five separate campaigns remain UNVERIFIED. Flight.Smoke86.3m/s/454.5m, pitch-79.9..69.4deg is not controlled-flight acceptance. Current build provenanceaab4ca0a. Static Unreal MCP review39616 has288 clean actors, seven views, all1050 Content assets unchanged, production4549fc45. All images opened: six visual rows FAIL, VR integration UNVERIFIED; repeated cliff bands, plain sand/pier/aircraft, sparse uniform canopy and square ocean edge persist. DATA INOP in static editor has no completed runtime data; earlier live-needle proof remains separate. Camera/Game View restored; editor exited11:50:28. Full-suite archives cycle1/2 retain146+148files,4,950,727+4,982,647bytes; current view evidence under G/docs/audits/2026-09-06-pass2-exit. Pass2 is an unfinished work snapshot; all inherited L1/L2 gates remain mandatory. New caps start only after the recorded pass-2 boundary, not from re-labelling a fourth attempt.

**Pass2 exit audit — started:** Reconcile the complete current 30-test automated suite plus five separately required campaigns, retain producer evidence and review current production pixels. Run `G/scripts/game/run_gates.ps1 -NoUba` once with current source and all gates printed; refusals remain evidence. Static MCP views do not supply the missing moving stereo route. Advance the work queue only as an unfinished snapshot with explicit carried failures, not L2 acceptance.

**Pass2 exit audit cycle1:** Native27 editor+3 client tests pass, but aggregate19 PASS/41 FAIL/69 SKIP because run_editor_tests omitted SeaplaneRecoveryTest.cpp from its explicit source hash inventory. Full native/host evidence archived before edits (146 files4,950,727bytes). Corrected that one source row; host inventory checks now compare all source paths and reject a missing recovery row,23/23 controls PASS. Cycle2 repeats the full suite with unchanged runtime/assets; graded capture/performance prerequisites and five current-campaign adapter remain open. No gangway or packaged startup retry.

**Current package — p2-recovery-1 PASS:** BuildCookRun418.40s/native0; strict host PASS,51files1,607,929,485bytes,1264packages including nine maps/27input packages/3teleport dependencies. Path `G/gates/journey-package/build-p2-recovery-1/archive/Windows`. Contains tested manual recovery, production shore marker and prior teleport/instrument/art changes. Public -Flat launcher dry-run resolves the production default and this archive. No new startup/headset run: startup remains PARKED3/3, last19-check startup PASS remains p2-trim-1 shore2. All engine/build/client processes exited. G/docs/audits/2026-09-06-recovery retains current evidence and exact launch/control instructions.

**Manual recovery checkpoint — 11:13, scoped PASS2/3:** Unreal MCP PREFLIGHT/APPLY1 PID30628 adds only one native shore TargetPoint to production and to a separate recovery fixture. Saved production4549fc45 and recovery70871724 each288actors; parked gangway fixture67342b71 unchanged. Fresh AUDIT1/2/3 verify full worlds and all other Content, latestPID22132. New URecoveryWorldSubsystem routes existing menu Hold Reset with shore/water/body/head and actual berth response-table checks, persistent rig/seat teardown, managed physics recreation, same fixed berth constraint, actual BOARD readback and completed neutral stabilization. Build3/5 and both nine-test Journey batches PASS0warnings; final metadata-only build6 provenance46b4601e. Client1 PID25704 returns three times but ten Custom-profile query warnings expose a real clearance defect; retained and superseded. Corrected Client2 PID24260 PASS34.416237s/native0/zero warnings/all bound inputs unchanged: mapped boarding/engine/trim, shore and berth obstruction/refusal/removal, distant inverted moving aircraft under fade, three actual returns with generations2/3/4 and zero thrust/trim/pending retirements, retained rig/components/constraint, held Reset across menus and actual minimization holding before commit. Native shore screenshot2 visually reviewed: AAA FAIL (coarse repetitive cliffs, simple shoreline/water, placeholder pier and aircraft). No gangway raise or startup retry. Automatic hazard detection, safe-air preset, compliant mooring, actual focus restoration/Sense/90Hz/full journey remain open. Source/evidence: G/docs/audits/2026-09-06-recovery (Gfd2a745;245 retained payloads206,840,684bytes, all SHA verified). Required inventory is27 editor+3 legacy clients+5 current campaigns=35; aggregate campaign adapter remains UNVERIFIED. Next: Pass2 exit review and carry parked defects into the next work pass.


**Recovery physics dependency scoped PASS1/3:** Editor build535.44s, provenance d45102fb; native FlightComponent PID30036 PASS0.149715s/native0/zero warnings. Twelve real scene resets at60/90/120Hz clear queued forces/torque, motion and engine/trim, preserve actor/root/components/mass/collision and acknowledge a fresh neutral generation with zero pending retirement tickets. Invalid target and another actor's live constraint refuse without mutating state. Evidence G/docs/audits/2026-09-06-recovery-core. Player Reset, validated shore/berth, common seat teardown and comfort/focus flow remain next; existing package predates this primitive. Gangway/startup remain PARKED3/3.

**Pass2.I clearance derivative saved; gangway campaign PARKED3/3:** Blender author1 crashed in libraries.write; source preserved. Author2 saves the underside-only4cm derivative and preserves185 other objects. First collider export was empty because source objects were hidden; export3 includes them. Unreal import2 preserves the verified render partial and imports the two colliders. Exact native source/render topology, winding, normals, UVs and position comparisons PASS, zero position error. Apply1 PID21404 changes only three mesh references per map; production e7d4d95b, fixture67342b71,287actors each. Fresh AUDIT1 PID14532 verifies all scene semantics and identical native corner bytes. Native coherent step-path contract added, collision/pose tolerances unchanged. Build133.00s/7actions PASS;6 Journey tests PASS0warnings; provenance2ffc4c85. Client3 PID23784 FAIL8.277562s/native255: initial obstruction/refusal/removal/fresh press pass; clears aircraft and moves0.475872deg, then native pose check faults. All inputs unchanged and actual focus true; focus-loss phase, full STOW/unmoor and journey remain unverified. Retained four native bodies have zero position difference; normalized angular error5.012e-10rad, but raw AngularDistance returns0.00039948rad against0.0001rad. Carry normalization of finite/rigid quaternions plus a real-error regression into the next work pass; do not widen tolerances or relabel a fourth campaign attempt. Committed Gaff3ae7. Evidence G/docs/audits/2026-09-06-gangway-clearance:115 raw/source payloads163,510,101bytes, every hash verified. No new package/startup attempt. Continue independent teleport/reset coverage now.

**Previous package and teleport audit (Gcf7b3530):** `G/gates/journey-package/build-p2-teleport-2/archive/Windows`,83.09s BuildCookRun/native0, strict host PASS;51files1,607,413,261bytes,1264 cooked packages with nine maps/27 input packages/3 preview dependencies. Package1 retained FAIL after417.12s BuildCookRun/native0 because preview material was omitted; the one-line explicit Locomotion cook folder fixes inclusion without changing tested runtime/assets. No current packaged startup retry or physical PSVR2/whole journey acceptance. Archive `G/docs/audits/2026-09-06-teleport`:155 raw/source payloads60,746,021bytes, all SHA verified; final native screenshot shows arc and destination disc. Desktop launch/control instructions are in README. Latest native build provenance6d6aa001 remains valid after packaging-config-only edit. Next item reset/recovery: preserve one tracked rig and acknowledged physics/input teardown; RequestNeutralReset alone is not spatial recovery.

**Pass2 teleport scoped PASS3/3:** Fresh MCP AUDIT3 PID17040 preserves full production scene e7d4d95b and two saved assets; no Blender or map mutation needed. Final build7 PASS14.06s,8 Journey tests PASS0warnings, provenance6d6aa001. Client3 PID22788 PASS11.279676s/native0, all inputs unchanged: actual mapped transfer, obstruction refusal/removal, fade/native floor/unchanged tracking, release/menu barriers and real focus suspension. Native screenshot3 reviewed: teal arc and landing disc now both visible; prior eye clipping and lower prompt obstruction corrected. Desktop holdT/Enter, gamepad shoulders; existing Touch candidate right stick forward/click is unverified for Sense. OnFoot11→17 mappings, total57→63. Native packaged boot mapping catalogue and strict host checker now63, required cooked preview material/Cylinder/Sphere included in package contract. Host controls45+8+23+7+38 PASS. Functional desktop scope passes; AAA visuals, complete route, real headset/90Hz remain open. Package1 BuildCookRun417.12s succeeds but host rejects missing runtime-loaded preview material; both engine meshes are present. DefaultGame now explicitly cooks only the new Locomotion folder, with strict inclusion/config controls. Package2 PASS83.09s; no runtime/asset change or startup retry. Next reset/recovery preflight: aircraft RequestNeutralReset only neutralizes/acknowledges controls; it is not spatial recovery. Do not wire IA_Reset to it and claim recovery. Implement the spec's valid shore/mooring recovery with persistent rig and physics/lifetime barriers.

**Pass2 teleport client2/3 PASS (scoped):** Build5 PASS14.62s,8 Journey tests PASS0warnings; fresh MCP AUDIT2 PID22408 preserves scene and saved mappings/material. Client2 PID26268 PASS11.311593s/native0, inputs unchanged:4.23m transfer, live obstruction refusal/removal, fade/native footing/unchanged tracking, held-input and menu barriers, actual minimization suspends state6 and holds capsule under full fade. Preview's near-eye cyan disc is removed. Screenshot review finds the existing lower desktop instruction panel covers the landing marker; move this prompt to the upper view, then same campaign cycle3. Do not spend another attempt on a passing functional theory. No new package/full route/Sense/AAA acceptance yet.

**Pass2 teleport client1/3 — scoped transfer PASS, campaign FAIL:** New runtime arc/landing/fade/tracking and six mappings/one material saved. Build4 PASS12.56s,8 Journey tests PASS0warnings; fresh MCP AUDIT1 PID18900 preserves production e7d4d95b. Client1 PID31056 transfers4.23m and passes obstruction/removal, native floor, fade, tracked pose, held-key and menu/resume controls; fails14.901s/native255 because actual minimized window does not suspend the explorer. The old flat focus guard checked local possession/application lifecycle only. All inputs unchanged; screenshot captured and reviewed: first arc segment clips at the eye into a large cyan disc. Correct real viewport focus polling and skip only near-head visual segments (keep all collision queries), then same campaign cycle2. No full journey/Sense/AAA acceptance; no new package. Gangway/startup remain PARKED3/3.

**Historical teleport preflight (superseded by implementation above):** Read-only source audit confirms both TeleportAim/TeleportCommit actions have the correct canonical types but are reserved/unbound in journey_input_profile.py and have no HandleAction cases. Reset has a1.5s Hold trigger and UI mappings but also no handler. DefaultEngine defines VRHand and AircraftBody; the spec's TeleportSurface trace channel is not configured. Existing accurate COLQ surfaces use IslandTraversalQuery/Pawn/Visibility/VRHand. A teleport implementation needs a documented valid-surface/arc query, slope and full-capsule/head clearance, fade and tracking-space preservation, cancellation/release/focus barriers, visible destination feedback, and actual mapped client evidence. Inspect existing context consumption before adding mappings; retain observed-profile discipline for PSVR2. No teleport/reset source or asset changes yet. Gangway native normalization repair remains parked for the next work pass; do not mix it into this independent sub-item. Gaff3ae7/Sf89523f retain the clearance checkpoint.
**Historical predecessor — superseded by the saved derivative and cycle3 above:**
**Pass2.I gangway campaign2/3 — real departure blocker found:** Separate populated fixture934e2e11 saved via MCP; CREATE1 saved copy but stopped on Save As selection assumption; RECOVER2 saved only PlayerStart then failed the final Python Vector.equals overload. Fresh AUDIT1 PID14652 and AUDIT2 PID1992 verify full saved semantics, supported start and unchanged production494413d3. Client1 PID27112 fails7.376s after mapped boarding because test omitted initial LeftMouseButton release. Test-only correction: build421.71s/4actions PASS,6 Journey editor tests PASS0warnings, provenancec1aa6446. Client2 PID1064 fails8.276s/native255: actual obstruction/refusal/removal and fresh mapped press pass; aircraft PhysicsBody blocks raising. Inputs unchanged. Read-only native SIE probe16144 confirms step lower corner intersects hull box at0.1deg. Proposed underside-only +4cm derivative retains step top/footprint and yields2.333cm hull gap, at least2.132cm with existing conservative arc boxes. Not authored/imported/applied yet. Next: Blender MCP derivative + matching render/query/vehicle exports, Unreal MCP explicit derivative imports/assignments and fresh audits, then same campaign client3. Never ignore aircraft collision or relax gates. No third client attempt has run; focus-stop and full raise/stow/unmoor remain unverified. Evidence G/docs/audits/2026-09-06-gangway-client. All owned processes exited. Committed Gf4fced3: source/fixture/test and95 raw/source payloads,107,661,119bytes, all hashes verified. The third client attempt remains unused until the clearance derivative is ready.

**Current Pass2.G lettering — scoped PASS (Gfc972b5/G86cb309):** Blender MCP author2 preserves all84 non-Panel objects; sourcec17e3058. Export3 produces one21896tri Panel (previous33220); manifest76d4ddf6. Arial Bold labels1.0cm/numbers0.90cm, shorter units; native Blender text bounds have no overlaps. Unreal preflight/import3/apply1 PASS37484; one new asset e6a42d0c, map1124ae75→494413d3. Full world differs only in Panel mesh. Fresh30672 AUDIT PASS, same asset/map hashes/full scene. Both actual SIE Game Views retain all5 needles and valid completed data; seated labels are visibly clearer, actual stereo remains unverified. Native Panel near-zero tangent/bi-normal warnings persist. No C++/input/physics/needle/Blender anchor changes. All owned processes exited. Evidence G/docs/audits/2026-09-06-instrument-lettering:97 raw/source payloads,94,583,112bytes, every SHA verified. Next: gameplay control gaps and moving instrument/full journey verification. No startup retry; existing campaign stays PARKED3/3.

**Latest Pass2.G culling correction PASS (G3b2e0f9); cockpit still PARTIAL:** native runtime nulls isolate the missing lower needles to hardware occlusion queries. Panel-only hide keeps data valid but does not recover them; isolating needles recovers all5; hiding CockpitWell alone recovers sideslip; queries0 recovers all5 with full aircraft, queries1 reproduces failure. Every null explicitly restored, no saved asset changes. Native fix validates full360-degree needle/static DATA enclosure, then shares Panel bounds across6 children. Build70.85s/8actions PASS;6 Journey tests PASS0warnings. Fresh15208 shows5 needles in close/eye/angled views; fresh30088 explicitly sets and verifies Game View and retains5 in close/eye. Global culling stays enabled. Full fresh world, map1124ae75 and7 asset hashes unchanged. Evidence G/docs/audits/2026-09-06-instrument-culling:126 payloads/40,589,582bytes, all SHA verified.

**Previous package:** p2-lettering-1 build/cook/archive and host PASS81.83s,51files/1,606,946,493bytes,1263 packages including the new Panel and unchanged needle assets. Location G/gates/journey-package/build-p2-lettering-1/archive/Windows. Contains lettering, culling, trim, canopy and fog correction. No startup retry: previous campaign stays PARKED3/3; full journey and PSVR2/Sense unverified. Public desktop launch is in the lettering audit. Moored readings are verified; moving-range proof, coarse cockpit/exterior/dock/environment, actual flight return and90Hz headset proof remain open. RPM stays INOP. Successful lettering author2/export3/import3, scene apply1/fresh audit1 and unrelated campaign caps retain their counts.


**Earlier Pass2.G instruments — PARTIAL Gea3eec0, diagnosis superseded by G3b2e0f9 above:** all owned Blender/editor/PIE processes exited; final editor28944 clean,287actors. Author1 preserves78 non-Panel objects, candidate906c7d4b. Export1/import1 refused UV expectation before save; export2/import2 saves seven meshes/34124tri with explicit metric face UVs, manifest8533ab60. Panel/placard near-zero tangent warnings remain. Editor build1 PASS426.71s; first Journey batch5PASS/1FAIL exposed float-PI axis normalisation. Double-precision fix: build2 PASS10.59s, all6 Journey tests PASS0warnings. Production preflight/apply1 PASS23132; map466e7f6d→1124ae75. Fresh28944 verifies all7 asset hashes and full world observation; only Panel reference and7 new components changed. Actual PIE/SIE moored readbacks match all5 readings/rotations, flag hidden, presenter ready. **Visual FAIL:** only airspeed/altitude needles appear; lower VSI/heading/sideslip absent even in closer SIE capture. No packaging until diagnosed. One PIE Panel RenderInMainPass null reconstructed the component, invalidated its parent and revealed DATA INOP; this is not an occlusion proof. Discarded via StopPIE, saved map1124 unchanged. Evidence G/docs/audits/2026-09-06-live-instruments (147 raw/source payloads). Next: narrow native runtime/render/depth diagnosis, then moving readings and legibility; do not assume enabled flags prove pixels. RPM stays INOP. No agents. Current package remains p2-water-fog-1; full journey/PSVR2/AAA acceptance open.

**Pass2.E fog correction PASS (G633716c); remaining water look open:** three bounded controls after canopy:
1) WaterSpec0 reduced distant reflections but left grey shallows; original slot restored;
2) hidden-surface null exposed dark seabed, then visibility restored;
3) per-pixel fog removed the large-plane fog wash. Native compile/save PASS, fresh editor
PID10484 confirms true; eight exposed scope groups and map466e7f6d remain unchanged.
Parent material changes f02da046 ->851d935f. Aerial lagoon sample luma116.5->61.4;
three fresh Game View captures retain the darker pool. This is a saved rendering fix,
not AAA approval or PSVR2 performance proof. Remaining water look is carried forward at
3/3 controls; do not add another current-pass tuning cycle. Package p2-water-fog-1 build/cook/archive PASS in97.26s (51files/1,606,469,850bytes);
no startup retry (existing foreground campaign stays parked3/3). Evidence:
G/docs/audits/2026-09-06-water-fog. Next independent item G: exterior/instruments.

**04:49 package checkpoint:** Gcc36d5b corrects only the stale observer control-status label. p2-trim-2 build/cook/archive PASS in1m53s, 51files/1,606,453,466bytes; editor rebuild8.58s +6 Journey tests PASS. Current-source shore3 PID27932 FAIL17/19 at30.001s: viewport focus=true, foreground=false; dependent advance never starts. Computer Use selected exact returned current-package window39257420, but activation/refresh returned foreground-window/no-process-id; activation unconfirmed, no keys/player movement injected. No editor/client remains. Startup is PARKED3/3; no fourth attempt. Last all19 startup PASS remains p2-trim-1 shore2 PID25680 in3.290s (171 completed samples/1.047s); no activation occurred then. Both builds contain the tested trim; p2-trim-1 differs only in an obsolete informational label. Preserve it as the last startup-passed development build. G/docs/audits/2026-09-06-pitch-trim-package retains all outcomes and launch instructions. Full journey/PSVR2/quality/device acceptance remain open. Continue other Pass2 work; foreground needs diagnosis before a future permitted campaign.

**04:24 trim sub-item PASS:** Editor build30 actions/426.55s; 12 focused native tests PASS (0 warnings), fresh MCP fixture auditPID33660 PASS with actual trim defaults0.25/0.05 and unchanged map/data. New trim campaign cycle1 refused before launch because the caller used the UE parent instead of Engine directory; cycle2 PID37588 PASS in11.865s (native0, inputs unchanged). Mapped up/down, both-button cancellation, hold, menu with trim held, held-key resume suppression and release/repress all pass. No third attempt required. G/docs/audits/2026-09-06-pitch-trim retains44 raw payloads. Runtime trim is implemented; cruise stability/physical Sense/pixel readability remain open. Next J creates a current trim package. Previous p2-boarding-canopy-1 remains last verified package and predates trim.

**03:51 last verified package (before trim):** build-p2-boarding-canopy-1 PASS, native BuildCookRun6m11s,
51 files/1,606,364,266 bytes. Boot1 failed only foreground readiness/dependent advance;
boot2 PID25696 PASS all19 checks in3.243s with184 distinct completed samples/1.053s.
No Computer Use activation or input occurred. Public -Flat launcher also started the
correct world/rig/prompt, but direct Windows capture twice failed SetIsBorderRequired
0x80004002; no resume/walk was injected. Native startupPNG shows readable F prompt,
full fade and34 unbuilt-lighting warnings. G/docs/audits/2026-09-06-current-package.
This package is current for saved canopy and boarding fix; full journey/PSVR2/quality open.

**Latest runtime result:** rendered ClientBoarding3 PASS PID28648,6.71s, zero warnings:
mapped resume, board, seated calibration/confirmation, pitch and neutral release.
Moving tick prerequisites to aircraft selection fixed the transition suspension;
the same-frame completed-pose guard stays enabled. Fresh fixture AUDIT16928 PASS,
six focused Journey tests PASS, inputs unchanged. See
G/docs/audits/2026-09-06-boarding-transition (25 retained payloads).
Package p2-boarding-canopy-1 now passes build and scoped native shore startup. Actual shore route, gangway campaign,
missing actions, full packaged PSVR2 journey and AAA/device acceptance remain open.

**03:27 checkpoint:** Flight.Smoke cycle2 PASS after correcting its extra default-pawn
collider and wall/component/physics clock mismatch. Same four control keys and flight
thresholds; actual completed Chaos observations now drive commands and deadlines.
Cycle1 rejected the noncolliding spectator before spawning; cycle2 checks actual
simulation shapes. Max86.3m/s/454.5m, pitch-79.9..69.4deg: scoped smoke only, not a
controlled landing or lagoon journey. Evidence G/docs/audits/2026-09-06-flight-smoke.
Pass2 ClientBoarding1 refused before process launch because the prior fixture receipt
bound an older runtime DLL. Fresh read-only Unreal MCP fixture AUDIT5376 PASS,
map/data unchanged. Cycle2 PID28616 passed all four resume-held predicates and entered
Boarding, then suspended at the first seat-follow transition with completed-pose
unavailable. Cycle3 source establishes both tick prerequisites at aircraft selection
instead of adding them during PrePhysics Tick; keeps the exact same-frame guard and
adds native frame/sequence diagnostics. Build and six focused Journey tests PASS.
Rendered consequence pending. No package/headset claim.

**Historical canopy scene result:** full canopy placement saved and fresh-editor verified (21groups/18,367instances), current map466e7f6d. See G/docs/audits/2026-09-06-foliage-placement. The new p2-boarding-canopy-1 package includes current Content; pre-canopy packages remain historical. Dock preflight is PARKED3/3 with raw failures. Goal remains active; complete journey, reference quality and device performance unaccepted.

CURRENT PASS: **3 — inherited L1/L2 gaps before release work**. No playable/visual acceptance milestone passed.

**Pass1 exit:** 42 PASS /15 FAIL /67 SKIP across124 rows in376s. Clean build and24 editor tests PASS; legacy input replay/lifetime PASS; Flight.Smoke FAIL with0m/s/1.1m altitude/0degree pitch. All27 automated identities executed; three current campaigns UNVERIFIED. Current package/19 shore checks PASS separately. Performance refused an unproved production flight workload. Seven native Game View images inspected: bare canopy, repetitive cliffs, placeholder dock, pale water, square water boundary; provisional departure camera shows fragments requiring placement/geometry diagnosis. G-JOURNEY UNVERIFIED, manual G-VISUAL FAIL. Full evidence, checklist, all caps and carry-forward are in the exit report.

Dated checkpoints below are history; the topmost current checkpoint and Queue — Pass 3 take precedence.

**Current foliage checkpoint:** All21 saved derivatives pass RECOVER2/fresh AUDIT1 and
host correspondence (G9fd082e). Placement1 failed editor decoration classification;
placement2 failed live-instance retention after component reconstruction. Cycle3
Gd19d905 fixed ordering/reacquisition and passed14 host controls, but native Python
has no set_generate_overlap_events method. Reflected BlueprintSetter functions are
excluded from Python method export. The source/API review missed that distinction.
No instances were added in cycle3, no prototype row passed and no candidate was saved.

PID20668 closed cleanly. G445bb90 retains15 failure/source/baseline-image payloads;
map39b and all1033 protected Content packages hash unchanged. Placement is PARKED3/3;
no fourth current-pass attempt. A prepares next-pass capability-preflight/source only.
Forest appearance, culling and frame timing remain unverified. The fresh dock image
still shows absent canopy, pale water, placeholder timber and coarse aircraft exterior.

**Current harness checkpoint:** G50ac58f/ba2bb82/f0bcdd5 select Journey production defaults,
public URL and cook map, retain neutral Base fallback for explicit test/diagnostic maps,
and give packaged legacy tests an explicit neutral FlightTest map. Root host controls
PASS34 runtime/default,23 coverage,7 client-campaign,24 PERF and22 LOOK. Coverage now
names24 editor plus3 legacy client tests and separately shows3 current client campaigns
UNVERIFIED; all30 identities remain required. Old stills/perf cannot satisfy Journey.
These are source/host results, not a current cooked package or native production boot.

**Current water checkpoint:** Native AUTHOR1/APPLY1 PASS in PID31376, sole OpacityEdge.94
versus.60. Root and independent review reject the actual matched images: warmer/brighter
beige floor, no useful jade/teal/deep-channel gain. ROLLBACK1 PASS restores original sea
slot and full AUTHOR world semantics after explicit save/reload; original materials and
all protected Content unchanged. PID31376 closed cleanly. G63821fc retains28 payloads,
unused child MIC and restored map. No fresh-process AUDIT of the rejected candidate ran.
Current saved map SHA5a73e28e98b9edb144384015b2d1fda881333eebef39de2c074a886f42cb6bca;
raw39b baseline and203408 candidate retained. Original slot is active; no new water look
was accepted. Future foliage needs renewed fresh scene/surface proof against map5a73;
old39b receipt must not bypass the map guard. G4510386 next-pass Python binding correction
passes29 host controls; placement remains PARKED3/3 and is not rerun this pass.

**Current package checkpoint — 6 September:** Build14/six Journey tests and Build15/
FlightComponent test PASS. Package creation cycle1 failed standalone C4459, fixed by
Gfbdc3b5 local constant rename. Cycle2 native BuildCookRun PASS but host refused Zen
virtual cooked paths. Cycle3 uses installed SkipZenStore cook storage and the actual
Windows archive nesting: native/host PASS G45cb5d7,1,597,520,538 bytes/51 files,
1236 IoStore packages including9 maps and27 Journey input packages.

Native shore boot1 PID35780 verifies actual default Journey world/mode, sole possessed
explorer/independent aircraft, nonpenetrating supported floor, authored shore rotation,
mooring, exact57 mappings/activeGlobal100+UI200, Flat0 and completed neutral physics.
Readiness FAIL: ACharacter::Restart reset MOVE_Walking after initial Suspend; viewport
focus composite false, so dependent progression/capture did not pass. No screenshot.
Windows graceful exit returned0 despite explicit native FAIL; never infer readiness
from process status alone. All original package/source bytes unchanged; one generated
Engine/Saved/Config/Windows/Manifest.ini caused the additional host refusal.

G29e631d archives raw failure and enforces suspended movement after Restart without
replacing SavedFootState. Normal GameOnly input mode is selected; OS foreground is not
forced. Native focus/foreground/size/tick observations added, unchanged thresholds.
Exact generated Manifest.ini excluded from immutable package payload; other Engine/Saved
files remain tracked.37 host controls PASS. Build16 passes12 actions in499s with inputs unchanged; six
focused Journey tests PASS PID33476 (G3334b97). UBA appeared stalled, but resumed before
termination ownership validation; no processes were killed and no NoUBA retry ran.
Refreshed package startup-fix-1 native/host PASS Gb9efa92. Boot2 PID29348 confirms
MOVE_None, tick disabled, viewport focus and1280x720; OS foreground=false alone blocks
readiness, and dependent progression/capture remain unpassed. Root uses the initialized
Computer Use skill to explicitly activate the uniquely returned owned game window in
boot3/3; no F, resume or player movement will be injected. Package/source bytes unchanged. Resolved
package-creation step is complete; no fourth same-step retry. ClientBoarding/foliage caps
remain3/3. Current package becomes historical as source changes; full journey/PSVR2,
frame budget, visuals and teleport/trim/reset work remain open.

**Native shore checkpoint:** boot3 PID5928 passes all19 predicates and completes one
1280x720 capture in3.1417s;636 distinct completed physics observations span1.0100s.
Host verification passes current source/cook/package hashes and exact input mappings.
Root pixel review reads the release-F/hold-mouse/press-F prompt and sees34 unbuilt-lighting
objects. Computer Use discovery only; no activation/input action occurred. Native foreground
was true in this run without an established cause. Full run_gates -NoUba suite is running with pre-run evidence retained under
gates/pass1-full-20260906; startup PASS does not advance G-JOURNEY/G-VISUAL or reset parked boarding/foliage campaigns.


The dated checkpoints below are history; the topmost current checkpoint and Queue — Pass 3 take precedence.

**Foliage cycle2 checkpoint:** G627ff17/a8b366f integrates the triangle-bounds supplement
and fixed recovery method. Root346 host controls PASS; separate partial-host verification
PASS for exact16 saved derivatives. Native RECOVER2 PID30740 PASS: audited saved16 first,
created only absent5, preserved all prior package/world bytes. Full21 host correspondence
PASS. PID30740 closed cleanly; fresh PID15664 AUDIT is next before fixed HISM placement.
Original cycle1 remains FAIL/archived; no geometry/appearance/performance acceptance
is inferred from the source/readback proof.


**Current visual checkpoint:** Native PID26188 requests AA method3 after G4131063
replaces obsolete r.DefaultFeature.AntiAliasing with r.AntiAliasingMethod. Matched seat
and oblique views show substantially more complete gauge numerals/labels and switch
text; root and independent review agree. Map39b and16 saved foliage assets unchanged.
G4752f59 retains images/native probe/manifest. Actual view AA/sample allocation, stereo,
motion and performance remain unverified. Previous method4 was a request, not proof
that the image actually rendered TSR. Keep corrected selection; no text mesh repair now.

Water native probe1 PASS COMPLETE_EXPOSED_FIELDS, all observations/source inputs
unchanged: SurfaceForwardShading, Flat0.44/Edge0.94, dark WaterColor, FlatWaterProvider Z0.
R prepares a single OpacityEdge0.60 derived MIC experiment; do not mutate the map until
fixed foliage placement has consumed the fresh aircraft-surface baseline.

Foliage failure is a source measurement defect: rim04 LOD1 includes4 unused control
points; triangles reach512.8085cm while unused point reaches516.0078cm. Native source
and render triangle correspondence pass; no triangle loss. All63 lower LODs inspected,
only this bounds row differs. A prepares separate triangle-referenced bounds supplement
with unchanged0.02cm tolerance, exact failed-run binding, read-only revalidation of16
saved derivatives, then only5 absent imports, followed by all21 host/fresh audit.
PID10408 closed cleanly; failed unsaved rim04 discarded, clean current editor confirmed.


**Current checkpoint — aircraft surfaces and foliage rollout:** Build12 PASS (4 actions,
11.97s), six focused Journey editor tests PASS with no failures/warnings/skips. The initial
unpossessed movement fix is compiled; its rendered client consequence remains unmeasured
and ClientBoarding campaign3/3 remains parked. Build/test archive Gbbf2e50.

Aircraft surface AUTHOR2/APPLY1 PASS PID14480, fresh AUDIT1 PASS PID10408. Production map
39b119da5dc841857a152f7e121b3873b39318e12b90f4ca25d44488941a1ff6 retains ten overrides,
two saved owned materials and the preserved scene. Fresh receipt SHA
515fb8bbdf6db99d37c4e48f8b5a9fd4b19286cd396d1f1ab4aec6a6afec7113.
Matched Game View images show clearer glass and stronger red paint; the clean before
image was already coral-red, so older grey appearance did not prove lost source colour.
Raw receipts/images/source are in G/docs/audits/2026-09-05-aircraft-surfaces/verified-surfaces-1.
Oblique/stereo glass and cockpit text remain unaccepted. B diagnosis Ga7090d0 finds authored
coaming stitches and pilot-facing text, with no duplicate/opposed source triangles;
actual AA settings need a native probe before geometry changes.

Foliage fullbatch source G96cff1b, native corrected profile Ge13dee8/build12, fixed MCP
methods and canonical starting tuning Ge1b5fbb. Root312 host controls PASS. Native
PREFLIGHT1 PASS all21 prototypes in PID10408; IMPORT1 failed at rim04 LOD1 after15 new saved derivatives; pilot plus15 retained, only rim04 unsaved. All preexisting Content bytes unchanged;462 raw/source payloads archived under G/docs/audits/2026-09-05-foliage-native-rollout/partial-import-1 (G16286fa). Fixed recovery and all21 verification required; no placement. Source/DLL
and existing Content bytes frozen through IMPORT and fresh all21 AUDIT. Only then may
fixed21 HISM/18367-instance placement run against the fresh surface receipt above.
Current forest placement, water look, frame budget, package and actual PSVR2 journey
remain open. Water source audit G9727861 prepares read-only native material/render probes.


**21:55 checkpoint:** Build11 FAIL native exit6, frozen inputs unchanged. New foliage
outer FString Name shadows existing per-triangle FName Name (C4456); no other compiler
error was reported. Runtime movement and test objects compiled, but this partial build
is not accepted and no editor reopened. G31d8caa renames only that outer local and its
references to PrototypeName. Build12 now runs4 actions; source/profile correction
is coordinated with A. Focused Journey editor contracts follow full build success.

**21:50 checkpoint:** Build11 starts with frozen C++ inputs: G2977ffa initializes
native default movement only before the initial unpossessed MOVE_None snapshot;
G50c7df7 records the four unchanged ClientBoarding predicates separately. This is
source-supported correction, not a measured/re-run Client3 result; campaign3/3
remains parked. G696eecc extends only the dedicated foliage collector to42 fixed
mesh paths and 21 read-only HISM bounds checks; independent installed-API review found
no blocker. Existing107 navigation helper unchanged. Build and native execution pending.

Material helper G59ee7ce corrects the hidden enum check with explicit fixed-construction
and saved-package proof, not an invented direct hidden-input query. All remaining used
enums were checked against installed source;9 operation host controls still pass.
Cycle2 awaits the rebuilt editor. No persistent aircraft materials have been created.
Pilot thumbnail looks gray/faceted despite custom MI_Leaves_Mid/MI_Bark_Island slots;
it is not evidence of the same shade in a placed HISM scene. Placement/visual check next.

**21:41 checkpoint:** Production-map PIE PID35168 emitted one_possessed_explorer=true
and one_independent_aircraft=true at the beach; initial state remains Suspended.
No input injected, walking or boarding claim; black startup screenshot retained.
PIE stopped and production map bytes unchanged. Gcddfa02 preserves8 payloads.
This was a separate production spawn observation, not a fourth ClientBoarding run.

Surface operation G639c625/8037c48 prepares two materials/ten overrides;9 host controls
PASS. AUTHOR1 on PID37308 failed during transient verification because hidden
MaterialProperty.MP_PIXEL_DEPTH_OFFSET is unavailable in Python. Zero persistent
materials, protected/current inputs unchanged. Gffba18b retains raw refusal/source.
R corrects the API check before cycle2. No material or visual improvement claimed.

**21:23 checkpoint:** First foliage prototype IMPORT PID32432 and fresh AUDIT
PID35168 both pass host/native source correspondence for four LODs (5814/2396/1572/330
triangles). Original LOD0 preserved; lower oriented corners/normals/colors/material
membership match. Saved derivative SHA d7fd195aee6a172a9d521d8e862b80196c154d8eb0f48714dee61b363ffecf8f.
G0cad57e retains the actual asset and 56 raw/source payloads. This proves one mesh,
not HISM placement, forest appearance, culling, performance or a playable result.
A prepares remaining20 prototypes and 21 batches; B prepares aircraft surface operation.

**21:15 checkpoint:** Build10 PASS6actions/441.07s, compiled inputs unchanged.
Rendered Client3 PID17272 verifies initial public F release and0.75s stable pose;
runtime logs Resumed state0 then Approaching state1/Press F to board. The corrected
input driver works. Composite ResumeHeld assertion still fails (context, ground,
held-key); these individual predicates were not recorded. Native exit255, clean
redirect finalization, unchanged inputs. G e8764f5 preserves exact build/test proof.
Campaign3/3 is PARKED: no fourth client attempt this pass. Source diagnosis may
prepare the next pass while root advances first foliage prototype and exterior materials.

Latest XR audit corrects the old version blocker: successful OpenXR1.0 fallback and
SteamVR/OpenXR2.16.7 initialization precede xrStringToPath conformance failure.
Keep conformance check enabled; version pinning does not fix that failure. Actual
PSVR2-ready system/session and head/Sense profile/pose verification remain pending.

**21:05 checkpoint:** Read-only cockpit recovery PASS PID14260, run
cockpit-instance-recovery-1 SHA9a83cfb8f09ddeb6c04d07bf020b3fffd2ab664018d1d87a052f3fbd1fcbe0bd.
Exact saved eb46 candidate has all5 new references, all28 native BP template/instance
contracts and full266+7/107 scene contracts. Original packages unchanged. The crashed
APPLY remains incomplete; this is a distinct successful read-only recovery. Actual
seat viewport shows improved panel but old imported white-looking windscreen blocks
forward view. Native glass is already Translucent/Opacity0.3 and paint has the source
red parameters; both share the legacy FBX Phong parent. Cause is not yet isolated.
R prepares owned explicit PBR red/glass materials with original mesh packages preserved.

Build10 now runs6 actions for the test-only initial F-release correction (Gabbaa3e)
and dedicated foliage collector (G4756d9f). Existing107 navigation helper unchanged.
Foliage pilot Python source Ge576377 has68 host controls PASS but no native import yet.

**20:50 checkpoint:** Client2's unchanged Suspended state has a source-supported
test-driver cause: first F event was Pressed, so startup's known-release guard never
cleared. Rce4ba1d supplies public Released and observes later raw-release/stable view
before the next Pressed. No runtime guard weakened; build10 remains required.

Cockpit assignment1 refused before mutation: expected named NoCollision but all5
native parts are Custom with collision disabled/no weld/no simulation. G663b2f1
preserves those exact flags. Assignment2 wrote five references, passed pre-save
checks and saved map eb46bbab852fc292587628ba05d1e815b0790acbb77cdfdca7876da8d6cda263,
then crashed on reload: Python reference collector held the target Package. The
local dirty-package list spans reload in the recipe. No final builder receipt exists;
wrapper RUNNING is retained as incomplete. Gf1ffafe archives exact original/candidate,
source and crash log. Fresh read-only recovery is next, never a fabricated APPLY PASS.

**20:38 checkpoint:** Production exact repair PASS PID5636; fresh read-only AUDIT
PASS PID8628. Map SHA5caa67cec7c56fa7bed9e60723e364910e1fc9b8f65ce73ee21ed9bc7b210016,
receipt d06a0e596e9db575b286c9532a6ac431e8cd5075869e62401d41af6ed2dff0c6.
All266+7 composition/107 component checks persist; original L_Island unchanged.
Actual dock viewport inspected: coarse gray plane, placeholder orange dock, pale
water, incomplete vegetation. No visual-quality acceptance. Production cockpit
assignment recipe is in preparation against this exact successful rotation audit.

**20:33 checkpoint:** Fixture fresh rotation AUDIT PID3896 PASS/no-op, and normal
p1j-corrected-fixture-fresh-audit-1 PASS with map12cde185…17faaf. The canonical
receipt SHA f64d9c3d88047ab9fdf7d937600bde8b79f78ab93fc41254edc0bbec8d3e7389
now binds production prerequisites. Rendered ClientBoarding2 PID37588 boots one
possessed explorer and independent aircraft on supported dock: spawn failure fixed.
The next assertion fails: mapped F hold/release remains in state6 rather than
resuming near-approach. Native exit255 is captured, all inputs unchanged, redirected
streams drained and no finalization errors. Do not rerun unchanged; investigate
the transition before cycle3. Root is repairing production's two rotations in parallel.

**20:30 checkpoint:** Exact retained fixture repair PASS through Unreal MCP,
run journey-rotation-fixture-repair-1 PID36416. Both existing actors now use
semantic pitch0/yaw90/roll0 with independent native basis verification; StartZ210
uses the measured2cm margin. Save/reload PASS, other state preserved. Map SHA
12cde18511c6aef95a1130893244d4ebf2ff598fa5ab7572dda1d9ef3217faaf.
G073cad2/dab58a2 source and17 focused host controls PASS. Fresh PID3896 is opening;
inputs are frozen through audit. This does not yet establish runtime spawn/boarding.

**20:16 checkpoint:** Actual editor contact probe2 PASS PID36360. At sourceZ208,
Crossarm sweep reports initial overlap and0.000006cm penetration; atZ210 (+2cm),
sweep has no initial overlap, upward walkable normal and no blocking object overlap.
This is editor measurement; the rendered GameMode must still pass. Exact repair
will correct both world rotations, add measured fixture-only2cm start margin and
update its authored tag. Production beach position has no new native offset proof.

All13 new cockpit packages pass a different-PID fresh AUDIT with unchanged bytes,
PID25852 import to36360 audit; G b30ea0f preserves actual assets and raw evidence.
Three dock preflights are parked with zero persistent mutation: enum exposure,
noneditable compression flag, then graph UV input-name failure. All requested
texture properties passed on cycle3. Next source correction does not authorize
an unchanged fourth cycle; current timber remains a placeholder. Client launcher
8 actual host I/O +39 evidence controls PASS in G; client2 awaits scene repair.


**20:01 corrective checkpoint:** Native production ASSEMBLE exposed a shared
pose-authoring bug: Unreal Python Rotator positional arguments follow Roll/Pitch/Yaw,
while the fixture helper supplied semantic Pitch/Yaw/Roll. Native root properties
confirm BOTH retained fixture and production aircraft/PlayerStart are pitch90,
yaw0. Earlier fixture pose PASS used the same constructor and is invalid as
orientation evidence; persisted collision/current-Hull results remain scoped facts.
No playable or visual acceptance is supported by those earlier editor receipts.
R is preparing named-argument authoring, independent quaternion/axis checks and
exact in-place repairs; no actor/map recreation is authorized by the old PASS.

Production COPY passed PID25852 after ignoring only Color/LinearColor allocation
addresses in historical repr. The exact300-actor copy is archived before assembly.
First ASSEMBLE retired137 and added103 (266 editable total), then failed pose
verification before saving. Root saved that candidate through native Unreal MCP
for diagnostic preservation only: map SHA a79d9cf598b0cda3265b6681d7f1c7f396b0d4582bfd46eef59016855391c8dc.
The failed-assembly-1 archive retains9payloads. The original L_Island is unchanged.

Native cockpit preflight and actual five-mesh/eight-material import PASS,
run cockpit-close-import-1; fresh reopen pending. Dockpreflight1 made no persistent
mutation, failed unavailable TextureSourceColorSpace wrapper; B corrects the
unsupported transient factory field while retaining explicit saved color settings.
Client output-stream/DisablePython source fix integrated G4e5f960; no second client.
A's foliage LOD source G604e863 and fixed native plan are retained; native pilot
preparation is underway. No foliage/gameplay/AAA/headset promotion.


**19:42 checkpoint:** The first actual one-component repair passed PID13596;
the two preceding exact guard refusals made no mutation. FreshPID28852 strict
AUDIT passes/no-op with canonical Hull resolution, stable authored identity and
persistent named NoCollision. Saved map b5837cf3d802f423183484ee77339d58ca4cb58b9c1bec2fcda64c6dd0cf868d;
data d4530e1e remains unchanged. G a6833de preserves13 raw/source/map payloads
and tracks the actual fixture map/data. Original L_Island and107 meshes unchanged.

Rendered ClientBoarding cycle1 actually ran PID24480. The GameMode refused
PlayerStart because its capsule lacked clear supported floor; no explorer spawned,
so native test FAIL before boarding/input assertions. Log records native exit255.
Launcher output hashing hit a stdout sharing violation during finalization, leaving
the manifest INCOMPLETE; no host verification is claimed. Preserve both defects.
R is diagnosing exact query/geometry; B is fixing finalization and editor-only
Python startup in the client. No unchanged automatic retry; cycle2 awaits a fix.
Dock PBR source G3145b42/88dfb07 cockpit compile completion correction integrated;
143 dock and25 cockpit host controls PASS, native imports remain unrun.

**19:24 checkpoint:** Build9PASS14actions/530.02s with frozen compiled inputs;
raw archive Gafdbd67. Native GangwayMath and MooringBinding bothPASS PID15200,
exit0/zero test errors and warnings; G a9ebb6c archives the7raw payloads.
FreshPID25556 AUDIT resolved canonical Hull and recognized exact saved fixture
identity, then found a second reload defect: visible Crossarm persisted Custom/
QueryAndPhysics/auto_weld=true. Correct hidden query remains QueryOnly.
G2f7d458 archives native proof and adds exact archived-pair REPAIR_RENDER:
NoCollision named profile/body flags on that component, stable identity tag,
save/reload; no actors or packages recreated. FreshPID13596 is opening to execute.
The original3creation-cycle cap remains parked; this is a separate component fix.
No rendered boarding, actual moving gangway, production map or headset pass yet.

**19:10 checkpoint:** G e5ad997 integrates the durable current-owned Hull resolver
and exact saved-fixture legacy identity recognition;12 host identity controls PASS.
Build9 is running14actions with this fix and G2a372c2 physical gangway. Fresh native
MooringBinding/GangwayMath checks and saved fixture/client execution are next.
G a0f0fe7/e3ebc6b imports/registers the five-part/eight-material cockpit recipe;
25 source controls PASS, actual native preflight/import not yet run.

A foliage source is retained in G a32ff81:18,367 trees/21 batches, source grounding
and lane/route/berth checks PASS. Both valid source views were inspected; sparse,
coarse canopy fails the visual target. LOD derivative is separate and underway.
Root downloaded and inspected three original4K wood PBR maps from Poly Haven,
with source/CC0 provenance and byte hashes. Dedicated MCP material recipe is in
preparation; no native assignment or visual-quality promotion. Current L_Island,
saved fixture and107 navigation meshes remain unchanged.

**18:48 checkpoint:** The third actual fixture creation assembled six actors and
passed checks before save, then failed saved reload: MooringSocketSource=None.
Complete map7cca609f and data d4530e1e plus raw proof are archived under G
`docs/audits/2026-09-05-journey-client-fixture/failed-create-5`. Further recreation
is parked. A durable current-owned Hull resolver and separate authored/execution
identity will allow strict read-only validation of the retained map after rebuild.
ClientBoarding remains unrun. Original L_Island and all107 imported meshes unchanged.

R read-only scene audit passed in freshPID31792:300 editable plus7 world actors;
136 proposed retirements and171 protected actors. Raw inventory/material queries
are archived by Gfac1af9. B gangway c728c103 is integrated as G2a372c2 with47 host
math checks; still unbuilt. G50e3ea0 prepares two focused native checks after build9.
A saved/reopened18,367 correctly supported tree instances;98.8million worst-case
LOD0 triangle-instances require runtime LOD/culling work. Three source composition
previews are underway. No AAA/VR performance or user-headset acceptance is claimed.

**18:14 checkpoint:** Build8PASS15actions/531.90seconds, active-provider getter
and ClientBoarding assertions compiled. The dedicated fixture has not passed:
create1 stopped before mutation on an unavailable Python library; corrected world-
owned ObjectIterator lookup reads the actual provider. Create2 then saved only
blankmapSHA348fbb89 and dataSHA392af3ce before collision enum lookup failed.
Both packages and failures are archived. Dirty transient aircraft edits were
normally discarded; freshPID32920 observes clean canonical300actor L_Island.
R is preparing exact partial recovery and preflight of all collision enum names.

The live eleven-track Pass1 queue is now reconciled with actual progress; Pass0
rows are explicitly historical. A retained cockpit cycle3 source with supported
panel, shaped controls and foot plates; only source CPU preview is accepted as
progress. New terrain foliage placement and physical gangway source continue.
Actual client, island journey, current package, visuals and PSVR2 remain open.

**17:54 checkpoint:** Full107 native import+host correspondence+fresh reopen
collection PASS (initialPID12928, freshPID18144). All saved packages are unchanged;
aggregate retains acceptance_eligible:false. G3da4c93 saves107 packages and the
complete raw geometry collection; the follow-up commit force-tracks ignored receipt
paths. Archive manifest binds444 payloads including historical native module.

Fresh socket, traversal and fixture visual AUDITs all pass/no-op inPID18144. G0ca4714
saves the query mesh and fixture visual; its archive includes26 raw payloads and
build7/focused3. Actual fixture bindings now select those three fresh receipts and
fresh native Crossarm render/query proofs. Build8 is running before map authoring.
The fixture and rendered ClientBoarding test have not yet executed.

**17:47 checkpoint:** Native navigation imports nav-first-3 plus nav-full-01..13
cover all107 assets; all host correspondence checks pass. The sole bad initial
EntranceCliffs package was archived, checked and recovered with corrected FBX
bake settings. Lower LODs contain129 opposite-winding source triangle pairs;
strict corner-attribute matching proves faithful import while retaining the source
quality issue. No LOD0/dock/query/vehicle collision source has that ambiguity.
Fresh-process exact107 collection is next; no level placement or navigation pass.

Mooring socket fresh AUDIT passed PID12928 with unchanged saved bytes. Cockpit
traversal import and separate Hull-relative fixture visual Blueprint creation pass;
26 query convex pieces and the left throttle are verified, but their fresh AUDITs
and actual boarding scene are pending. The active-water getter/client assertion
source is integrated but unbuilt; current editor still uses build7 binaries.

The reconciled water-hidden diagnostic achieved native2-of-2 scope proof for all
three shots, but its whole batch was rejected after bound Python source/cache
changed during capture. It is not promoted. Python bytecode caches are now excluded;
authored source/assets remain bound. One frozen-input retry remains pending.
Pine visual cycles are capped and parked below AAA quality; A is making a separate
cockpit detail candidate. Headset reply remains pending; no PSVR2/AAA gate passed.

**17:14 checkpoint:** Actual base Blueprint fresh verification passed PID6060 with
unchanged f3a38e37 package. Mooring socket creation passed third cycle PID7892;
JourneyHull SHA50605c38, exact source-derived local socket (390,0,4.9999990463)cm.
Earlier socket failures were protected inventory access and an unexposed import
flag; only an unsaved duplicate was discarded. The final recipe reads actual
socket inventory/transform and explicitly relies on constructor policy for the
unexposed flag. Original32 L1, base Blueprint and map bytes remain unchanged.

Seat-obstruction rejection G47ee91f builds successfully (build7, ten actions,
233.60seconds); focused3 PID37204 passes exact12 component tests, native0 and
zero test errors/warnings. Actual imported-collider/client rejection still pending.
The complete eight-file cockpit source bundle is staged and verified (source-only).

Navigation preflight first refused the offloaded DLL path; fixed containment keeps
source inputs inside G while binding the exact resolved native DLL separately.
First actual import nav-first-2 saved only EntranceCliffs, then its native readback
detected a -90-degree yaw. The exact bad package (8ca15c15), binary and failure
receipts are archived before recovery. R diagnosed scene-transform baking on
already baked world vertices; a bounded settings/verifier correction is next.
No navigation mesh or scene acceptance follows from the failed import.

Read-only water audit PID7892 observes GEN_Sea/GEN_DeepOcean and all three retired
hidden legacy surfaces, with no unknown observable fields. The new water-only
diagnostic scope binds this map/receipt, expects2 components and removes the
hidden-only foam material. Native registration/full-predicate validation remains
the next capture's responsibility; normal materials/map/captures are unchanged.
The headset connection question remains pending. No PSVR2 or AAA gate is passed.

**16:49 checkpoint:** G 11b3eef saves the actual visual Blueprint after the third
creation cycle and archives 64 raw MCP payloads plus 28 package pins. It has 28
visual parts and one presentation component; no boarding clearance or flight setup
is assigned. Blueprint SHA256 is f3a38e371339b2172ce26ce3d02581be3da6b85a7360145a83e36516d6e785eb.
Fresh-process readback remains next. Mooring socket derivative recipe is registered
but has not run. Build 4 compiled ClientBoarding then failed its motion-controller
link; G 8753ba1 supplies the missing HeadMountedDisplay dependency. Build 5 stopped
before UnrealBuildTool because EngineRoot was omitted. Build 6 with the explicit
engine path passes five actions in 23.93 seconds, including the new navigation
readback library (G 9155c9e). Focused component checks cycle 2 are running.

A freezes navigation source at 3b94912f, profile 7908d1c3, final blend 2aabed0f.
The staged G import profile 80609458 binds 889 files / 107 assets / 176 FBXs;
all staged hashes match. First scoped native import and independent correspondence
are pending; no level replacement is claimed. A's separate cockpit source has a
real opening and left-side throttle derivative. Normal seated head/hand checks
pass, but 25/245 upper seat-adjustment samples hit the wing; B is adding actual
collision rejection before accepting calibration. Hull-relative versus root-relative
anchor frames must be explicitly reconciled before fixture authoring.

The water-hidden diagnostic refused its outdated 3-component scope after finding
2 eligible components; no material/visibility change or useful diagnostic image
is claimed. G 37f2bdd fixes native capture exit-handle retention, tested with actual
exit codes 0 and 7. Current level and three accepted-as-evidence captures remain
unchanged and visibly below the requested quality. A fresh native water-component
inventory is required before retrying. The headset connection question is pending.

**16:18 checkpoint:** Native MCP input authoring passed in PID 10540; fresh PID 37056
verified twenty actions, six contexts and config with all 27 package hashes unchanged.
The first unsaved input attempt failed the Python library name; correction dc85d6d
uses the installed `InputLibrary` ScriptName and validates keys before allocating assets.
Aircraft Blueprint authoring has two actual creation cycles: first compiled but failed
the parent getter; second compiled but found repeated SDS handles for the same template.
The intervening run ID 2 was refused before execution because of unsaved packages.
Native ActorTools/ObjectTools readback shows 36 unique components, including 28 correctly
tagged visual parts and one presentation component. G 43d10ef deduplicates exact object
paths and compares resolved parent objects, retaining rejection of distinct duplicate
parts. Third actual creation cycle is pending; no Blueprint package is saved yet.

**16:06 checkpoint:** G c6ace44 integrates B runtime; G 7bc4ff3 integrates native
prompts; G f1900c7/6668edf integrates aircraft presentation and its UHT declaration
correction. Build 1 passed 45 actions; presentation build 2 failed the header parser;
build 3 passed eight actions in 13.73 seconds. PID 28924 passed all twelve focused
editor identities, zero test errors/warnings, native zero and unchanged bound inputs.
G `docs/audits/2026-09-05-populated-journey-integration` preserves all failures and passes.
The actual input assets and visual Blueprint remain unauthored; G e5dbab5 adds the
native presentation component to their MCP recipe. No rendered or headset pass follows.

A's UV-only correction passed independent UV1 overlap checks on 105 meshes, with
unchanged route geometry. Fresh navigation sampling retains the 900 x 30 m lane,
minimum 7.23118 m depth and supported 43.683 m walking route. Final FBX verification
found lower-LOD normal defects; export correction is pending before bundle freeze.
B f8fd1eb adds a source-only, rendered-client boarding test; it requires a separate
authored near-approach fixture and real focus. The production shore route is separate.
The headset connection question remains pending; independent construction continues.

**15:46 checkpoint:** L1 cycle2 native MCP recovery PASS in PID28244. All28 meshes,
47,840 triangles, four materials, exact section roles and five source UCX hulls passed
before metadata saves. Fresh PID27300 no-op PASS, all32package bytes unchanged, original
300actor map/selection preserved, no dirty packages. Assets still need runtime assembly,
separate cockpit traversal collision, animations and visual review. G c1d976f prepares
the visual Blueprint recipe; it has not run. G b5fa7b0 retains fresh sky parameter proof.

B0226ddbf passes build3 and all11 focused identities, zero errors/warnings. Actual
ChaosJourney client2 PASS/native0:40m/s+100m at36.7891s, full360.0004-degree circuit at
111.8280s, engine cut then stable two-second wet landing at161.0222s. Max50.626m/s and
120.481m, minCG-0.1353m, no clamps. The19missing visual-mesh warnings belong to the sparse
physics fixture; no populated island/shore/Sense run is accepted. Re-mooring now checks
an actual reviewed mesh bow socket within50cm of its original berth socket.

D2c8d5c3/e27e314 prepares native confirmation prompts: VR compositor layer and desktop
HUD, with unchanged state/input guards. Source is not compiled yet. A's176mesh navigable
source has23sectors and conventional LODs with zero boundary displacement; independent
UV1 overlap detection found a defect and a UV-only repair is underway before acceptance.
The15:33device-name check finds both Sense controllers, no headset match. User reply and
actual OpenXR/headset verification remain pending.

**15:21 checkpoint:** First L1 native MCP cycle saved 32 packages in S21_L1, then failed:
Interchange uses FBX Geometry names (Hull_L1, AileronL_L1), whereas the initial profile
expected canonical Model names (Hull, AileronL). No provenance metadata was stamped and
no map/actor changed. Root retains the exact failure and saved hashes; the correction
derives Geometry/Model links from the pinned binary and independently matches Blender's
parser. Thirty-three host controls pass, including exact partial-import recovery refusals.
Engine geometry/section/UCX checks must pass before any metadata save; cycle 2 and fresh
no-op are pending. This does not yet replace the runtime aircraft.

Fresh editor 13520 confirms the persisted photographic sky, brightness 1.55 and unchanged
tint (0.93,0.99,1.16,1). B's pending MoorToggle is separate from engine start and requires
seated owner, low speed/tilt, zero throttle and explicitly reviewed STOW/clear gangway
fixture plus live clearance. Re-moor is restricted to the original berth; no teleport.
R's upcoming client test measures actual Chaos takeoff, circuit and engine-off landing.
A is preparing bounded near-route detail/LODs/query and aircraft collision; the 900 x 30 m
lane, original berth and lifting gangway remain fixed. No headset reply or device pass yet.

**15:05 checkpoint:** G b116dbf/434bc0a retains the photographic sky comparison and all 58
raw evidence payloads. Three fresh images inspected; oversized procedural cloud shapes are
gone, but little photographic cloud detail is visible in the current framing. Full sun/
horizon/stereo review remains open. Map bytes are unchanged; capture manifest is
`088c893d261def646fdb69c6257c95c50fe83f58cfb81d1d2938074ffa88760e`.
Water colour, seabed edge, coarse trees and cliff repetition remain major visual defects.

B 21bf82e closes the awake adapter spike: 121 actual force callbacks across 60/90/120 Hz
and hitch scenarios, eight body recreations and four queued scene retirements pass.
Production integration checkpoint 1cdb36c then builds and passes all eight focused native
identities (zero errors/warnings). Sleeping-neutral, wake-on-command, reset barrier, completed
body pose, recreation and measured torque/COM impulse pass. Source is still isolated in B;
no real takeoff/circuit/landing or PSVR2 journey is accepted. Explicit desktop development
camera source 43b1bdf is included in B as 466ddb8, without changing the VR tracking guards.
G 022beab prepares twenty input actions/six contexts and a fixed MCP builder; assets and
Sense mapping verification remain pending. Teleport is reserved/unbound; several loop actions
are still being implemented. A headset connection question is pending; independent work continues.

R's default-flat generated-water facade e6a2af0 is integrated in B source but not activated.
R L1 importer abe0fc4 is integrated in G as edad186; 26 host controls pass. The seven protected
aircraft inputs are staged under artifacts/aircraft/S21-L1-recovered-12234a1-v1. Native MCP
import is next, with a separate S21_L1 destination. This does not solve the legacy solid
UCX hull's cockpit query clearance. A's pine source has 10,702/4,416/1,122/4 triangles and
finer needle silhouettes, but dark/procedural appearance and runtime costs remain unaccepted.

**14:32 checkpoint (supersedes pending claims below):** D3 is retained at G a473a97;
all three captures were inspected. Bypassing sediment-as-AO restores pale limestone and
reduces the measured cove rock contrast from 91.91:1 to 8.32:1. The three rock cycles are
closed; other sand/prop/detail work remains. F is retained at af1ef9b: named used-FBX-slot
resolution corrected 24 of 41 foliage components (20,271 instances). Fresh-editor verification
and the final saved-map comparison preserve instance transforms, meshes, collision and all
other recorded component state. Twelve focused host checks pass. Three new images show
green crowns and visible trunks; coarse leaves, repetitive cliffs, pale water and cartoon
clouds remain. The legacy diagnostic is incomplete at 54/55 identities (37 PASS/17 FAIL),
not visual acceptance. Current map SHA256 is
`7ad26db25263392381d7155b7e6d8d90f6ba68ef08ad397d18ad37dfb8ad343f`;
capture manifest SHA256 is
`007b0dd143bb1fcb2c898cf336e3b7a7af758377bc012b9994d7ab65a0cc336e`.
G a1e9059 preserves all 81 D2/D3/F archive payloads byte-exact in Git.

B has compiled the boarding candidate, pure flight kernel and Chaos bridge in isolation.
The adapter remains inactive in production. Its first three bounded runs passed five
protocol identities but exposed a required empty PreSimulate override, then an initial reset
failure: the zero-gravity fixture sleeps after two worker-thread PreIntegrate callbacks
(each 0.005555556 s), making the body unavailable. B now owns one narrowly scoped correction
for a never-sleep timing fixture; real sleeping-body activation remains an explicit runtime
contract to test. No cadence, force, teardown or gameplay pass is inferred yet.

R's wave source bad13210 passes 528 host golden cases, MSVC/DXC compilation and continuity/
coordinate-shift controls. It is a generated zero-horizontal-displacement heightfield,
not accepted GPU/material/runtime water. The facade remains default-flat until integration.
A's navigation candidate b07c43e has a sampled 900 x 30 m lane and corrected lifting gangway;
runtime interlock, final sectors/LODs/collision and Unreal traversal remain unimplemented.
A's tree preflight 55f4d19 rejects the 416,451-triangle whole pine for mass foliage and retains
its 238-triangle twig as input to one compact crown/atlas candidate. No scatter was replaced.

**14:01 material checkpoint:** D2 pale texture set retained at G 3506ea9 with 31 archived
payloads; all three images inspected. The incomplete legacy diagnostic improves to
35 PASS/19 FAIL (54/55 identities), still no G-VISUAL pass. D3 corrects a proven semantic
defect: the pinned sector FBX carries sediment/sand in MASKS.A, whereas M_Rock interpreted
it as cavity openness. Current dry plateau alpha is zero; outer cliff means are 0.148–0.175.
Native MCP sets only RockCavityAmount 0.85 -> 0 and saves. The first fresh cove image shows
pale limestone restored; the remaining images and final measurement are pending.
A's independent source audit is c046eee; proper cavity export remains separate future work.
R's pure flight kernel d090ca7 passes 312 host comparison cases and deliberate mutations;
it remains unwired/uncompiled in Unreal. The existing flight failure is not promoted.

**13:46 checkpoint:** the fresh editor confirms RockDryRoughness 0.82 is the saved roughness
connection. D2 changes only the four MI_Rock base/normal texture overrides to the existing
T_Limestone_Reference_*_v2 assets; capture review is pending. No map/exposure change.
F preflight passes on 41 HISM / 20,271 instances; 24 components need material corrections.
The independent binary FBX audit now accounts for Interchange pruning unused material slots.
Two failed read-only preflights made no scene changes; 12 focused host controls pass. F apply
and fresh-process verification remain due after the isolated D2 comparison and E work.
Boarding candidate 8ae862f passes its editor build and both focused native tests (24.83 s,
zero errors/warnings); no Sense mappings or physical journey acceptance yet.
A recovered the current aircraft after an isolated sparse-checkout operation removed ignored
exports. Protected recovery commit 12234a1 contains newly verified blend/FBX identities (157
FBX checks and three mutation controls); original sidecar bytes are restored, original binary
hashes are not. The accepted G bundle was unaffected. Coarse navigation is now being measured
from Blender geometry, not yet imported into Unreal.

**13:22 surface checkpoint:** P1.D cycle 1 replaces the confirmed albedo-red-channel roughness
connection with configurable RockDryRoughness 0.82 through native Unreal MCP material tools.
Compile/save/editor readback PASS; all three fresh captures inspected. Blue-white glossy crack
highlights are removed, but colour/texture repetition and other scene defects remain. Retain
the improvement; fresh-editor graph check due next. G/docs/audits/2026-09-05-rock-roughness/
binds 27 payloads. Standalone legacy grading returned 54/55 identities (32 PASS/22 FAIL), missing
ue02 saturation-in-water; exact-catalogue consumer must reject completeness. No visual gate passes.
B boarding editor build passed cycle 2; focused tests are running, not yet passed. F named-slot
repair is integrated as source only (11 host checks); canopy/bark inversion is proven in FBX.

**13:04 checkpoint:** all three normal captures completed against map `b78932f8…ff76f8`.
The P1.C sky regression is corrected through Unreal MCP: the builder now accepts only the
configured Engine sphere, spawns it when absent, and verifies its 16000 scale, material,
visibility and NoCollision after reopen. The wrongly adopted legacy arch was restored to its
hidden rock state. The cove image confirms a visible sky; coarse clouds, glossy brown cliffs,
brown canopy and pale water still fail the visual target. No exposure/material values were
changed for this sky correction. Evidence: G/gates/mcp/p1c-sky-r1/ and renders/game/_manifest.json.
P1.B's prior three images and all import/repair receipts are preserved byte-for-byte in
G/docs/audits/2026-09-05-world-mcp/ (67 payloads). WORLD.build/repeat-build/LOD/navigation
remain UNVERIFIED after the three-import cap. P1.C bake/cascade acceptance also remains
UNVERIFIED: generated-sector lightmap density/LODs and the replacement departure layout
need preparation before an expensive production bake. Continue independent surface work.

Isolated source candidates: aircraft cockpit `6f8d7cb` (94 persisted export checks; static
dials only), route audit `ebe0165` (900 x 30 m analytical departure proposal, unmeshed), and
boarding `4e5d251` (uncompiled, currently receiving review fixes). None is runtime acceptance.

P1.B cycle 1 (12:12–12:17): Unreal MCP preflight/cleanup PASS; fresh editor import resolved
all 46 sector / 49 prop / 41 foliage meshes from their current tasks. Bounds then rejected
a 100x scale error before spawning generated world actors. The frozen FBXs have centimetre
metadata and model scale ~100; the importer applied another 100 offset. Cycle 2 changes only
the FBX offset to identity, retaining manifest/CSV metres-to-centimetres conversion and all
bounds checks. Full Content backup remains available; saved imported assets currently reflect
the rejected oversized attempt until reimport. Lighting was removed by cleanup and must be
restored through its deterministic builder before appearance review. Evidence:
G/gates/mcp/p1b-r1-{preflight,cleanup,build}/. No world gate is promoted yet.

Cycle 2 passed the real bounds check, then failed at the first foliage transform because UE
5.8's Transform constructor takes Rotator rather than Quat. The 95 partial generated actors
were unsaved and discarded on editor close; the next fresh inspect restored 157 actors with
no dirty packages. Cycle 3 uses Quat.rotator() at that constructor boundary. Native preflight
proves identity and tilted rotation/translation/scale preservation (quaternion agreement 1
and 0.9999999999999999). Resolver host controls remain 27/27 PASS. A passing third build still
requires the no-change repeat/save-reopen verification; another functional failure reaches
this integration step's cap and must be parked with a usable scene restored.

## 2026-09-05 audit checkpoint — read before the historical log

**12:04 update supersedes pending full-suite claims:** the no-skip-flags attempt completed
in 466.06 seconds, with all 106 unique rows: 71 PASS / 32 FAIL / 3 SKIP. All 13 required
tests executed (12 PASS / Flight.Smoke FAIL), and the fresh 55-row look result is 34/21.
PERF.run refused at 18% background GPU use before capture. Four numeric PERF rows consumed
an older summary; none is accepted, including the reported CPU PASS. The consumer correction
now marks them UNVERIFIED (24 host controls PASS in both PowerShell versions; focused report
106 unique rows, 65 PASS / 31 FAIL / 10 SKIP). The complete raw report, 29-file hash-verified archive and corrected
execution interpretation are in G/docs/audits/2026-09-05-full-suite.md. This is an attempted
suite timing, not proof that every required stage executed or that performance passes.

The previous task briefly resumed and wrote coverage provenance/state-whitelist/stderr fixes
around 11:19–11:23. Those changes are preserved; the 11:45 suite used them. At 12:04 the prior
task was verified idle/interrupted and both relevant children completed, with no Unreal/build
process running. Current ownership continues under runbook §1. A bounded read-only review
reconciled those changes: 23/23 coverage host controls and the actual PowerShell 5.1 stderr
and snapshot-mutation controls passed. No user handoff approval is pending.

P1.A1 functional null modes, exact test coverage, capture freshness and level inventory have
actual evidence. Clean performance measurement remains parked on ambient GPU load. Advance
to P1.B after the focused perf-consumer check, retaining the full 845-file Content backup.
Do not repeat all diagnostics merely to refresh hashes that the world rebuild will supersede.

**11:49 update supersedes earlier pending diagnostic/test claims:** all 13 required tests
ran; coverage PASS, product FAIL (12 PASS / Flight.Smoke FAIL). The bound checkpoint is
G/docs/audits/2026-09-05-test-coverage-13.md. Five visual diagnostic sets completed (15 PNGs),
and kinematic mode produced 600 stationary post-warm-up camera samples with zero span.
Its explicit busy-GPU run is functional proof only: ambient GPU 23%, no performance acceptance.
G/docs/audits/2026-09-05-null-mode-diagnostics.md preserves the effects and limitations.
Fresh level audit 4BB5A1FA…D4DBB passes surfaces/foliage/integrity; map ec36c09b… and content
remain unchanged. Null scope was rechecked (water 3, rock 16, flat water 1, plants 32/7,624)
before rebinding only the audit hash in tunables. Full suite timing/report remains pending.

Host probe sees two Sense controllers and SteamVR as active OpenXR runtime, but no HMD.
No physical PSVR2 acceptance is claimed. Analytical flight diagnosis reproduces the observed
20.96 m/s terminal equilibrium; water drag balances thrust and lift is insufficient. Timing
repair and pitch-sign correction alone cannot solve takeoff. See
G/docs/audits/2026-09-05-flight-equilibrium.md for source-bound predictions and P1.H experiments.

**10:10 runtime update supersedes freshness/status claims below:** a clean build and all ten
required test identities ran. Coverage PASS, product FAIL (nine PASS; Flight.Smoke FAIL at
21.0 m/s / 1.1 m altitude). The previous one-test/overwritten-flight-report defect is closed.
G/docs/audits/2026-09-05-test-coverage.md and its bound archive retain the evidence.
The clean build changes DLL bindings: previous level audits and three-shot captures are
historical until refreshed. Current focused aggregate correctly rejects those bindings;
the visual inventory repair is committed at game `814a0cf`. A focused run retains all 55
visual identities as SKIP/UNVERIFIED, with 101 unique total rows and no duplicate identities.
The three new null-mode contract tests expand the next required suite to 13 identities;
all three passed in-engine at 10:49 after the diagnostic build. The expanded full suite
started at 11:10 after correcting its remaining seven-editor-test guard. No current full
suite, packaged journey or PSVR2 acceptance is claimed.

**11:11 null-mode checkpoint:** four diagnostic material copies were created, compiled and
saved through Unreal MCP and read back after a restart; production map/material hashes are
unchanged. Runtime effects still require actual captures. The first disabled capture was
correctly rejected for an input mutation during the run. Host validation now independently
checks selected before/after effects and water state (134 controls PASS); unselected component
invariance relies on the reviewed C++ whole-world comparator. All sources are frozen for
runtime verification. A hash-verified backup of all 845 Content files is retained at
G/backups/2026-09-05-p1b-before-world before any P1.B import can overwrite assets.

User priority: high-quality environment; references are style/rough shape, not metre-scale
targets. Shore movement, boarding, Sense cockpit controls and lagoon departure are mandatory.
See [audit](../../../seaplane-vr-game/docs/audits/2026-09-05-execution-audit.md) and
[style brief](../../../seaplane-vr-game/docs/reference/style-2026-09-05/README.md).

- Pass 0 is a tagged work snapshot: six recorded L0 tracks, five parked; no successful takeoff
  or complete PSVR2 journey is evidenced.
- Last no-skip suite snapshot remains 07:05: 60 PASS / 32 FAIL / 1 SKIP / 1 INFO, with 21
  old-look reds. Latest focused aggregate (90 rows) is 57 PASS / 28 FAIL / 4 SKIP / 1 INFO;
  it used a one-test report and skipped build/capture/perf, so it is not a replacement full suite.
- The implementation session completed P1.A1 level-audit recovery during this audit, at game
  commit 2acfb6c. Refreshed level evidence 8602ef65…54415 has current source bindings, 19/19
  integrity, 7/7 surfaces and 11/11 foliage. Preserve that progress; null/coverage work remains.
- Game commit 059d7ff and docs commit c92e37d close source-bound capture freshness. The current
  schema-2 manifest binds map ec36c09b…, both checkouts, engine/runtime, bundle, all reachable
  inputs and the exact three PNGs; 13/13 negative-control self-tests and independent review pass.
  The unchanged 34/55 look result is now current, honest product evidence rather than a stale set.
- Flight.Smoke is ClientContext and absent from the editor report. flight_test.json PASS
  belongs to Input.Pass0Replay. CSV presence is not flight acceptance; P1.A1 owns this repair.
- Physics callback still dereferences Data Asset/hydro/subsystem objects contrary to spec §9.4.
  P1.H must establish the POD bridge, lifetime fence and simulation-time tests.
- Follow-up source audit: UE 5.8.2 AddCustomPhysics invokes its delegate immediately with the
  scene frame delta. Existing callback counts do not prove substeps. P1.H must first measure
  and select the integration adapter; PreIntegrate is untested. Evidence:
  G/docs/audits/2026-09-05-chaos-execution-path.md. Runtime gate status remains unchanged.
- No engine, package or headset test was run by this documentation audit. The other task's
  runtime ownership, commits and dirty paths are preserved; no gameplay gate was promoted.
- User clarification received 2026-09-05: Unreal is the only playable runtime; Blender may
  create assets. Unity is not required. Blender MCP and Unreal MCP are the requested asset/scene
  authoring interfaces. U-7 is resolved; no product gate is promoted by this scope correction.

Product acceptance: G-JOURNEY **UNVERIFIED / implementation incomplete**;
G-VISUAL **FAIL on inspected diagnostics / current formal review pending**;
G-PERF device **UNVERIFIED**, proxy baseline **over budget**.
Parking preserves evidence and work order; required outcomes cannot be parked into completion.

## Isolated MCP preparation — 2026-09-05 09:10 +10:00

Session 01a06e5e keeps the existing ACTIVE owner above. Independent work is prepared in
`C:/Users/User/Desktop/seaplane-vr-assets-mcp`, branch `codex/mcp-aircraft-source-repair`,
commit `8343683` (base 059d7ff). Main aircraft content and gameplay code remain unchanged.

- Official Blender Lab MCP is installed in an isolated local profile. Setup/restart and a
  deliberate execution-error control passed. See G/scripts/mcp/README.md. Its dedicated
  addon uses 127.0.0.1:9876; process facts are in G/.runtime_logs/blender-mcp-process.json.
- Blender MCP generated/saved the prepared aircraft. Source-only validation is 29/29 PASS:
  centimetre vertices, 1050 cm span, preserved hinge/UCX/pivot/sidecar data, red Hull shader
  data and all 33 smoothing layers. Four viewport colours previously exported grey; the
  shader fix is included. See G/docs/audits/2026-09-05-aircraft-source-repair.md.
- P1.G integration still requires Unreal MCP import, fresh-process reload/no-op, compile/save,
  geometry/collision and visual checks. The prepared aircraft is still a primitive blockout;
  G-AIRCRAFT and G-VISUAL are not promoted. Importer provenance should also bind its own hash.
- P1.B preparation: current task-owned import results should replace destination-wide suffix
  matching for 46 sectors / 49 props / 41 foliage meshes. All 41 old foliage meshes are still
  referenced; do not relocate them before replacement-world proof. See
  G/docs/audits/2026-09-05-world-import-resolution.md.
- P1.H source audit and corrected runtime contract require the actual substep adapter spike
  before tuning. No solver API candidate is declared tested.
- At 09:10 a handoff choice was pending. It was resolved at 09:58 by verified idle/interrupted
  prior-session status and an empty Unreal/build process inventory, as allowed by runbook §1.
  The new owner preserves the prior task's dirty implementation rather than discarding it.

## Isolated aircraft geometry checkpoint — 2026-09-05 09:38 +10:00

Session 01a06e5e completed source preparation in the same isolated asset worktree, commit
`29dc60f` on `codex/mcp-aircraft-source-repair` (after 8343683). ACTIVE ownership and the
runtime queue above remain unchanged; this is not an Unreal import or an L1 gate promotion.

- Blender MCP built, saved and reopened an L1 candidate with a curved hull, actual cockpit
  cutout/lining, cambered wing and separated ailerons. Original physical parameters/pivots
  are preserved. Five changed meshes pass manifold, degeneracy and positive-volume checks.
- Independent persisted-FBX verification is 32/32 PASS: 28 render meshes, five UCX helpers,
  45 model/marker transforms and hierarchy, centimetre units, four materials, 9,976 render
  triangles and current source hashes. FBX SHA-256 7122e358…ae9a1.
- Two fixed-light CPU studio views were rendered through Blender MCP and inspected. They
  show the new curves/opening, but primitive floats, tail, engine, prop and cockpit controls
  remain visible. This is below the aircraft visual target; G-VISUAL stays unpassed.
- The source FBX/blend and baseline are under the asset worktree's
  `exports/aircraft/L1_candidate/`. Reproduction scripts, MCP setup and numeric/render evidence
  are committed. Main review copy: G/docs/audits/2026-09-05-aircraft-l1-candidate.md.
- Primitive UCX_Hull and the runtime PhysicsRoot still occupy the cockpit. Boarding, complete
  runtime assembly, the explicit L1 import contract and fresh Unreal MCP import/reload checks
  remain required. Do not import this candidate as an implicitly accepted gameplay replacement.
- Blender MCP was left on the clean saved candidate (45 objects, root scale 1). Preview-only
  metre scaling is confined to separate saved review scenes; the source hashes are unchanged.
- Follow-up source audit is committed at `4776eb5`: G/docs/audits/2026-09-05-boarding-runtime-gap.md.
  It maps the aircraft-owned tracked rig, solid cockpit root box, seven-action input route and
  missing shore/seat/exit ownership to the P1.I implementation and test sequence. No runtime
  changes or headset tests were made; branch HEAD is now 4776eb5, aircraft step remains 29dc60f.

## Verified runtime handoff — 2026-09-05 09:58 +10:00

`wait_threads` returned prior thread 01a06b8d idle and its turn interrupted/completed;
the last tool marker was completed. CIM found no UnrealEditor, game, UnrealBuildTool or
AutomationTool process. Session 01a06e5e therefore claims the existing checkout under §1;
no user approval remains necessary merely because the old ACTIVE timestamp was recent.

Preserved inherited work: scripts/game README, run_flight_test, run_gates, required_tests,
run_editor_tests, run_test_coverage, test_coverage and its selftest, test_evidence_common,
test_input_snapshot_selftest, plus BuildScripts/BuildEditor.ps1. The prior task's latest
19/19 Python controls and PowerShell mutation control passed, but its clean real editor/client
evidence run had not executed and build provenance was still missing. Review and continue
that run before claiming P1.A1 coverage completion. The run subsequently completed at 10:10;
see the runtime update above. Documentation and unrelated dirty art
files remain preserved. Isolated aircraft/importer work stays separate until its ordered step.

## Historical Pass 0 track table

The current Pass 1 queue below supersedes these historical measurements.

| track | level | best-known-good | notes |
|---|---|---|---|
| A Harness | **L0 done** | A3 manifest PASS; three 1920×1080 captures; A2 exact 5400-frame stereo denominator reproduced | A1 one-command report and A3 honest captures are done. A2 has two D3D11/SM5 4000×2040 sequence runs with 5,100 post-warm-up samples each, 340.015 m motion, background GPU 0%, and critical frame/GPU/render/RHI statistics agreeing within 0.54% |
| B World | **L0 PARKED** | bundle `island-6a94452fb58f8072` valid; preflight green; A3 map restored SHA `4BFB4BE…D9` | three importer cycles exhausted before actor assembly: persisted collision-profile override, Python `async_` wrapper mismatch, then strict rejection of 49 ambiguous prefixed/unprefixed prop assets; next B pass must select only the current Interchange import result and delete/relocate stale generated assets in a separate proved transaction |
| C Light | **L0 done** | one Stationary sun at bearing 92° / elevation 62°; cove side-flip consequence PASS | one Sky, one manual EV100 13.5 PPV, one captured-scene sky, no fills or rock emissive parameter; final honest captures 34/21 with unchanged thresholds |
| D Surfaces | **L0 done** | full-editor D3D11/SM5 surface section 7/7 PASS; 33 render / 35 used interfaces | all render materials resolved, non-default and statistically measurable; role table below; no content package changed |
| E Water | **L0 done** | flat provider test green; current-map `MPC_Water` neutral binding 10/10 PASS | active sea parent reads the five required collection parameters through one owned WPO branch; post-boundary APPLY and fresh reload were both no-ops, amplitude 0 gives exactly 0 cm displacement, and map/MPC/material/MI hashes stayed stable |
| F Vegetation | **L0 done** | 49 HISM components / 8,086 instances / 27 meshes; serialized ISM usage 49/49; collision disabled 49/49 | exact-map repair changed only the forbidden HISM collision fields, preserved all instances and render state, and passed fresh-process semantic verification; a new full-renderer audit closes every F1 check. One LOD, unlimited 0/0 culls and 4 shadow casters are measured P1 defects, not L0 targets |
| G Aircraft | **L0 PARKED** | exact 28 meshes + 4 materials import; five named convex owners; Wing 10.5 uu instead of 1050 uu | deterministic source/topology is sound, but UE Interchange imports render and collision geometry exactly 100× too small; Hull is also wood rather than red and the FBX emits 33 smoothing-group warnings; fix source/import contract together in P1.G |
| H Flight | **L0 PARKED** | cycle 2 water run: 20.96 m/s, 1.05 m altitude, 1.3° pitch, no NaN | simple model and four-probe hydro run; original G-FLIGHT-0 remains red after three cycles; P1.H starts with measured drag, stability and test-map defects |
| I VR player | **L0 done** | seated aircraft hierarchy; strict seven-action contract/replay; current-map G-VR-0 24/24 PASS | the post-boundary stereo refresh shows a recognizable cove, water, legacy aircraft and blockout cockpit in two lit, different eyes. It remains proxy art and emulated stereo rather than live-headset proof; packaged start and the hardware checklist remain cross-gated |
| J Loop | **L0 PARKED** | fresh 1.33 GB archive; scoped packaged loop 51/51 PASS; flat/default boots 22.90/22.61 s; its 50 source dependencies are now tracked by `5c88744` | default-VR attempt and explicit flat launcher both boot the cove/cockpit and exit cleanly; four staged smoke tests pass. The retained archive predates final map `ec36c09b…` and the repository boundary, so it is stale rather than upgraded to G-BUILD. A fresh package still has to prove current source/artifact bindings, the global eight-test contract and HMD path; physical pier alignment remains cross-blocked by parked B2 |
| K Performance | **L0 PARKED** | A2 fixed-camera stereo denominator accepted; no accepted packaged-flight denominator yet | two reproducible 5,400-frame A2 runs establish the untuned renderer baseline (run-2 GPU median 20.907 ms, render median 19.536 ms, frame p99 22.595 ms). The scripted aircraft still strikes the intended `COLV_IslandMass` safety proxy 4.777 s into the bounded route and cannot fly the required 60 s circuit, so K1 has no valid packaged-flight trace or named offender yet |

## Queue — Pass 0 (work top to bottom; ≤ 3 cycles each; park with a reason)

| id | item | status | result / reason |
|---|---|---|---|
| P0.A1 | `scripts/game/run_gates.ps1` — one command, whole list, report file | **done** 2026-09-04 | `run_gates.ps1` prints the whole gate list and writes `gates/latest.json`. `shot_stats.py --gates-json` added; `env_check.ps1` fixed for PS 5.1 `.Count` on null; named JSON artifacts report their own PASS/FAIL instead of mere presence. Pass-exit preflight also found that a refused `perf_probe.ps1` used `exit 3`, which could terminate the parent runner while its invocation was labelled PASS unconditionally. The runner now launches that probe in a child shell and requires child exit 0 plus a freshly written PASS summary. A focused missing-actor test completes all 89 rows and records `PERF.run FAIL exit 3` with the exact refusal, proving fail-closed continuation. |
| P0.A2 | `perf_probe.ps1` — `-emulatestereo` at 4000×2040, scripted path, CSV → `perf/latest.json`; record the denominator | **done** 2026-09-05 | Two consecutive exact UE 5.8.2 D3D11/SM5 editor sequence captures passed every harness check with background GPU 0%, distinct nonces, identical map/sequence/spec hashes, exact 5,400 raw / 5,100 post-warm-up samples, and 340.015 m verified camera span. Run 1/run 2: frame median 20.914/20.925 ms, p95 22.278/22.273, p99 22.575/22.595; GPU median 20.892/20.907, p95 22.215/22.206, p99 22.359/22.364; render median 19.541/19.536; RHI median 18.332/18.354; game median 0.892/0.865. Critical frame/GPU/render/RHI median/p95/p99 values reproduce within 0.54% and GPU medians within 0.07%. GameThread p95 alone differs 13.38% (1.347/1.188 ms) at a sub-1.4 ms tail; recorded, not hidden. This establishes the fixed-camera stereo denominator, not a K1 flight result, and is far above the proxy budget. Evidence: `perf/summary-20260905-062520760.json` (`aa08761b…8711c4`) and `perf/summary-20260905-062757193.json` / `perf/latest.json` (`40cb2f7c…10a91`). The transient actor was then removed exactly once; `perf_actor_removed.json` proves 162 actors and actor-free map `ec36c09b…`. A read-only post-save role audit reproduces inventory `219933f4…`, 109/44/3 roles, zero violations and zero unclassified colliders. |
| P0.A3 | `capture_shots.ps1` — `-game` captures at REF_A/C/E poses → `renders/game/`; `shot_stats.py` on them; DECISIONS baseline entry | **done** 2026-09-04 | Transactional D3D11/SM5 game capture: three fresh 1920×1080 PNGs, exact 15-frame holds, clean logs, MSAA4/manual exposure, fixed map hash and PASS manifest. Cycle 2's prescribed pre-reframe 88°/68°/39° baseline scored 35/20; the single bracket restored committed matched REF_C/A positions and LS_Compare's 84° framing, winning visually and scoring **38 PASS / 17 FAIL** (ue01 12/8, ue02 9/5, ue03 17/4). All 55 unchanged-threshold rows, provenance, hashes, visual caveats and the provisional retained REF_E pose are in `DECISIONS.md`. Game harness commit `54cf690`. |
| P0.B1 | Blender pipeline runs on this host; bundle with build ID | **done (partial)** 2026-09-04 | `40_runtime_export.sh` ran under Git Bash with `SEAPLANE_BLENDER_BIN` = Blender 5.2: build ID `island-6a94452fb58f8072` computed from current sources, artifact present and validated (`RUNTIME_EXPORT_ALREADY_VALID`, 2 s). The Blender stages did not execute because the bundle was already valid — a full regeneration on Windows is unproven; Pass 1 B item |
| P0.B2 | `rebuild_world.ps1` — idempotent `L_Island` from the bundle; collision from the same geometry; sea to horizon; boot map loads it | **PARKED after 3 cycles** 2026-09-04 | Preflight is green: pinned bundle hashes, FBX Interchange feature flag, all 20 pipeline properties, `AssetImportTask.async_` blocking contract, 162-actor inventory and 153 narrow legacy-retirement candidates. Cycle 1 hid those candidates but reopen proved old sector collision persisted; cycle 2 added the `NoCollision` profile and cleanup passed, then rejected the nonexistent Python property `async`; required API null test proved the wrapper name is `async_`. Cycle 3 imported 46 sector assets plus new unprefixed prop/foliage assets, then the strict resolver refused **49 ambiguous props** rather than guess between historical `Lagoon_Props_*` and new exact names. No generated actors were assembled; the dirty A3 map was restored byte-identically from `backups/2026-09-04-b2-prebuild/L_Island.umap` (SHA-256 `4BFB4BE73492436FBCA84FF43DEE2FA33AC41708FE987620F710A4F5372C5DD9`). Diagnostic imported UAssets remain untracked and unreferenced; generated content is not committed before a pass boundary. Harness/config files are retained; `GameDefaultMap` now names `L_Island` and the two D-011 collision profiles/channels are defined. |
| P0.C1 | one sun + skylight + manual exposure in `game_tunables.json`; delete per-shot suns / fills / emissive bounce; DECISIONS entry | **done** 2026-09-04 | `game_tunables.json` freezes bearing 92° / elevation 62°, 10 lux / 5800 K, one captured-scene Sky, manual physical EV100 13.5, neutral PPV and fog. Reopened inventory: one Sun, one Sky, one PPV, one fog, five `gen:light`, no fills or `gen:perf`; rock parent exposes no emissive/bounce/fill parameter. Deliberate 272°→92° bearing-only flip reverses cove broad ROIs from 92.2/161.7 to 162.7/95.3 left/right; ideal is 127.6/63.9. Final fresh game captures are 34 PASS / 21 FAIL on all 55 unchanged gates; aerial/key-light regressions and full list are recorded in DECISIONS, not tuned away. Harness commit `74bf456`; the pre-existing dirty map binary remains intentionally outside the exact-path item commit and is evidence-bound by SHA-256. |
| P0.E1 | `IWaterSurfaceProvider` flat + unit test; sea plane bound to it | **done** 2026-09-04 | C++ flat provider/subsystem is compiled and `SeaplaneVR.Water.FlatProvider` is **Success**. The owned 18-node WPO graph has exact bindings `wave_amplitude→WaveAmplitude=0`, `wave_length→WaveLength=1000`, `wave_speed→WaveSpeed=0`, `wave_dir→WaveDir=(1,0,0,0)`, and `time→Time=0`; compile errors and visible displacement are zero. Post-boundary refresh on map `ec36c09b…` passes all 10 composite checks: APPLY `noop`, fresh reload `noop`, five bindings reachable, topology exact, map stable. MPC/material/MI hashes remain `85fca25b…` / `f02da046…` / `486e5a8d…`; composite `eca15d83…0bc245`. `A_Island_Ocean` uses `MI_Water_Island`, is now explicitly NoCollision, and the deep plane is excluded. Harness/content commits `14917de`, `5c88744`. |
| P0.G1 | `scripts/aircraft/build_s21.py` boxy S.21, named nodes + sockets, import + assert | **PARKED after 3 cycles** 2026-09-04 | A clean UE 5.8 Interchange import repeatedly produced the exact 28 render meshes, four material assets, no helper assets, one convex on each of Hull/Wing/FloatL/FloatR/Nacelle and none elsewhere. Cycle 1 exposed the absent commandlet subsystem; cycle 2 exposed non-reflected `KConvexElem` fields; the required null test proved `export_text()` and all aggregate arrays. Cycle 3 then measured the real blocker: Hull local X is −4.1…4.1 uu versus required −410…410, and Wing span is 10.5 uu versus 1050. The FBX also assigns wood to Hull and emits 33 unique smoothing-group warnings. Strict schema-2 evidence remains FAIL; no reload/no-op proof was accepted. Generated S21 UAssets remain untracked. The retained harness audits exact inventory, pivots/handedness, bounds, all collision representations and convex transforms/vertices, materials/source paths, and requires per-mesh package replacement before stamping provenance. Independent review cleared the parked harness; game commit `d26e43c`. P1.G must correct the unit contract, red Hull and smoothing export as separately measured changes before re-running the two-process proof. |
| P0.H1 | `ASeaplaneAircraft` simple force model + 4-point buoyancy; gamepad flies; reset | **PARKED after 3 cycles** 2026-09-04 | Cycle 1: full thrust stalled at **7.5 m/s**, max altitude 1.1 m, max pitch 1.3° because 400 N·s/m per-probe water drag consumed ~7 kN. Cycle 2 changed that one constant 400 → 40 and reached **20.96 m/s**, max altitude **1.05 m**, max pitch **1.3°**, no NaN. Measured plateau: 7,068 N thrust versus ~1,886 N linear water drag + ~4,941 N quadratic water drag + ~171 N aero drag; four probes stay wet and pitch stays −1.12°. Cycle 3 was the required null test: airborne at 45 m/s, the force path reaches 53.7 m/s and 308 m but is unstable (pitch −90…90°, final altitude −10.2 m); the float case stops on level collision at 1.05 m with zero wet probes, so it does not test the provider. The invalid replacement tests were removed, the original `G-FLIGHT-0` source restored, and the editor target compiles. PARK reason: Pass-0 hydro needs a takeoff transition and the pitch stability/sign path needs repair; neither can be honestly fixed by one remaining scalar. P1.H begins with `WaterQuadDragCdA`/wetted-area, `L_FlightTest` collision-vs-provider, pilot/test timebase, and POD physics-bridge work. | `Flight/SeaplaneAircraft` (pawn on a physics box sized from the data asset, visual parts attached at `origins_m` pivots when imported, seat camera `bLockToHmd`), `SeaplaneFlightModelComponent` (one force + one torque per substep), `SeaplaneHydrodynamicsComponent` (four probes), `SeaplaneScriptedPilot`, `FlightInputRouterComponent`, `SeaplaneAircraftDataAsset`. Original `G-FLIGHT-0` remains: 40 m/s + 100 m by 60 s, back on the water, never below −3 m, no NaN, nose-up input raises the nose. Gamepad input needs `make_input.py` (editor) |
| P0.I1 | seated VR pawn at seat socket; `IMC_Gamepad`; stereo pair; `bStartInVR` packaged | **done** 2026-09-05 | The D-G10 aircraft pawn has one seat-relative XR basis, HMD-locked camera, distinct Grip controllers and visible non-colliding 3 cm-radius sphere hands. The strict seven-action/20-mapping input contract survives APPLY → fresh no-op APPLY → read-only AUDIT with all eight package hashes stable; the compiled structural test and a live client replay pass through real Enhanced Input, including one-second reset and exactly-once recenter. The post-boundary D3D11/SM5 G-VR-0 refresh is 24/24 PASS on exact 2000×1020, final map `ec36c09b…` unchanged: left/right luma 127.501/138.897, mean absolute difference 46.805, image `74e4a973…01e0da`, composite `0f467f6e…915fa2`. Visual inspection now shows the cove, water, legacy aircraft and seven-part cockpit proxy in both eyes; this closes the prior black/clipped composition caveat but remains emulated stereo/blockout art, not live-headset proof. Packaged startup remains cross-gated at P0.J1. Game commits `bd09664`, `5c88744`. |
| P0.J1 | `launch.ps1`; package; boot moored in the cove | **PARKED after 3 cycles** 2026-09-05 | Scoped packaged loop PASS: package mechanics 20/20, dependency traversal 8/8 and runtime composite 51/51; both public launcher modes boot a visible cove/cockpit in <23 s and exit cleanly, and four exact staged smoke tests pass. At the cap, full G-BUILD was red because all 50 cooked `L_Island` dependencies were untracked, only four of the global gate's eight smoke tests were exercised, no live HMD was available, and pier alignment was cross-blocked by B2. Boundary commit `5c88744` now tracks those exact 50 dependencies, but the retained archive predates final map `ec36c09b…`; it must be freshly packaged and re-proved before the provenance red can clear. Game commits `33236a0`, `1822771`, `898ec50`, `5c88744`. |
| P0.K1 | perf on the packaged build with the box-plane loop; name the top offender | **PARKED after 2 cycles; 0/2 accepted runs** | The launch/profiler harness is hardened and quiet-GPU preflight is 0%, but no truthful packaged-flight denominator exists. Cycle 1 fixed native exit capture, UE's packaged CSV shutdown workaround, editor GameMode selection, and the visual ocean's forbidden collision. Cycle 2 used bounded hit evidence to repair all 49 foliage HISM and then the exact 109 visual / 44 `COLQ` / 3 `COLV` static-mesh role partition; fresh-process verification and a separate audit are green on map `9145e199…`. The final 600-frame editor consequence exits 0 and moves continuously, but after warm-up spans only 902.082 cm on its largest axis (1,032.703 cm maximum 3D separation) and therefore fails the unchanged ≥1,000 cm gate. At 4.777 s the first of 20 bounded contacts is with the now-correct `IslandAircraftSafety` `COLV_IslandMass`; by 8.000 s the route remains in repeated island-mass contact. PARK reason: the crude flight model/scripted path cannot fly the required 60 s takeoff–circuit–approach without hitting safety geometry, consistent with parked H1; recooking or accepting 19.020 ms frame / 19.024 ms GPU diagnostic medians would manufacture a denominator. No Insights offender is named until a valid flight exists. Evidence: `perf/summary-20260905-061357275.json`, matching stdout log, `gates/collision_role_repair.json`, and `gates/collision_roles_post_repair.json`. Temporary C++ hit instrumentation was removed and `SeaplaneVREditor Win64 Development` rebuilt successfully. |
| P0.D1 | surfaces survived the rebuild; material instruction/sampler table recorded | **done** 2026-09-05 | Fresh UE 5.8.2 D3D11/SM5 full-editor audit: surface section 7/7 PASS over 33 render / 35 used interfaces; all resolved, non-default, positive pixel instruction counts and clean packages. Role stats: bark 1235/5, leaves 1324/6 and 1233/6, rock 1300/9, sand 1284/7, water 1063/8 (pixel instructions/samplers). `WorldGridMaterial` has 47 non-render-eligible consumers and zero render consumers. All three retained captures still pass the no-broken-material pixel gate. Composite LEVEL remains red only because loading the unused legacy `Generated/UnityIsland/Materials/M_Island_Water` logs its pre-existing SM5 sampler-type compiler failure; it is not a render-eligible `L_Island` surface. Evidence nonce `d72403ac-7981-4ac9-8414-2a0106427256`, raw SHA-256 `91E754F1…698C`, engine log `7B4C3A56…DBD5`; 820 project content files unchanged. |
| P0.F1 | foliage survived the rebuild; `bUsedWithInstancedStaticMeshes` verified; instance count recorded | **done** 2026-09-05 | The original single audit measured 49 HISM components, 8,086 instances, 27 unique meshes and serialized ISM usage 49/49, but parked on forbidden collision. K1's independently justified collision repair later changed only profile/enabled on those exact 49 components and preserved every transform/custom-data hash, mesh, material, count, cull, tag and render/shadow field. Fresh UE 5.8.2 D3D11/SM5 closure audit now reports FOLIAGE PASS on all 11 checks: collision disabled 49/49, every component render-eligible/nonempty, every mesh/material resolved, usage serialized, packages clean, LOD present and cull values valid. The full composite remains red only at the already-recorded unused legacy `M_Island_Water` compiler warning; all 820 content files were unchanged. One LOD, unlimited 0/0 culls and 4/49 shadow casters remain honest P1 measurements, not F-L0 failures. Evidence nonce `20aace1f-68b6-4dfd-9771-a8464193671f`, raw SHA-256 `05AC9A17…AA37`, engine log `04E70976…DE35`. |

**Pass 0 exit deliverables:** three captures in `renders/game/`, the diagnostic packaged build path,
`perf/latest.json`, the full gate report and the headset checklist below. The boundary is ready for
the `pass-0` tag in both repos; the tag is an honest walking-skeleton snapshot, not a green-suite claim.

Latest no-skip exit report: `../seaplane-vr-game/gates/latest.json`, SHA-256
`434bf6351b950582a698e20bb7ffe7f72344c796519ac9c4b83eeb104698c7cf`, 2026-09-05
07:05:43 +10:00, **94 rows = 60 PASS / 32 FAIL / 1 SKIP / 1 INFO**. The editor target rebuilt,
all six discovered automation tests passed, and current G-VR-0 and water-MPC composites passed.
The 32 reds comprise 21 unchanged-threshold look rows; the fail-closed stale transient-perf run and
three deliberately untuned budget rows; stale package/provenance; parked world and aircraft builds;
and the level composite plus its propagated surface/foliage rows. `WORLD.collision` is the one skip;
`FLIGHT.smoke` is informational because its automation gate owns acceptance. This is a truth snapshot.

Repository boundary after that snapshot: game commit `5c8874411b6914386a7a49ecdd98e4073f88dd92`
contains exactly 68 reviewed paths: 12 harness/collision scripts and 56 Unreal Git LFS objects
(86,733,963 bytes). A fresh Asset Registry traversal against actor-free map `ec36c09b…` passes
8/8 and still finds the same 50 reachable package dependencies, all through `L_Island`, with zero
unmatched; evidence SHA-256 `2b446859…02cf189`. Those 50 sources are now tracked, but the retained
package and the 94-row report predate this final map/repository state. This removes the missing-source
cause prospectively; it does not make the old package current or turn the red suite green. The 363
diagnostic/off-plan Unreal assets outside the allowlist remain untracked by
design, including the parked B2 sector/prop/foliage imports and underscaled G1 S.21 import.

Current user-independent evidence refresh: G-VR-0 is 24/24 PASS (`0f467f6e…915fa2`) and
water-MPC is 10/10 PASS with APPLY/reload both no-op (`eca15d83…0bc245`). P1.A1 recovery commit
`2acfb6c` makes the refreshed full-renderer level audit composite PASS 19/19 (`8602ef65…54415`,
nonce `57a2f7d6-58ce-46a5-bc8d-2ef87dca79ef`) on unchanged map `ec36c09b…` and all 820 unchanged
package files. It preloads only the 48 level-reachable project materials, obtains complete primitive
materials through a tested native `GetUsedMaterials` bridge, and applies positive BasePass pixel
statistics only to surface domains. SURFACES remains 7/7 PASS over 35 interfaces and FOLIAGE 11/11
PASS over 49 HISM / 8,086 instances. The focused native automation test passes and independent
re-review returned GO. Game commit `059d7ff` plus docs commit `c92e37d` add strict schema-2 capture
publication and validation: 868 bound inputs (836 Content files, six Config files and the three
canonical shots), exact output identities/hashes, fingerprint `7e95f789…de9ce`, manifest
`634e7450…fe722`, and 13/13 stale/foreign/substitution negative controls. The refreshed capture
retains all 55 look rows at 34 PASS / 21 FAIL. A focused 90-row aggregate consumes LOOK.manifest,
LEVEL.audit, SURFACE.audit and FOLIAGE.audit as PASS (57 PASS / 28 FAIL / 4 SKIP / 1 INFO,
`53808465…70b`); because build/capture/perf were skipped it is not the no-skip suite. P1.A1 now
proceeds to named client-flight coverage, then null modes and diff/timing closure; existing product
reds stay queued and were not reclassified.

## Queue — Pass 3 (current work pass; inherited gaps first)

No L3 or release acceptance is implied. Work in track order, at most three cycles
per independent step. Prior campaign failures remain immutable evidence.

| Track | Next action / required consequence |
|---|---|
| A | Current dock build proofca45f7e1/focus3 actual geometry54exits plus refusal controls PASS; post-save27editor identities PASS with one unrelated HTTP connectivity warning. Coverage FAIL/productUNVERIFIED because3legacy clients are stale;7rendered selections UNVERIFIED. Prior full audit45PASS/15FAIL/71SKIP is historical. Retain evidence/caps; rebind integration/package checks when inputs are final. |
| B | Saved dock-frame approach/exits in production/gangway/recovery maps; fresh MCP verifies all three, other1078 Content unchanged. Current1081-package baseline is2026-09-07-dock-route. Compound DataAsset1eb67978/mesh4216b5fe unchanged. Historical four900m runway sweeps and berth turns retained; depth survey PARKED3/3 with30/111 unresolved rays beyond20m. Full populated route/rebuild/depth acceptance remains open. |
| C | Resolve bake readiness after material/foliage/assembly state is known.34 unbuilt objects is the last observed startup count, not a new count from static views. Current light/exposure/device acceptance stays open. |
| D | Wood assets/13 render assignments saved and fresh verified; native preflight2/import2/asset audit1, scene preflight2/apply1/audit1 PASS. All32 base fields and16 override flags guarded; failures retained. Fresh views improve grain/seams but pale repetition/solid deck geometry remain; moving UV/stereo/VR cost open. Bare sand and repetitive rock remain visual FAIL. Archive2026-09-06-dock-wood; advance E. |
| E | PARKED3/3. Control1 pins2.4km seabed contribution. Control2 material match fails visually; control3 grid reduces exterior wash but aerial square persists/inverts. Both scene assignments restored, all1055 original Content unchanged; one unused grid package adds1056th. Native opaque fog=1; sparse backing interpolation contributes but is not the whole residual seam. Preserve per-pixel surface fog/shared water contract and thresholds. No fourth tuning control; later pass needs seabed/backing continuity plus separate shallow/wave work. Archive2026-09-06-water-backing. |
| F | Distance/palette/normals saved and fresh verified:21 groups/18,367 poses,0/220000cm,28 olive/deep role slots and84 LODs, checkpoint mapff410933. Detail authoring pilot PARKED3/3 at RGB round-trip failure; no accepted detail tree. Preserve source/provenance and corrected normals. Coarse silhouette, moving/stereo/cost and AAA acceptance remain open; no fourth detail attempt. |
| G | Six solved-data instruments, shaft RPM/startup/coast and trim/throttle acquisition are implemented. Current static Game View remains visually unfinished; DATA INOP is expected without solved runtime data. Moving rendered/stereo legibility, tracked grips and hero aircraft/cockpit finish remain open. |
| H | D-G5 pinned assessment complete; fallback not integrated. Official DLL builds/stages, fixed-step public force API fixture PASS without a second pose. Stock wrapper PARKED3/3 at UHT; third failure is our malformed category patch, corrected candidate unbuilt. Native diagnostic confirms cached FCS dt mismatch with variable executive dt. Need resident air provider, actual Chaos/lifetime/allocation/axes tests and authored S.21 calibration at a later explicit integration boundary; no further custom-air tuning. Historical legacy Flight.Smoke fails11.8m/s/1m; receipt now stale. Production v5 takeoff/circuit and failed stable landing stay historical; p3-mass-flight PARKED3/3. All taxi/depth caps unchanged. |
| I | Dock-relative marker defect corrected: actual deck floors120cm/standing centres210cm;54native queries across27aircraft poses and4complete-world supplied-head queries PASS. Named support/sole/head/water/fade rechecks implemented. No actual player/Sense transition acceptance; LIVE player Suspended. Next actual berth zone/motion requirements, followed by player/fade/mooring/recovery integration at a later explicit boundary. Fixed berth remains active; component candidate/new-convex derivation PARKED3/3. Dynamic bob,100semantic pairs/lifecycle and complete route remain open. |
| J | Current manual recovery uses actual compound-body berth queries; dock access is saved/fresh verified. Automatic hazards/deep-water/crash/out-of-bounds and safe-air recovery remain independent open work. Retained p3-berth-checkpoint-1 archive51files/1,647,743,140bytes is stale against current native/Python/three maps. Historical packagedFlight FAIL; InputReplay/Lifetime PASS with warnings. No new package or parked startup/client campaign retry. Complete current package/full journey, compliant recovery, AAA and clean-clone delivery remain open. |
| K | Remains prerequisite-gated: valid populated flight workload and current native route denominator, then named costs,90Hz/headroom/soak on the actual device. Static review images cannot provide performance acceptance. |


## Queue — Pass 2 (closed work snapshot; target gates remain incomplete)

| Track | Current action / status |
|---|---|
| A | Final aggregate47 PASS/13 FAIL/69 SKIP. Corrected source-list omission;23 host controls and exact30/30 native suite PASS. Required inventory27 editor/common+3 legacy clients+5 separate campaigns=35; five-campaign adapter remains UNVERIFIED. Full report and two-cycle raw archive retained. |
| B | Lane-centre native recapture has no fragments; earlier x86.65m camera was outside the measured x0 +/-15m lane. No mesh repair from that image. Current runtime route remains unverified. |
| C | PARKED assembly prerequisite: bake after final foliage/dock assembly;34 unbuilt-lighting objects remain open. No bake/performance acceptance. |
| D | PARKED3/3: preflight1 rejected false native scalar setter return (installed C++ always returns false);2/3 reject base-property struct equality. Even a same-parent transient comparison fails; inspect actual struct fields/Python comparison semantics next pass. No persistent assets or scene assignment.143 source/25 registration controls PASS. Rock/dock appearance stays open. |
| E | Fog sub-item PASS: per-pixel fog on the sparse20km plane, native compile/save and fresh PID10484 verification; map/graph/parameters/neutral MPC unchanged. Aerial lagoon luma116.5->61.4, three fresh Game Views inspected. Specular0 and hidden-surface controls restored. Comparison cap3/3 reached; remaining shallow-water colour/ocean boundary/waves/parity/VR cost carry forward. |
| F | Saved placement PASS:21 groups/18,367 instances; APPLY31024 and freshAUDIT32808 verify exact poses/native bounds/materials. Current map466e7f6d. First immediate-bounds failure fixed by public SetBoundsScale(1); first fresh check corrected only inert editor-sprite aliases.30+25+5 host controls PASS. Canopy visible but sparse/uniform; visual/device L1 acceptance open. |
| G | PARTIAL: five live instruments and local culling fix PASS; larger lettering saved/reload/package PASS (map494413d3). Moving readings, real RPM, cockpit/exterior finish and stereo acceptance remain open. |
| H | Flight.Smoke cycle2 PASS with corrected collider-free fixture and completed physics clock; max86.3m/s/454.5m. Large pitch/descent remains outside controlled-landing acceptance. Full populated route/envelope still required. |
| I | Mapped boarding/trim PASS; teleport scoped PASS3/3 and manual recovery scoped PASS2/3 (client2 zero warnings, same rig, shore/berth obstruction checks, three returns, neutral generations, held Reset and real focus hold). Gangway underside derivative remains saved; STOW precision fault PARKED3/3 and its normalization repair belongs to the next work pass. Actual full shore route, cruise trim, focus restoration and physical PSVR2 remain open. |
| J | Manual shore/berth recovery PASS2/3 with fixed berth fixture; automatic hazards/safe-air/compliant mooring/full loop open. Current p2-recovery-1 build/cook/archive PASS418.40s,51files/1,607,929,485bytes. Last all19 startup PASS stays p2-trim-1 shore2. Current startup campaign PARKED3/3; no fourth attempt. |
| K | PARKED prerequisite: valid current flight workload then measured route/device budget. |

## Queue — Pass 1 (work top to bottom; ≤ 3 cycles per item/sub-item; park with numbers)

| id | item | status | starting evidence / required consequence |
|---|---|---|---|
| P1.A1 | Harness to L1: config-driven diagnostics, source-bound capture manifest, named client-flight coverage, diffable report, and ≤30 min full-suite timing | **full suite executed; product FAIL, scoped startup PASS** | G50ac58f/ba2bb82/f0bcdd5 select Journey launch/cook while preserving neutral diagnostic fallback. Root110 host controls PASS. Required inventory is24 editor/common +3 legacy client +3 separate current client campaigns; the latter remain UNVERIFIED. Legacy capture/perf do not satisfy Journey. Earlier13-test/106-row/466s suite is historical. Full6 September suite:42 PASS/15 FAIL/67 SKIP in376s,24 editor+2 legacy tests pass and Flight.Smoke fails. Current separate package/shore proof passes; legacy aggregate bindings remain red. |
| P1.B1 | World to L1: deterministic rebuild, LOD0–3, ≥6 m channel, connected shore/boarding route and measured departure corridor, one island generation | **107 native assets and saved production composition verified; runtime route open** | G3da4c93 retains107 mesh native/fresh evidence. Full266+7/107 scene and five cockpit replacements persisted; native surface overlays were verified later. Water control rollback G63821fc restores full world semantics with current saved map5a73; renew fresh scene hash evidence before placement. Source900x30m lane/min7.23118m depth/43.683m shore route remains measured. Production PIE observed one possessed explorer/one aircraft; actual full route remains unverified. Canonical L_Island preserved. |
| P1.C1 | Light to L1: scripted bake preparation, headless Medium bake, reference-paired cove measurements, 2/3/4-cascade cost bracket | **photographic sky retained; bake/cascade acceptance unverified** | Kloppenheim05 sky at brightness1.55 is saved/fresh verified; three inspected captures remove the earlier oversized procedural cloud pattern. Map7ad26db2 remains unchanged. Final sun/horizon/stereo, indirect bake and cascade cost remain open; no L1 lighting acceptance. |
| P1.D1 | Surfaces to L1: one capped triplanar limestone material, wet/dry sand and seabed, real jetty/tent materials | **rock tuning and dock preflights capped; remaining surface quality open** | Three rock cycles retained, no fourth this pass. Dock material used3 native preflights without creating assets; UV correction is source-only and dock remains placeholder. Aircraft explicit paint/glass improved separately. Sand/seabed response is still pale in actual dock imagery; surface costs and reference-level quality remain unaccepted. |
| P1.E1 | Water to L1: seeded four-wave provider and identical generated material sum, analytic normals/velocity, subdivided sea, parity gate | **flat runtime retained; grazing look control rejected/rolled back** | Native water probe1 observes current surface graph/neutral MPC/FlatWaterProvider0. Single OpacityEdge.94→.60 AUTHOR/APPLY1 passed, but matched images expose brighter beige shallows without useful teal/depth gain; root+independent review reject. Native ROLLBACK1 restores original slot/full world, G63821fc archive28 payloads. Generated waves remain disabled; Gerstner/GPU parity, wake, water look and VR costs open. |
| P1.F1 | Vegetation to L1: pine proportions, three LODs + billboard, measured culls/shadow distance, ≥10 m rim ramp, zero floaters | **all21 native/fresh mesh proofs PASS; placement PARKED3/3** | G9fd082e retains all21 LOD0–3 derivatives and601 native/source payloads. Source18367 trees/21HISM groups unplaced: cycle1 editor Billboard classification, cycle2 reconstructed component losing instances, cycle3 Python BlueprintSetter method unavailable. All three candidates failed before save and were discarded. G445bb90 retains final failure. Next-pass G4510386 capability check/overlap editor-write correction has29 host controls PASS, no fourth run; fresh scene proof must bind map5a73. No canopy, cull/shadow/frame or zero-floater acceptance. |
| P1.G1 | Aircraft to L1: correctly scaled scripted S.21 with lofted hull/aerofoil wing/details/cockpit, ≤4 materials and ≤6 draw calls | **detailed cockpit, red paint and clearer glass saved; AAA/control/performance open** | Five cockpit replacements and all28 native part/physics/anchor contracts preserved. Gc0de319 records fresh10 material overrides/2 owned materials; stronger red/clearer glass observed. Correct registered MSAA selection G4131063/G4752f59 improves gauge text in matched views. Current water rollback preserves full aircraft semantics. Exterior remains coarse; full63501 triangles/17 sections/eight cockpit materials need measured budget work. Gauges/switches are decorative; stereo, live controls and quality unaccepted. |
| P1.H1 | Flight to L1: per-surface aero, prop model, planing hydro, spec §9.4 POD bridge and synchronous max-1/180-s substeps (record actual deltas), stable full envelope and circuit | **physics integration and isolated native flight pass; world/envelope acceptance open** | G runtime uses the POD bridge/Chaos adapter with measured force callbacks, recreation and completed-body pose. Focused3 exact12 component identities pass. Isolated ChaosJourney reached40m/s+100m at36.789s,360degree circuit111.828s, engine-off wet landing161.022s without clamps. Actual populated island collision/departure/return, full envelope and headset proof are still missing. |
| P1.I1 | VR player to L1: persistent explorer; shore locomotion, boarding/calibration, the 20 canonical actions, physical controls, exit/recovery | **initial movement correction compiled; ClientBoarding PARKED3/3** | Client3 verifies initial released/stable F and reaches Approaching; composite context/ground/held-key assertion fails before boarding. Build14 includes the initial default-movement correction and separate predicate diagnostics; six focused Journey editor tests PASS. No fourth client run this pass. Current20 actions/6 contexts/57 mappings exist, while teleport/trim/reset branches remain unimplemented. OpenXR1.0 fallback succeeds before instance path conformance failure; actual PSVR2 system/session/Sense proof pending. |
| P1.J1 | Loop to L1: beach-to-cockpit-to-flight/return/exit G-JOURNEY, spec mooring, recoveries, G-LOOP and current package | **current package and19 native shore checks PASS; complete journey open** | Gb9efa92 refreshed Development package/source/cook PASS. Native boot3 PID5928 observes all19 predicates plus completed1280x720 capture in3.14s. Readable startup prompt;34 unbuilt-lighting objects visible. Boot1 movement/foreground and boot2 foreground failures retained; G29e631d restart correction observed. No F/resume/boarding/flight/return/exit/PSVR2 acceptance is inferred. |
| P1.K1 | Performance to L1: identify the top three costs with Insights evidence on a valid packaged AutoFly loop, measure one change at a time, reach 85% proxy budget | **PARKED: current route/performance preflight refused** | Fixed-camera baseline is GPU 20.907 ms / render 19.536 ms / frame p99 22.595 ms; it is not a flight trace. Do not claim costs until P1.H/J supply the 60 s route; then try world LODs, foliage, water and shadows while enforcing rock ≤150/5, water ≤200/4 and foliage ≤80/2 instructions/samplers. |

## P0.D1 / P0.F1 full-renderer audit tables

Canonical evidence: `../seaplane-vr-game/gates/level_audit.json`, schema 2, nonce
`57a2f7d6-58ce-46a5-bc8d-2ef87dca79ef`. UE 5.8.2 ran the exact project under D3D11/SM5,
loaded exact `/Game/SeaplaneVR/Maps/L_Island`, exited 0, and left all 820 project content files
byte-identical. `render/total` below counts render-eligible consumers versus all recorded consumers;
`P/V` is pixel/vertex texture samples. The JSON retains the full object paths, consumer list,
parents, pre/post usage state, hashes and timestamps.

| used material interface | role | render/total | pixel instr. | vertex instr. | samplers | P/V samples | serialized ISM usage | dirty after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `WorldGridMaterial.WorldGridMaterial` | — | 0/47 | 1282 | 358 | 8 | 4/3 | no | false |
| `MAT_Seaplane_part_0.MAT_Seaplane_part_0` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_1.MAT_Seaplane_part_1` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_10.MAT_Seaplane_part_10` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_11.MAT_Seaplane_part_11` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_12.MAT_Seaplane_part_12` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_13.MAT_Seaplane_part_13` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_14.MAT_Seaplane_part_14` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_15.MAT_Seaplane_part_15` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_16.MAT_Seaplane_part_16` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_17.MAT_Seaplane_part_17` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_18.MAT_Seaplane_part_18` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_19.MAT_Seaplane_part_19` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_2.MAT_Seaplane_part_2` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_20.MAT_Seaplane_part_20` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_21.MAT_Seaplane_part_21` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_3.MAT_Seaplane_part_3` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_4.MAT_Seaplane_part_4` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_5.MAT_Seaplane_part_5` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_6.MAT_Seaplane_part_6` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_7.MAT_Seaplane_part_7` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_8.MAT_Seaplane_part_8` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `MAT_Seaplane_part_9.MAT_Seaplane_part_9` | — | 1/1 | 1242 | 358 | 6 | 1/3 | no | false |
| `M_Island_Canvas.M_Island_Canvas` | — | 2/3 | 1238 | 354 | 5 | 3/0 | no | false |
| `M_Island_Sky.M_Island_Sky` | — | 0/1 | 331 | 354 | 2 | 3/0 | no | false |
| `M_Island_Timber.M_Island_Timber` | — | 2/25 | 1234 | 354 | 5 | 3/0 | no | false |
| `MI_Bark_Island.MI_Bark_Island` | bark | 8/8 | 1235 | 354 | 5 | 3/0 | yes | false |
| `MI_DeepOcean.MI_DeepOcean` | — | 1/1 | 1284 | 357 | 7 | 5/0 | yes | false |
| `MI_Foam_Island.MI_Foam_Island` | — | 1/1 | 131 | 358 | 2 | 1/3 | yes | false |
| `MI_Leaves_Mid.MI_Leaves_Mid` | leaves | 41/41 | 1324 | 354 | 6 | 4/0 | yes | false |
| `MI_Needle_Card.MI_Needle_Card` | leaves | 8/8 | 1233 | 358 | 6 | 1/3 | yes | false |
| `MI_Rock_Island.MI_Rock_Island` | rock | 16/34 | 1300 | 357 | 9 | 7/0 | yes | false |
| `MI_Sand_Island.MI_Sand_Island` | sand | 2/8 | 1284 | 357 | 7 | 5/0 | yes | false |
| `MI_Sky_Island.MI_Sky_Island` | — | 1/1 | 334 | 358 | 2 | 1/3 | yes | false |
| `MI_Water_Island.MI_Water_Island` | water | 1/1 | 1063 | 400 | 8 | 3/3 | yes | false |

Every HISM row below is render-eligible and has resolved mesh/materials, serialized instanced-static-
mesh usage, a clean package and at least one instance. Cull values are centimetres; `0/0` is valid
unlimited draw distance. Collision is now disabled on all 49 components. One LOD, unlimited culls
and four shadow casters are measured inputs for P1.F, not L0 failures.

| HISM actor | mesh | instances | cull start/end | LODs | collision | shadow | materials |
|---|---|---:|---:|---:|---:|---:|---|
| `VegHISM_beach_Foliage_Sources_ShoreRock_00` | `Foliage_Sources_SM_ShoreRock_00` | 32 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_beach_Foliage_Sources_ShoreRock_01` | `Foliage_Sources_SM_ShoreRock_01` | 21 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_beach_Foliage_Sources_ShoreRock_02` | `Foliage_Sources_SM_ShoreRock_02` | 27 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_beach_Foliage_Sources_ShoreRock_03` | `Foliage_Sources_SM_ShoreRock_03` | 25 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_beach_Foliage_Sources_ShoreRock_04` | `Foliage_Sources_SM_ShoreRock_04` | 28 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_canopy_Pine_A` | `SM_Pine_A` | 404 | 0/0 | 1 | None | on | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopy_Pine_B` | `SM_Pine_B` | 354 | 0/0 | 1 | None | on | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopy_Pine_C` | `SM_Pine_C` | 346 | 0/0 | 1 | None | on | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopy_Pine_D` | `SM_Pine_D` | 349 | 0/0 | 1 | None | on | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopyrim_Pine_A` | `SM_Pine_A` | 259 | 0/0 | 1 | None | off | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopyrim_Pine_B` | `SM_Pine_B` | 271 | 0/0 | 1 | None | off | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopyrim_Pine_C` | `SM_Pine_C` | 257 | 0/0 | 1 | None | off | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_canopyrim_Pine_D` | `SM_Pine_D` | 274 | 0/0 | 1 | None | off | `MI_Bark_Island`, `MI_Needle_Card` |
| `VegHISM_cliff_fern_00` | `Foliage_Sources_SM_Veg_fern_00` | 57 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_fern_01` | `Foliage_Sources_SM_Veg_fern_01` | 57 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_moss_00` | `Foliage_Sources_SM_Veg_moss_00` | 59 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_shrub_00` | `Foliage_Sources_SM_Veg_shrub_00` | 38 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_shrub_01` | `Foliage_Sources_SM_Veg_shrub_01` | 40 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_shrub_02` | `Foliage_Sources_SM_Veg_shrub_02` | 43 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_vine_00` | `Foliage_Sources_SM_Veg_vine_00` | 37 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_cliff_vine_01` | `Foliage_Sources_SM_Veg_vine_01` | 54 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_broadleaf_rim_00` | `Foliage_Sources_SM_Veg_broadleaf_rim_00` | 93 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_fern_02` | `Foliage_Sources_SM_Veg_fern_02` | 99 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_shrub_00` | `Foliage_Sources_SM_Veg_shrub_00` | 75 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_shrub_01` | `Foliage_Sources_SM_Veg_shrub_01` | 66 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_shrub_02` | `Foliage_Sources_SM_Veg_shrub_02` | 109 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_small_tree_00` | `Foliage_Sources_SM_Veg_small_tree_00` | 98 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_small_tree_01` | `Foliage_Sources_SM_Veg_small_tree_01` | 105 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_ledge_small_tree_02` | `Foliage_Sources_SM_Veg_small_tree_02` | 88 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_seabed_Foliage_Sources_ShoreRock_00` | `Foliage_Sources_SM_ShoreRock_00` | 47 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_seabed_Foliage_Sources_ShoreRock_01` | `Foliage_Sources_SM_ShoreRock_01` | 61 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_seabed_Foliage_Sources_ShoreRock_02` | `Foliage_Sources_SM_ShoreRock_02` | 47 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_seabed_Foliage_Sources_ShoreRock_03` | `Foliage_Sources_SM_ShoreRock_03` | 45 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_seabed_Foliage_Sources_ShoreRock_04` | `Foliage_Sources_SM_ShoreRock_04` | 54 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_shore_driftwood_00` | `Foliage_Sources_SM_Veg_driftwood_00` | 9 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_shore_driftwood_01` | `Foliage_Sources_SM_Veg_driftwood_01` | 11 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_shore_Foliage_Sources_ShoreRock_00` | `Foliage_Sources_SM_ShoreRock_00` | 11 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_shore_Foliage_Sources_ShoreRock_01` | `Foliage_Sources_SM_ShoreRock_01` | 9 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_shore_Foliage_Sources_ShoreRock_02` | `Foliage_Sources_SM_ShoreRock_02` | 15 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_shore_Foliage_Sources_ShoreRock_03` | `Foliage_Sources_SM_ShoreRock_03` | 10 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_shore_Foliage_Sources_ShoreRock_04` | `Foliage_Sources_SM_ShoreRock_04` | 10 | 0/0 | 1 | None | off | `MI_Rock_Island` |
| `VegHISM_under_fern_00` | `Foliage_Sources_SM_Veg_fern_00` | 496 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_fern_01` | `Foliage_Sources_SM_Veg_fern_01` | 525 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_fern_02` | `Foliage_Sources_SM_Veg_fern_02` | 510 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_groundcover_00` | `Foliage_Sources_SM_Veg_groundcover_00` | 506 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_groundcover_01` | `Foliage_Sources_SM_Veg_groundcover_01` | 494 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_moss_00` | `Foliage_Sources_SM_Veg_moss_00` | 512 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_moss_01` | `Foliage_Sources_SM_Veg_moss_01` | 480 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |
| `VegHISM_under_shrub_02` | `Foliage_Sources_SM_Veg_shrub_02` | 469 | 0/0 | 1 | None | off | `MI_Leaves_Mid` |

## Look backlog (inherited from `breadth-first-state.md`; feeds tracks C/D/E/F from Pass 1)

Parked items carried over with their reasons — none is worked in Pass 0:
cove clip 0.5% ("NOT the foam's brightness"); rule 5 / blue pool ("same water is green from above,
blue from the side" — next probe: rung alphas to base colour in both framings, now on game captures);
cove banding 0.34 @ 57.7 px; aerial rule 9 6.70/6.90; ue03 texture family (7.06/9.23, 6.17/8.68,
4.84/10.81); ue03 banding 0.58; near-overhead water speckle; jetty unreadable at range;
`T_Sand_Grain_D` sampled by no material; ledge foliage "stickers"; F6 bed-lip relief inert until
export. All of these will be re-measured on honest one-sun captures before any is worked.

## BLOCKED — user input and historical decisions (agent keeps working independently)

| id | decision | agent's recommendation | user answer |
|---|---|---|---|
| U-9 | Environment GPU handoff, 2026-09-09 | Continue CPU source work; resume Unreal/Blender only after the controls task's explicit test-finished handoff | **Resolved 2026-09-09 10:07 Sydney: explicit controls handoff after normal renderer/bootstrap exit under renewed user authorisation.** |
| U-1 | D-G2 — world source = Blender bundle, Unity generator retired from world duty | accept (reasons in GAME-PLAN §2) | **accepted 2026-09-04** |
| U-2 | D-G6 — aircraft built by our own Blender script; Tripo model reference-only | accept | **accepted 2026-09-04** |
| U-3 | Engine ownership | One root owns G and serial Unreal calls; parallel isolated source work is allowed | **resolved for current execution: root engine owner, A/B/R isolated worktrees** |
| U-8 | Actual PSVR2 test | Connect headset and both Sense controllers for later current-package journey | **Pending async question since14:47; controller-name detection alone is not headset proof** |
| U-7 | Engine scope and authoring | Unreal only; Blender for assets through Blender MCP and Unreal MCP | **resolved by user 2026-09-05: playable Unreal only; Blender optional for assets; no Unity runtime** |
| U-4 | NVIDIA driver update past 560.94 (for DX12 / GPU Lightmass; runtime stays D3D11) | when convenient | |
| U-5 | D-G10 — aircraft-owned Pass 0 scaffold; mandatory persistent explorer/boarding in P1.I | implement user's required shore-to-flight journey | **2026-09-04 scaffold acceptance retained; optional-boarding scope superseded by user 2026-09-05** |
| U-6 | Historical overlapping L_Island grading owner | Preserve single live engine ownership | **Resolved by verified handoff; current UnrealPID32920 belongs to root, no overlapping grading process** |

**Answered 2026-09-04:** the user chose **option A** in the stills queue's BLOCKED entry —
adopt this plan. The stills queue is retired as a work order; its items are the look backlog above.

## Headset checklist — Pass 0 (agent fills the build path and steps; user answers)

This is the retained **diagnostic Pass 0 snapshot**, not a source-matched acceptance build. It
predates final map `ec36c09b…` and game boundary commit `5c88744`; P1.J1 will replace it. The
current machine also has NVIDIA 560.94, so update the driver before treating timing or DX12/GPU
Lightmass behaviour as representative.

- Build: `C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\LocalBuilds\Win64-Development`
- VR launch: `& C:\Users\User\Desktop\seaplane-vr-game\scripts\game\launch.ps1`
- Flat diagnostic: `& C:\Users\User\Desktop\seaplane-vr-game\scripts\game\launch.ps1 -Flat`
- Launcher dry-run proof: VR `-log`; flat `-log -nohmd`.
- Launcher SHA-256: `9ecd55604c0d379e61239db6051008d9f34785add912b5def0ccdc89c3e213cd`;
  inner renderer SHA-256: `bda518fd2e2bdd2d503e95ff695a86731e0af0c5ec6e66decce435b64d47ed58`.

| # | exact headset check from GAME-PLAN §9 | agent caveat | user yes/no + evidence |
|---|---|---|---|
| 1 | Adapter on DisplayPort 1.4 + USB; PlayStation VR2 App sees the headset; SteamVR shows 90 Hz, manual 100% resolution, motion smoothing off. | | |
| 2 | Launch `launch.ps1`. Does the world appear in stereo, at a believable scale (the wall reads ~100 m, the jetty planks ~1 m)? | | |
| 3 | Sitting in the cockpit: is the seat height right; can you see the panel and the nose? | | |
| 4 | Fly a circuit. Any nausea, judder, or exposure pumping? Does the plane feel like a heavy 1920s flying boat (slow to roll, needs rudder, floats before it flies)? | H1 is parked, so record the first point that prevents completion. | |
| 5 | Land. Did it bounce, sink, or stick? | H1 is parked, so this may not yet be completable. | |
| 6 | `stat unit` on the monitor mirror: is the GPU number under 9.5 ms in the cove looking at the wall with the plane in view? | This build and driver are diagnostic; record the number so the agent can compute the emulation ratio. | |

## Log

- 2026-09-04 — plan written after five audits (`docs/goals/audits/`). Pass 0 queue initialised.
  Facts that shaped it: three world pipelines, 53 lines of gameplay C++, no stereo timing ever,
  fourteen look-dev shortcuts a game cannot use, seaplane asset is a Tripo generation.
- 2026-09-04 — user chose option A (adopt the plan). `GAME-RUNBOOK.md` written: every Pass 0
  and Pass 1 item as concrete steps with files, commands, code shapes, verify, cap, fallback;
  Pass 2–3 as recipes. Next action for the first agent: §1 bootstrap, then P0.A1.
- 2026-09-04 11:29 — session c6e08e33 claimed ACTIVE for the measurement items. P0.A1 done and
  verified (23 gates, whole list). P0.A2/A3 authored; their first runs deferred: an `UnrealEditor-Cmd`
  running `tools/unreal_art/grade.py` appeared mid-session (PIDs 1596, 28260) — another agent is
  re-grading `L_Island` live, so no perf or capture baseline is taken until the tree is quiet (U-6).
  P0.B1 ran: `40_runtime_export.sh` works under Git Bash on this host and validates the existing
  bundle; regeneration stages not exercised. Next open item when the tree is free: `make_perf_actor.py`
  → `perf_probe.ps1` (A2), then `capture_shots.ps1 -BuildSequences` (A3), then P0.B2.
- 2026-09-04 11:45–12:05 — editor-free items taken while the other agent holds the tree: P0.E1
  done (test green); P0.G1 Blender half done (deterministic FBX, 44 parts); P0.H1 authored and
  compiled (aircraft pawn, substep flight model, 4-probe hydro, scripted pilot, flight game mode,
  smoke test). Windows when no `UnrealEditor*` is alive do occur (the water test ran in one);
  `run_flight_test.ps1` refuses otherwise. Still needing the editor: A2, A3, B2, C1, the S.21
  import (G1), `make_input.py`, `make_water_mpc.py`, I1, J1, K1, D1/F1.
- 2026-09-04 18:43 — Codex resumed after the previous ACTIVE claim aged past seven hours. No
  `UnrealEditor*` or flight-test process remained; the newest prior write was 16:48. Preserved
  all dirty files. Reconciled cycle 2 from `gates/flight_smoke.csv` (20.96 m/s, 1.05 m, 1.3°,
  no NaN). The subsequent cycle-3 source edit failed compilation and tried to replace the
  required water-takeoff smoke gate with easier float/air cases. That gate change is rejected:
  the air case may remain only as the two-theory null test; original G-FLIGHT-0 remains the
  acceptance. Recorded the user's acceptance of U-1, U-2 and U-5 and resolved U-6 for this run.
- 2026-09-04 19:12 — P0.A2 preflight repaired before measurement. The original 14.8 s
  flythrough teleported about 290 m on every repeat and the probe watched the wrong UE CSV
  directory, accepted partial output, and omitted runbook provenance. The route is now a closed
  60 s sequence and the actor reopens at 3,600 frames / 60 fps with autoplay and infinite loop;
  the evidence parser's completed-capture negative control behaved correctly. No timing cycle was
  consumed: the launch guard refused a contaminated run while the user-owned SteamVR/PSVR2 stack
  held 69–71% GPU utilisation. A2 remains first runnable measurement when the GPU is quiet; work
  continues on editor-capture/world items that do not use performance numbers.
- 2026-09-04 18:49 — P0.H1 PARKED at its three-cycle cap. The cycle-3 null tests compiled and
  ran through the real custom-physics path. The airborne case reached 53.7 m/s / 308 m but
  tumbled through ±90° and ended below the water; the float case was supported by test-map
  collision at z=1.05 m with zero wet probes. Restored the unchanged original G-FLIGHT-0 and
  rebuilt `SeaplaneVREditor` successfully. Cycle 2's force balance independently proves the
  20.96 m/s cap: ~4.94 kN quadratic + 1.89 kN linear water drag against 7.07 kN thrust. No gate
  was weakened. P1.H inherits the measured takeoff-transition, stability, timebase, collision
  and physics-thread/POD bridge defects.
- 2026-09-04 19:55 — P0.A3 done. Removed only the temporary `gen:perf` actor and verified the
  reopened 162-actor level before capture. Cycle 1 rejected Toolsets Python errors without
  promoting partial output. Cycle 2 captured the runbook's starting cameras at 88°/68°/39°
  (35/20). History then proved REF_A/C were stale flythrough waypoints: commits `6beddcc` and
  `3710770` had hand-reframed them after the runbook was written. Cycle 3 used those committed
  positions plus LS_Compare's measured 84° framing; all three compositions won on inspection,
  mean paired distribution similarity rose 37.2%→42.8%, and unchanged gates improved to 38/17.
  The accepted transaction has exact 15-frame holds, clean logs, 1920×1080 decode, MSAA4,
  manual exposure, fixed map hash and manifest SHA-256 `0524D3AB8DD5…31571`. `DECISIONS.md`
  records all 55 rows and provenance. Harness commit: `54cf690`. No threshold was changed.
- 2026-09-04 20:32 — P0.B2 PARKED at the three-cycle importer cap. A read-only commandlet
  preflight verified the frozen bundle, the FBX Interchange feature flag, all 20 required
  pipeline properties and a narrow 153-of-162 legacy retirement inventory (the nine preserved
  actors are the existing light/sky/fog/PPV/player start and hero plane). Cycle 1 reopened the
  cleanup and caught old collision re-enabling; cycle 2 persisted the `NoCollision` profile and
  passed cleanup, then exposed Python's reserved-word export (`bAsync` is `async_`, not `async`).
  The required no-import API check passed. Cycle 3 imported the 456 MB sector FBX and the two
  smaller FBXs, then deliberately stopped at 49 ambiguous prop assets: the target already held
  prefixed `Lagoon_Props_*` assets and Interchange added exact unprefixed names. The resolver did
  not guess, no `gen:*` actors were saved, and the map was restored to A3's exact `4BFB4BE…D9`
  backup. `build_island_level.py`, `rebuild_world.ps1`, `level_diff.py`, L_Island boot config and
  the named COLQ/COLV profiles are the retained partial result. Next B cycle, in a later pass,
  should resolve only `AssetImportTask.get_objects()`/`imported_object_paths` (or transact stale
  asset relocation first), then exercise the already-written run-twice semantic diff.
- 2026-09-04 21:13 — P0.C1 done in two measured cycles. Cycle 1 replaced the cinematic rig
  while retaining the accepted map's measured bearing 272° / elevation 62°; reopened evidence
  passed and the three game captures scored 37/18. Cycle 2 changed only bearing to 92°, the
  deliberate 180° flip. The cove's broad left/right ROI changed 92.2/161.7 → 162.7/95.3 while
  ideal-02 measures 127.6/63.9, so both visible consequence and reconstructed-bearing checks
  pass. Final map SHA is `23F3E069…3E93F7`; manifest is PASS; all 55 unchanged look gates are
  recorded at 34/21. The final level has exactly one Stationary Sun, one Stationary captured
  Sky with real-time capture off, one fresh manual EV100 13.5 `PPV_Game`, one fog, the working
  sky sphere and no named fills. `MI_Rock_Island`'s inherited parameter names contain no
  emissive/bounce/fill term. Visual inspection confirms the directional fix and also exposes
  pale water, bright foliage and flat aerial contrast; those remain later-track work, not
  threshold edits or reasons to restore per-shot cheats. Harness commit `74bf456`; the map
  binary remains dirty because it already contained user/A2/A3 work and generated Unreal
  content is not swept into an item commit before the pass boundary.
- 2026-09-04 21:38–22:01 — P0.E1 done and evidence-closed at its two-cycle cap. Cycle 1 created
  `MPC_Water` and the owned neutral WPO branch successfully, but the commandlet correctly exited
  red because probing the not-yet-created MPC through `load_asset` logged an Error. The single
  cycle-2 functional change used `does_asset_exist` before load. Independent review then hardened
  proof only: exact 18-node class/property/ordered-edge topology, explicit graph-role-to-MPC-name
  assertions, and a fail-closed schema-2 composite that rehashes the current scripts, both fresh
  child reports and all assets. A controlled proof restored original material SHA `e8efa19b…`,
  removed the MPC, then current script SHA `5173a89c…` produced `created_binding`; a second fresh
  D3D11/SM5 commandlet produced `noop`. MPC/material SHA `85fca25b…` / `f02da046…` stayed stable;
  MI `486e5a8d…` and map `23f3e069…` stayed byte-identical; five exact bindings, zero compile
  errors and 0 cm Pass-0 displacement passed; all four current logs have zero red signatures.
  `SeaplaneVR.Water.FlatProvider` remains green; focused `run_gates` reports `WATER.mpc` PASS while
  existing 21 look failures and parked B2 remain honestly red. Independent re-review cleared the
  commit. Recovery snapshot: `backups/2026-09-04-e1-prebinding/`; harness commit `14917de`.
  Generated UAssets wait for the Pass 0 LFS boundary.
- 2026-09-04 22:03 — P0.G1 cycle 1 intended single change: replace the legacy `FbxImportUI`
  aircraft importer with an explicit UE 5.8 Interchange pipeline that keeps meshes separate,
  preserves object pivots (`bake_meshes=false`), imports named UCX collision, records source and
  pipeline provenance, and fails closed on exact names, axes, dimensions, pivots and collision.
  Do not delete or commit generated content; prove a fresh import, then a second-process no-op.
- 2026-09-04 22:16 — P0.G1 cycle 1 imported exactly 28 named meshes plus four materials from a
  clean destination, then failed closed: `StaticMeshEditorSubsystem` is `None` in the Python
  commandlet, so the initial collision audit could not run. No second-process proof was accepted.
- 2026-09-04 22:20 — P0.G1 cycle 2 changed only collision inspection to read `BodySetup.AggGeom`
  directly. The commandlet exposed the convex array but rejected reflected access to
  `KConvexElem.elem_box`; the audit again failed closed before any PASS evidence was written.
- 2026-09-04 22:41 — required two-theory null test completed read-only. In a fresh commandlet,
  the subsystem is `None`, the deprecated collision API returns −1, `convex_elems` has the exact
  expected ownership counts, and `KConvexElem.export_text()` exposes the authoritative valid
  `ElemBox`. The same probe found every imported local bound and UCX bound is exactly **100× too
  small in Unreal units** (Wing 10.5 uu, Hull 8.2 uu), and Hull alone uses the wood material;
  import logs also contain 33 missing-smoothing-group warnings. Probe log SHA-256 is
  `4E263961…F40D0F`.
- 2026-09-04 22:44 — P0.G1 cycle 3 intended single change: replace the rejected reflected
  `elem_box` access with the null-tested, read-only serialized `ElemBox` parse. Keep source,
  material and Interchange scale unchanged so the strict gate measures and records the next
  real blocker without conflating fixes.
- 2026-09-04 22:44–23:01 — P0.G1 PARKED at its three-cycle cap. Cycle 3's current-at-the-time
  importer SHA `536671…5817A` parsed all five convex boxes successfully, then failed on the first
  dimensional consequence: Hull X min **−4.1 uu**, required **−410 uu**. Composite evidence is
  FAIL (`69DFF89D…D309`); apply evidence is FAIL (`28656542…E68BE`); the 302,720-byte commandlet
  log is `7BF8304F…85A87`. There was no accepted reload pass. Read-only post-cap proof hardened the
  retained gate without changing the aircraft: 28 meshes, five convexes, every other Chaos
  aggregate array zero, finite ordered boxes matching their vertices, identity element transforms
  (log `9FEB9DBD…B39E`); synthetic tests reject stale package self-stamping and cover every
  `LogInterchange*` error/warning category. Final harness hashes are importer
  `DC3084E8…D60B4` and wrapper `11A19658…C6DB6`; independent review returned COMMIT; exact-path
  game commit `d26e43c`. Next queue item: P0.I1.
- 2026-09-04 23:06 — P0.I1 cycle 1 intended single change: complete the accepted D-G10
  aircraft-pawn's Pass-0 tracked component hierarchy (left/right Grip motion controllers with
  3 cm non-colliding sphere hands), then compile. Preserve and adopt the pre-existing uncommitted
  63-line I1 scaffold in `SeaplaneAircraft`, `SeaplaneFlightGameMode` and `SeaplaneVR.Build.cs`
  (seated Local origin/recenter plus delayed stereo-shot command), and preserve the two untracked
  `vr_pair_check` scripts; do not create input assets or launch a render in this cycle.
- 2026-09-04 23:19 — P0.I1 cycle 1 result: **PASS**. Added the single seat-relative
  `SeatTrackingOrigin`; its zero-offset `VRCamera` has `bLockToHmd=true` and
  `bUsePawnControlRotation=false`; LeftGrip/RightGrip controllers share that basis and each owns a
  visible non-colliding stock-sphere mesh scaled to an exact 3 cm radius. Adopted the existing
  guarded Local-origin/recenter and delayed-shot scaffold. Corrected the UE 5.8 constructor-helper
  include and declared the directly used XRBase plugin, eliminating the UBT dependency warning.
  The accelerated compiler wedged after its first expected include failure, so the identical
  editor target was re-run locally with `-NoUBA`: **Succeeded**, 9/9 actions. Then the focused
  `SeaplaneVR` automation run passed all 5 tests (`RequiredMaps`, `ModuleLoad`,
  `RendererBaseline`, `XRPluginPolicy`, `FlatProvider`) with exit 0. No input assets were created
  and no render was launched.
- 2026-09-04 23:19 — P0.I1 cycle 2 intended single change: make the seven-action
  `IMC_Gamepad` contract real and independently auditable in UE 5.8. Replace deprecated direct
  `Mappings` assignment with `unmap_all()` / `map_key()`, add a fresh-process inventory/type/key
  audit and a focused normalized-input replay test reaching `UFlightInputRouterComponent`, run the
  generator twice to prove idempotence, then rebuild/test. Do not alter or run the stereo capture
  harness in this cycle.
- 2026-09-04 23:59 — P0.I1 cycle 2 result: **PASS**. UE 5.8.2 generated the exact seven
  `IA_*` actions plus `IMC_Gamepad` with 20 ordered mappings, the Reset action's exact one-second
  one-shot Hold trigger, no mapping triggers, exact negate modifiers and clear profile overrides.
  The strict three-process transaction was APPLY (`updated`) → fresh APPLY (`noop`, zero changed
  assets) → read-only AUDIT, with all eight package SHA-256 values stable; schema-2 composite
  `gates/input_contract.json` is PASS (`D9FA44FC…98642`). The compiled editor structural test is
  green. A ClientContext replay then injected real key events through `UEnhancedPlayerInput`,
  `IMC_Gamepad`, the aircraft bindings and `UFlightInputRouterComponent`: pitch/roll/yaw/throttle,
  engine toggle, Reset below/above its threshold and exactly-once Recenter all passed. The
  fail-closed runner now handles Unreal's `succeededWithWarnings` count correctly, waits for the
  real editor process, captures stdout/stderr separately and writes `gates/flight_test.json`;
  final replay evidence is PASS with process exit 0, one exact Success, one expected default-data
  warning and zero test errors. Its OpenXR loader stderr line is non-fatal—the runtime subsequently
  initialised and the editor exited normally; the required packaged no-HMD failure path remains
  P0.J1's cross-gate rather than being claimed here.
- 2026-09-04 23:59 — P0.I1 cycle 3 intended single change: make G-VR-0 fail closed on a fresh
  real D3D11/SM5 render at exact 2000×1020, exact 1000×1020 eye halves, both mean luma > 10 and
  mean absolute luma difference > 2. Capture process status, command line, current script/build
  hashes, image hash and strict log scan in schema-2 evidence, then teach `run_gates.ps1` to ingest
  that evidence and reject staleness. Do not package or claim the no-HMD fallback in this cycle.
- 2026-09-05 00:38 — P0.I1 cycle 3 result: **PASS, with a composition caveat carried to
  P0.J1**. Synthetic negative controls rejected an exact-size black pair, an exact-size duplicate
  lit pair and a differentiated wrong-size pair. The fresh launch-owned D3D11/SM5 image is exact
  2000×1020 with 1000×1020 halves; raw left/right mean luma is **52.489 / 112.821** and mean
  absolute luma difference is **62.342**. All 24 named composite checks are true: GUID ownership,
  exact command and dimensions, current nine-row provenance, current project module, 5.001 s
  monotonic wall settle, processed-screenshot callback, child-analysis/hash binding, unchanged
  `L_Island` (`23F3E069…E93F7`), exit 0 and zero unclassified red log signatures. The one stderr
  line is the exact known OpenXR 1.1 rejection, accepted only because the same launch log proves
  the 1.0 retry succeeded and SteamVR initialised. Canonical PNG SHA-256 is
  `989D76D8…F73149`. Visual inspection remains deliberately honest: both eye halves are mostly
  black with clipped sky/cloud discs and tiny white hand markers, so this passes the numeric
  G-VR-0 gate but does **not** yet prove a recognizable island, aircraft or cockpit view.
  P0.J1 must establish the moored cove spawn, packaged `bStartInVR` path and usable no-HMD camera,
  and must repair/verify that start composition rather than inheriting it silently. After the final
  C++ timing change, the compiled `SeaplaneVR.Input.Pass0Contract` test and a fresh live
  `SeaplaneVR.Input.Pass0Replay` both passed. Final `run_gates.ps1 -SkipBuild -SkipCapture
  -SkipPerf` reports `INPUT.contract`, `INPUT.replay` and `VR.pair` PASS while retaining the 23
  unrelated open/parked failures and six skips. Independent read-only review rehashed every bound
  artifact and found no close blocker. Exact-path game commit `bd09664`; next queue item P0.J1.
- 2026-09-05 00:38 — P0.J1 cycle 1 intended single change: establish deterministic boot/spawn
  semantics before packaging. Measure one cove mooring transform from the current `L_Island`, make
  normal game boot select `ASeaplaneFlightGameMode`, spawn/possess exactly one aircraft there with
  engine off and the camera at its seat, and make Reset restore that same engine-off mooring.
  Add explicit boot and no-HMD fallback log facts, then prove them in a real D3D11/SM5 `-game
  -nohmd` launch with a fresh screenshot that visibly contains cove/world and aircraft/cockpit
  structure. Do not create the public launcher or package in this cycle; if the parked 100× S.21
  asset defect prevents a recognizable view, record that measured blocker instead of treating the
  numeric I1 stereo image as visual evidence.
- 2026-09-05 01:22 — P0.J1 cycle 1 result: **unpackaged default-map boot PASS, with a scoped
  mooring caveat**. `LocalMapOptions` selects `ASeaplaneFlightGameMode` only on normal default-map
  boot; that mode creates and possesses exactly one gameplay aircraft pawn at the deterministic
  bundle-derived pose `(-686.619,-2056.375,-3.333) cm / yaw 117.242`, then Reset stops the pilot,
  zeros motion/input and returns engine-off to the same pose. The editor target builds and a fresh
  real client `SeaplaneVR.Input.Pass0Replay` passes the new engine-off Reset assertion. A normal
  no-explicit-map `UnrealEditor.exe -game -d3d11 -sm5 -nohmd` run selected `L_Island` plus the flight
  mode, reported one possessed gameplay pawn, engine off, seat camera, flat fallback with stereo
  false, processed its screenshot and exited 0. `boot_check.json` passes **36/36** source/config/
  log/pixel checks; the general Unreal scanner has zero high-confidence findings. Canonical log is
  `flat_boot_j1_c1_20260905c.log`, 239,488 bytes, SHA-256 `eb1061cad53f9ded559e54870f693da321eeff720469a621fb512f4abf008035`;
  the fresh 1280x720 PNG is 1,758,053 bytes, SHA-256 `d60fd6d10bdedde0b7aea8cfc4cd3d00a51577073bee94409702f98898639797`.
  Manual and independent review narrowly pass the image as unmistakable enclosing cove/water plus
  a crude seven-cube cockpit/coaming/windscreen blockout; it is not S.21 art evidence. Important
  scope boundary: the read-only scene audit proves `L_Island` loads at 100 uu/m with 162 actors and
  66 landmark records, but the current dirty/legacy map has no rebuilt generated pier. Therefore
  the pose is authoritative-source-derived but is **not** proof of physical alignment to the
  currently visible legacy pier; that remains cross-blocked by parked P0.B2. The map also retains a
  visible static `Hero_Seaplane`, so the count claim is gameplay-pawn-scoped. This is not packaged
  launch evidence. Independent review returned close under exactly those bounds. Exact-path game
  commit `33236a0`.
- 2026-09-05 01:22 — P0.J1 cycle 2 intended single change: make the source/config package contract
  deterministic, add `scripts/game/launch.ps1` as the public entry point (`-log` always, `-Flat`
  adds `-nohmd`), and produce a fresh Win64 Development archive. Correct the packaging settings'
  config ownership, keep `L_Island` and the development test maps explicit, and inspect cook/build
  logs rather than trusting UAT's exit code. Do not claim packaged boot or live mooring until cycle
  3 exercises the resulting executable.
- 2026-09-05 01:47 — P0.J1 cycle 2 result: **fresh Development archive mechanics PASS; wider
  G-BUILD provenance FAIL remains explicit**. Moved `UProjectPackagingSettings` to its correct
  `DefaultGame.ini` owner, retained `/Game/SeaplaneVR/Input`, and named exactly the eight required
  game/test maps. The new public `scripts/game/launch.ps1` supplies no map override: normal mode is
  `-log`, while explicit `-Flat` adds only `-nohmd`; both dry runs and the missing-build failure path
  behave as specified. `PackageWin64.ps1 -Configuration Development -SkipTests` completed in
  7m22s with all 19 compile actions successful, 914 cooked packages, 907 IoStore packages and
  `BUILD SUCCESSFUL` / UAT exit 0. The new canonical archive at
  `unreal/SeaplaneVR/LocalBuilds/Win64-Development` contains 51 files / 1,329,882,924 bytes. Its
  root/runtime executable SHA-256 values are `9ecd55604c0d379e61239db6051008d9f34785add912b5def0ccdc89c3e213cd`
  and `bda518fd2e2bdd2d503e95ff695a86731e0af0c5ec6e66decce435b64d47ed58`.
  `package_check.json` passes 17/17 mechanical checks, including exact map inventory and a bounded
  source/response/executable/container-to-log freshness window; the package log has zero
  high-confidence fatal/assert/build/cook findings. Canonical log is
  `package_j1_c2_20260905.log`, 108,638 bytes, SHA-256
  `1953c1b158f524ea516091970f5810089f11151d4fa45fb85df84e54945e5aab`. The previous archive was
  preserved recoverably as `Win64-Development-pre-P0J1`. The audit deliberately does not grant
  G-BUILD: its IoStore response binds 355 project packages to 305 tracked and **50 untracked**
  sources (45 `Generated/Island/Hero`, four `Generated/Island/Geometry`, one
  `SeaplaneVR/Water/MPC_Water.uasset`); packaged boot and VR have also not yet run. Independent
  read-only review found no cycle-2 source/config blocker and confirmed that aggregate consumers
  must parse the nested provenance failure. Exact-path game commit `1822771`.
- 2026-09-05 01:47 — P0.J1 cycle 3 intended single change: exercise only that freshness-bound
  archive. Run packaged smoke automation, the public launcher in its normal default-VR and explicit
  no-HMD flat paths, capture a recognizable flat boot with exact log/process evidence, and prove one
  deliberate launcher failure path. Audit which root maps depend on the 50 untracked cooked packages
  rather than inferring dependency from the all-cook manifest. At the three-cycle cap, mark J1 done
  only if its scoped loop gate is proved; otherwise PARK it with the measured packaged-runtime,
  B2/pier-alignment and G-BUILD provenance blockers, then immediately take P0.K1.
- 2026-09-05 02:24 — P0.J1 **PARKED at the three-cycle cap with the scoped packaged loop
  proved**. The fresh archive's hardened mechanical audit passes 20/20 over 406 current source
  inputs and nine response/manifest/executable/container outputs (`package_check.json`
  `F5F71806…22D1D`). `launch.ps1 -Flat` and its default mode both used the exact archive root exe,
  echoed argument lists matching Unreal's runtime command line, and ran from the exact nested
  packaged Base Directory with no map override. Flat boot took 22.90 s and explicitly used
  `-nohmd`; default boot took 22.61 s, initialised SteamVR OpenXR, found no viable HMD, and fell
  back safely. Both booted `L_Island` with one possessed gameplay pawn, engine off, seat camera,
  visible cove/water/foliage and the seven-part cockpit proxy, then exited cleanly. Their exact
  1280×720 PNG hashes are `128FFA24…18F8A4` and `BF14FFF9…A0330D`; this is not live-HMD proof.
  Gauntlet selected the staged build and passed the exact four available `SeaplaneVR.Smoke`
  tests 4/4; the GUID alias was removed and only the known synthetic engine error lines plus the
  parked S.21 missing-mesh warnings were classified (`package_smoke_j1_c3_20260905_final.log`
  `2BE6BA89…38669`). Fresh Asset Registry traversal passes 8/8 and proves all 50 distinct cooked
  untracked sources are reachable only through `L_Island`; five are direct hard references and
  every witness chain is hard (`map_dependency_audit.json` `6527A160…E8585`). The fail-closed
  composite binds 80 current artifacts, child-report chronology, launcher/runtime paths and
  arguments, screenshots, smoke chronology and zero runtime Error lines: 51/51 PASS,
  `package_runtime.json` `28D222A7…FD274`. Aggregate `LOOP.packaged` is PASS while
  `BUILD.provenance` is correctly FAIL. Full G-BUILD therefore remains red on those 50 untracked
  dependencies and its eight-test requirement; physical pier alignment is still blocked by B2.
  Independent adversarial review found the current factual evidence sound and its reported replay
  holes were closed. Exact-path game commit `898ec50`.
- 2026-09-05 02:24 — P0.K1 cycle 1 intended single change: invoke the existing packaged
  `perf_probe.ps1` against `LocalBuilds/Win64-Development` with the 60 s `-AutoFly` route and
  CPU/GPU/frame trace, preserving its background-GPU and freshness guards. Record medians/p95/p99
  and the largest measured GPU cost; do not tune it. A second run must reproduce within 10%.
- 2026-09-05 02:26 — P0.K1 launch guard **deferred the measurement without consuming a
  cycle**. A direct five-sample preflight read 12/12/11/11/11% GPU; the harness's independent
  five-sample median was 11%, above its fixed 10% contamination ceiling, so it exited before
  launching the package. No partial or busy-GPU CSV/trace was promoted. K1 remains the first job
  when the external GPU load is quiet; work continues immediately with P0.D1.
- 2026-09-05 02:26 — P0.D1 cycle 1/1 intended single change: add and run the runbook's
  full-renderer (not NullRHI) read-only `audit_level.py` on `L_Island`. Enumerate materials actually
  used by level geometry, record `MaterialEditingLibrary.get_statistics` instruction/sampler
  results plus exact map/material/script provenance in `gates/level_audit.json`, and make the
  aggregate consume it fail-closed. Do not change materials or scene content.
- 2026-09-05 03:48 — The first audit invocation was a **pre-audit harness failure, not a content
  cycle**. Windows PowerShell returned immediately after invoking the GUI-subsystem editor, so the
  wrapper's fail-closed job teardown killed the assigned editor before it could emit raw evidence.
  Nonce `7932d037-d678-4cdb-be68-9d8730171fa0` recorded no promoted result; the pre/post snapshot
  proved 820 assets with zero changed, missing or extra files and no UE child process survived.
  The one harness correction makes the already job-assigned helper use `Start-Process -Wait
  -NoNewWindow`; a safe payload test waited and propagated exit 23, and independent review returned
  GO. This did not consume D1/F1's one allowed read-only audit cycle.
- 2026-09-05 03:55 — P0.D1 **done** and P0.F1 **PARKED after their one allowed read-only cycle**.
  Fresh UE 5.8.2 D3D11/SM5 audit nonce `d72403ac-7981-4ac9-8414-2a0106427256` exited 0, loaded exact
  `L_Island`, and left all 820 Content assets byte-identical. SURFACE passed 7/7: 33 render-eligible
  / 35 used interfaces, required role counts rock/sand/water/bark/leaves = 1/1/1/1/2, all render
  materials resolved and non-default, all statistics available with positive pixel instructions,
  and all packages clean. FOLIAGE passed every non-collision check across 49 HISM components,
  8,086 instances and 27 meshes; 4 cast shadows, all culls are valid unlimited 0/0 and every mesh
  has one LOD, but all 49 components use `QueryAndPhysics`, so F1 parks on its explicit no-collision
  policy. The aggregate LEVEL row remains red only because unused, non-render-eligible legacy
  `Generated/UnityIsland/Materials/M_Island_Water` fails SM5 compilation: its seabed-height texture
  sample is Linear Grayscale instead of Linear Color. No art/content was edited.
  Exact-path game commit `4d6ff1f` contains only the audit wrapper, editor script, checker and
  aggregate-gate integration; the user-owned dirty `scripts/game/README.md` and all generated
  content remain outside it.
- 2026-09-05 03:55 — Current aggregate `run_gates.ps1 -SkipBuild -SkipCapture -SkipPerf` reports
  86 rows, 28 FAIL and 5 SKIP. The three retained captures still pass their no-broken-material
  checks; LEVEL/SURFACE aggregate rows remain fail-closed on the legacy shader log and FOLIAGE on
  HISM collision. This skipped run is **not** a Pass-0 exit run: no generated-content sweep or
  `pass-0` tag is claimed. P0.K1 resumes immediately at 0/2 accepted measurement cycles; after it
  resolves, P0.A2 still needs its separate two-run stereo denominator before Pass 0 can exit.
- 2026-09-05 04:05 — P0.K1's quiet retry began only after read-only GPU-engine counters identified
  the idle Epic Games Launcher at ~10% by itself; the launcher and its two EOS overlay helpers were
  closed, leaving the five-sample preflight at 0/0/0/0/0%. The package then rendered all 5,400
  frames at exact 4000×2040 emulated stereo in 123.170282 s, wrote a fresh 9,296,096-byte CSV with
  nonce `b3dc6437e1f84944943273d3d5a70465`, and logged `RequestExitWithStatus(0, 0)` plus a complete
  D3D11 shutdown. The wrapper nevertheless rejected it before summarisation because Windows
  PowerShell 5.1 left `Process.ExitCode` blank after only the timed `WaitForExit` overload. This is
  an unaccepted harness run, not measurement cycle 1. The sole harness correction adds the same
  parameterless stream-draining wait already proved in `capture_shots.ps1`, then snapshots an
  integer exit code and still rejects null/nonzero status. Retry run 1/2 next; no threshold,
  content, renderer, route or measurement setting changed.
- 2026-09-05 04:10 — The immediate retry happened to recover process exit 0 after the second wait
  and produced a diagnostic PASS summary (5,100 post-warmup samples; frame 19.701 ms median,
  GPU 19.695 ms median), but it exposed a more important contract hole: the recorded view moved
  only 0.682 cm, so the nominal AutoFly run was a static mooring view rather than the required
  box-plane loop. It is not accepted as K1 run 1. A focused Windows PowerShell 5.1 reproduction
  also proved the exit-code behaviour is intermittent and that touching `Process.Handle` while the
  child is live deterministically preserves the native status (synthetic exit 7 returned 7).
  K1 cycle 1's single harness change therefore acquires that handle immediately, retains the
  parameterless redirected-stream drain and null/nonzero rejection, and applies the existing
  ≥1,000 cm motion gate to both sequence and AutoFly modes. Re-run once to measure the actual
  packaged consequence; do not report the static diagnostic as the performance denominator.
- 2026-09-05 04:35 — The native-handle fix exposed a repeatable Unreal status, not a wrapper
  ambiguity: both the root bootstrap and the canonical 334,548,480-byte inner renderer return
  `777003` (`ECrashExitCodes::CrashReporterCrashed`) after a packaged D3D11 CSV capture, including
  a 600-frame run without `-ExitAfterCsvProfiling` closed through `WM_CLOSE`. The stdout trace
  reaches `LogExit: Exiting`, but no new WER event or crash directory is written. A 30 s D3D11
  render with no CSV exits 0, removing `-csvGpuStats` still returns 777003, and the null test with
  UE's official `-csvNoProcessingThread` switch writes the same finalized 600-frame CSV and exits
  0. The harness now pins `LocalBuilds/Win64-Development/SeaplaneVR/Binaries/Win64/SeaplaneVR.exe`,
  owns it through raw `ProcessStartInfo`, drains both redirected streams before reading the exact
  native status, and applies that packaged-only profiler workaround. This is still harness
  diagnosis, not K1 run 1; the motion contract remains unchanged and must pass next.
- 2026-09-05 05:10 — Current-map consequence diagnosis found two independent blockers before an
  expensive recook. Read-only Unreal MCP proved the active `A_Island_Ocean` component was
  `BlockAll/QueryAndPhysics`, so the aircraft physics box spawned intersecting the visual water
  and was depenetrated/pinned even though hydrodynamics must sample `IWaterSurfaceProvider`.
  `repair_water_collision.ps1` now performs an exact, idempotent two-process migration: it requires
  the one exact legacy actor/class/mesh, changes only profile/enabled to
  `NoCollision/NO_COLLISION`, explicitly saves only `L_Island`, preserves transform, tags,
  material and render flags, then verifies the serialized state from a fresh process without a
  save. Map SHA-256 changed `23f3e069…` → `1907204d…` once and remained stable; the original is
  preserved byte-identically under `gates/backups`. The existing water-MPC proof remains a
  read-only transaction and now gates this collision invariant; apply/reload were both no-ops and
  bound the new map hash. A first editor smoke then exposed a URL harness error: explicit
  `L_Island` bypassed `LocalMapOptions` and used inert `SeaplaneVRGameModeBase`, so AutoFly now
  appends `?game=/Script/SeaplaneVR.SeaplaneFlightGameMode` only in editor mode. With the correct
  GameMode, the next 600-frame run cleanly possessed the aircraft and loaded seven pilot keys,
  but stopped around `(-496,-2778,105)` cm after ~7.5 m; the 300 warm samples span only 0.276 cm.
  This is a second physical obstruction, not accepted K1 performance evidence. Inspect it before
  packaging.
- 2026-09-05 05:36 — A bounded `-AutoFly` rigid-body contact trace named that obstruction rather
  than inferring it from motion. At world time 0.119 s, before the first throttle key, the aircraft
  received an 18,062,048-unit upward impulse from visual actor `StaticMeshActor_2905`
  (`SM_Seabed_T3_Hi`, `BlockAll`) and then at least 19 huge impulses from
  `VegHISM_canopyrim_Pine_A` (`BP_VegHISM_C_3`, `BlockAllDynamic`). Those Pine-A hit locations are
  scattered around the whole island even though none of the actor's 259 authored instances is
  within 2 km of the mooring, proving erroneous compound HISM rigid-body participation rather
  than a nearby tree. This independently closes P0.F1's already-recorded 0/49 collision-disabled
  finding and GAME-PLAN L0's explicit “no collision on plants” contract. K1 cycle 1's next single
  change is therefore an exact-map, two-process migration of all 49 visual HISM components to
  `NoCollision`, preserving all meshes, 8,086 transforms, materials, counts, culls, LODs, tags and
  render/shadow flags. Re-run the same 600-frame smoke as the consequence; do not also change the
  named seabed actor unless the post-foliage trace proves it remains the next blocker.
- 2026-09-05 05:49 — That one foliage collision change is **serialized and independently
  reload-proven**. `repair_foliage_collision.ps1` requires the exact canonical 49-component /
  8,086-instance inventory (`39089f7f…`), hashes every local instance transform and inspectable
  custom-data array, snapshots meshes/materials/actor and component transforms/culls/LOD scale/
  random seed/tags/render and shadow flags, and changes only profile/enabled to
  `NoCollision/NO_COLLISION`. APPLY changed exactly 49 components and saved only `L_Island`;
  fresh VERIFY made no save, reproduced semantic digest `8b2b8702…`, and left map hash
  `8ed6362d…` stable. The input map `1907204d…` is byte-identically recoverable at
  `gates/backups/L_Island.before-foliage-collision-1907204da447967f.umap`. An initial preflight
  stopped before any mutation because the expected digest had been computed with an escaped
  PowerShell delimiter; both live map and backup still hashed `1907204d…`, then the canonical
  Python digest was corrected before the passing run. P0.F1 remains parked until its full-renderer
  audit is refreshed; first measure this change's K1 consequence with the same 600-frame smoke.
- 2026-09-05 05:54 — The foliage consequence is measured and **still rejected**, but it advanced
  the diagnosis. The 600-frame editor AutoFly run at current map `8ed6362d…` exits natively 0 and
  contains no HISM contact at all, proving the 49-component change took effect. Camera position
  after warm-up is pinned near `(-729,-1979,47)` cm with only 0.325 cm span, so its 19.256 ms
  frame / 19.265 ms GPU medians are diagnostic only and not accepted K1 results. At world time
  0.124 s, before pilot throttle, the bounded trace now names simultaneous `BlockAll` contacts
  from seven render/reference meshes: `SM_Seabed_T3_Hi`, `SM_Island_T3_Hi`, `SM_T3_SurfBand`,
  `SM_Island_T3_Reference_Nanite`, `SM_T3_PebbleBeach_Crescent`,
  `Island_Sectors_SM_Island_OuterShelf`, and `Island_Sectors_SM_Island_Beach`, plus a distant
  BasicShapes sphere. This is the same role-policy
  defect, not six unrelated physics theories: the engineering contract reserves physical world
  collision for hidden `COLV_*` aircraft-safety proxies, traversal queries for hidden `COLQ_*`,
  and requires visual render-sector components to be `NoCollision`. K1 cycle 2 must first bind an
  exact full static-mesh collision inventory to those documented roles, then make only that
  render-vs-proxy policy migration and measure one final 600-frame consequence before parking or
  accepting motion. Evidence: `perf/summary-20260905-055021949.json` and matching stdout log.
- 2026-09-05 06:13 — The exact role-policy migration is **serialized and independently green**.
  The immutable pre-repair audit bound all 156 static-mesh components and the exact 109 visual /
  44 traversal-query / 3 vehicle-safety partition. After creating a byte-identical `8ed6362d…`
  backup, APPLY changed exactly 106 components: 59 remaining visuals to
  `NoCollision/NO_COLLISION`, 44 actor-and-mesh-agreeing `COLQ_*` proxies to
  `IslandTraversalQuery/QUERY_ONLY`, and 3 actor-and-mesh-agreeing `COLV_*` proxies to
  `IslandAircraftSafety/QUERY_AND_PHYSICS`. It changed no HISM transforms/custom data, meshes,
  materials, actor/component transforms, visibility, culls, tags, mobility, shadow flags, or
  simulation state. A fresh commandlet VERIFY made no save, reproduced semantic digest
  `9c9c3dc9…`, and kept the output map byte-stable at `9145e199…`. The separate read-only
  post-repair audit then found 109/109 visual, 44/44 traversal, and 3/3 vehicle components on the
  expected profile/mode, all `WorldStatic`, with zero policy violations, zero unclassified
  colliders, and no map mutation. Evidence: `gates/collision_role_repair.json`,
  `gates/collision_roles_post_repair.json`; recovery:
  `gates/backups/L_Island.before-role-collision-8ed6362de46af497.umap`. This closes only the
  collision-field migration boundary; K1 still requires the final bounded runtime consequence.
- 2026-09-05 06:18 — P0.K1 is **PARKED after cycle 2/2 with 0/2 accepted runs**. The final
  collision-repaired 600-frame editor AutoFly run used the correct flight GameMode, exact
  4000×2040 emulated stereo, native exit 0, and 300 post-warm-up samples. It no longer contacts
  visual meshes or foliage and moves from roughly `(-1657,-487,35)` to `(-2163,-1379,87)` cm;
  largest-axis span is 902.082 cm, first-to-last distance is 1,026.050 cm, and maximum sampled
  3D separation is 1,032.703 cm. The deliberately conservative harness therefore rejects it below
  its unchanged ≥1,000 cm single-axis motion gate. More importantly, bounded contact evidence
  begins at 4.777 s against the intended `IslandAircraftSafety` `COLV_IslandMass` proxy and logs
  repeated contacts through the 8.000 s cap, so this cannot become the required 60 s
  takeoff–circuit–approach or a packaged denominator by changing summary math. The short-run
  19.020 ms frame and 19.024 ms GPU medians are not accepted performance results, and no top
  offender is claimed without a valid trace. This is consistent with H1's already-parked
  takeoff/stability defect. Evidence: `perf/summary-20260905-061357275.json` and
  `perf/logs/probe-20260905-061357275.stdout.log`. The temporary `NotifyHit` logger was then
  removed byte-for-byte from source and `SeaplaneVREditor Win64 Development` rebuilt successfully.
- 2026-09-05 06:22 — P0.F1 is **done** on a fresh full-renderer closure audit. UE 5.8.2 loaded
  collision-repaired map `9145e199…` under real D3D11/SM5 and reported FOLIAGE PASS across all
  11 checks: 49 HISM components, 8,086 instances, 27 unique meshes, 49/49 collision disabled,
  49/49 render-eligible/nonempty/resolved, serialized instanced-mesh usage intact, packages clean,
  at least one LOD and valid culls. SURFACES also remains 7/7 PASS. The composite stays honestly
  red only because project-wide preload repeats the already-recorded, unused legacy
  `Generated/UnityIsland/Materials/M_Island_Water` sampler-type compiler warning; the failing
  material has no render-eligible `L_Island` consumer. All 820 content files match the pre-run
  snapshot byte-for-byte. Evidence: `gates/level_audit.json`, nonce
  `20aace1f-68b6-4dfd-9771-a8464193671f`, raw SHA `05AC9A17…AA37`, engine log
  `04E70976…DE35`. No art/content change was made for this closure.
- 2026-09-05 06:35 — Deferred P0.A2 is **done** with a reproduced fixed-camera denominator.
  Before the transient test mutation, actor-free map `9145e199…` was copied byte-identically to
  `gates/backups/L_Island.before-p0a2-perf-actor-9145e199adf2084a.umap`. Fresh actor evidence then
  bound one `PerfFlythrough` actor, autoplay, loop −1, exact 3,600 frames at 60 fps, and unchanged
  sequence/spec hashes on transient map `108e6918…`. Two consecutive 5,400-frame launches both
  passed at exact 4000×2040 D3D11/SM5 with background GPU 0%, 5,100 post-warm-up samples and
  340.015 m camera motion. Run 1/run 2 frame medians are 20.914/20.925 ms and GPU medians
  20.892/20.907 ms; their critical frame/GPU/render/RHI median/p95/p99 values agree within 0.54%
  (GPU median 0.07%). The sole >10% relative delta is GameThread p95, 1.347/1.188 ms (13.38%) at
  a very small CPU tail; both GameThread medians and p99s remain within 4.64%. These exact numbers
  are the red baseline, not a budget pass. Evidence summaries hash `aa08761b…8711c4` and
  `40cb2f7c…10a91`; the latter is `perf/latest.json`. The actor was removed exactly once and fresh
  evidence proves none remains, 162 actors, and map `ec36c09b…`. Because binary save bytes need
  not rewind, `collision_roles_post_p0a2.json` independently re-audits the saved map: 156 static
  mesh components, semantic inventory `219933f4…`, 109 visual / 44 COLQ / 3 COLV, zero policy
  violations, zero unclassified colliders, and no mutation.
- 2026-09-05 06:38 — Pass-exit preflight fixed one orchestration defect in the already-owned
  A1 runner. After actor-free capture state is restored, sequence-mode `perf_probe.ps1` correctly
  refuses because its transient actor-bound map hash no longer matches; its deliberate `exit 3`
  previously could terminate the parent PowerShell process, while the next statement would label
  any returning invocation PASS without checking output freshness. `run_gates.ps1` now executes
  the probe in an isolated child shell and requires exit 0, a newly written `perf/latest.json`,
  and `status=PASS`; otherwise it emits `PERF.run FAIL` and continues through every remaining gate.
  Parser/diff checks pass. A focused `-SkipBuild -SkipCapture` consequence exercised the refusal,
  printed all 89 rows, wrote `gates/latest.json`, and recorded `PERF.run FAIL exit 3` with
  `REFUSED: map changed since perf actor verification`. It reported 34 fail / 3 skip without
  truncating the suite. The default full pass-exit run is next.
- 2026-09-05 06:41 — The no-skip Pass-0 exit suite completed and **read all 94 rows**. It rebuilt
  `SeaplaneVREditor`, freshly ran six discovered `SeaplaneVR.*` automation tests (all PASS), ran
  the three-shot capture transaction, attempted the now-correctly fail-closed sequence probe, and
  continued through every evidence gate. Final inventory is 58 PASS / 34 FAIL / 1 SKIP / 1 INFO;
  `gates/latest.json` hashes `d8847090…88882de`. Exactly 21 reds are unchanged look thresholds.
  Performance remains red at GPU median 20.907 > 8.07 ms, render median 19.536 > 5.95 ms and
  frame p99 22.595 > 9.44 ms; GameThread median passes at 0.865 < 5.95 ms. `PERF.run` separately
  records the expected stale transient-actor refusal rather than lying PASS. Other reds are the
  parked world/aircraft builds, 50 untracked cooked dependencies, stale map-bound VR/package/
  water/level evidence, and the level composite's known legacy-material log warning; missing
  `WORLD.collision` is the only skip. No threshold or content was tuned. This snapshot is the
  boundary evidence for commits; it is not a green-suite or gameplay claim.
- 2026-09-05 06:48 — Refreshed the read-only P0.J1 dependency classification before staging any
  binary. UE 5.8.2 Asset Registry traversal passes all 8 checks against the final actor-free
  `L_Island` SHA-256 `ec36c09b…`, reproduces exactly 50 targets / 50 affected / 0 unmatched, and
  confirms every target is reachable only through `L_Island`. Evidence
  `gates/map_dependency_audit.json` hashes `2b446859…02cf189`; the map remained byte-identical.
- 2026-09-05 06:50 — Committed the reviewed Pass 0 repository boundary as game commit `5c88744`.
  The index was an exact 68-path allowlist: 12 owned harness/collision scripts and 56 Unreal LFS
  objects totaling 86,733,963 bytes. Every staged binary was a valid LFS pointer whose declared
  size matched disk; all Python compile, PowerShell parse and staged diff checks passed. The content
  set contains the 50 dependency-audited packages, final map, A2/A3 sequences and owned water
  material; 363 B2/G1 diagnostic, legacy and off-plan assets remain untracked, along with unrelated
  `README.md` and grade-log edits. This prospective source-provenance repair does not refresh the
  old package or change the 94-row red truth snapshot. Independent scope review therefore vetoed
  a `pass-0` tag or Pass 1 promotion. Pass 0 is parked at U-7 pending explicit recovery/waiver choice.
- 2026-09-05 06:56 — User-independent current-state refresh closed the stale G-VR-0 evidence
  without touching content or resetting I1. A fresh real UE 5.8.2 D3D11/SM5 launch produced exact
  2000×1020 emulated stereo, 1000×1020 per eye, process exit 0, 5.000 s wall settle, zero
  unclassified red log lines and all 24 composite checks true. Left/right mean luma is
  127.501/138.897 and mean absolute eye difference is 46.805; canonical PNG SHA-256
  `74e4a973…01e0da`, composite `gates/vr_pair.json` `0f467f6e…915fa2`. Map `ec36c09b…`
  stayed byte-identical and the worktree gained no tracked change. Visual inspection now shows a
  recognizable cove, water, legacy red aircraft and seven-part cockpit proxy in both eyes, closing
  the earlier mostly-black composition caveat; it remains blockout/emulation evidence, not a
  live-headset result. Next user-independent refresh is the water-MPC no-op proof.
- 2026-09-05 07:00 — Refreshed the P0.E1 composite against the final committed map without a
  content mutation. The first full D3D11/SM5 commandlet reported APPLY `noop`; a second fresh
  process reported reload `noop`. All 10 composite checks pass: exact topology, five required
  collection bindings, zero compile errors, stable asset hashes, unchanged MI/map and exactly
  0 cm Pass-0 visible displacement. Final hashes are map `ec36c09b…`, MPC `85fca25b…`, material
  `f02da046…`, MI `486e5a8d…`; `gates/water_mpc.json` hashes `eca15d83…0bc245`. No tracked file
  changed. Next user-independent refresh is the full-renderer level audit; its known legacy
  material warning remains an expected red until the audit scope/consumer defects are repaired.
- 2026-09-05 07:03 — Fresh read-only full-renderer audit is current but intentionally red. UE
  5.8.2 loaded final `L_Island` under D3D11/SM5, exited 0, changed none of 820 content files, and
  recomputed SURFACES 7/7 PASS (33 render / 35 used interfaces) plus FOLIAGE 11/11 PASS (49 HISM,
  8,086 instances, 27 meshes, collision disabled 49/49). Of 19 composite integrity checks, only
  `no_log_errors` is false: project-wide preload reaches unused legacy
  `Generated/UnityIsland/Materials/M_Island_Water`, which still emits its SM5 sampler-type warning.
  Evidence `gates/level_audit.json` hashes `cd70d2d9…3acb247`, nonce
  `481fc3ef-6c12-4633-a494-3fdfaf594c1d`. The run also confirms the independent code review's
  recovery requirement: scope preload to level-reachable materials, enumerate classes that expose
  materials through `GetUsedMaterials` despite zero `GetNumMaterials`, and make the positive-pixel-
  statistic rule domain-aware. No warning was suppressed and no tracked file changed.
- 2026-09-05 07:05 — Re-ran the complete no-skip exit suite after the VR/water/audit refreshes.
  `SeaplaneVREditor` rebuilt and all six discovered tests passed; capture orchestration completed;
  every one of 94 rows was read. Final inventory is **60 PASS / 32 FAIL / 1 SKIP / 1 INFO** and
  `gates/latest.json` hashes `434bf635…98c7cf`. Exactly 21 reds are the expected unchanged look
  baseline; the remaining 11 are the fail-closed stale perf invocation, three untuned budget rows,
  stale package/provenance, parked world/aircraft evidence and level/surface/foliage composite rows.
  `WORLD.collision` is the only skip. No content, threshold or tunable was changed by this run.
- 2026-09-05 07:08 — Corrected the prior self-imposed U-7 hold after rereading the controlling
  pass rules. GAME-PLAN says a track may be raised **or parked**, “Parking is success,” and a pass
  may exit with parked tracks whose reasons become the next pass's first items; GAME-RUNBOOK's
  Pass 0 exit says nothing is tuned here, then mandates tag, checklist, raise and continue without
  waiting. Raw look regressions are required P0.C evidence, while the renderer denominator—not a
  green proxy budget—is K-L0. Therefore B2/G1/H1/J1/K1 remain honestly parked, U-7 is removed as
  an invented approval requirement, the exact six-question diagnostic checklist is issued, and
  the dependency-ordered Pass 1 queue carries every measured reason forward.
- 2026-09-05 07:16 — Committed the corrected Pass 0 state as docs commit `bbeb3a4` after an
  independent plan/runbook fidelity review returned GO. Created annotated `pass-0` tags in both
  repositories: game tag object `8a2d8f7` peels exactly to reviewed content/harness commit
  `5c8874411b6914386a7a49ecdd98e4073f88dd92`; docs tag object `1933b4f` peels exactly to
  `bbeb3a46465b76713f8cba13fa1b16067b9f5d1f`. The tag is the required breadth-first snapshot,
  not a green-game claim. CURRENT PASS is now 1 and P1.A1 begins immediately at audit-recovery
  cycle 1/3; headset answers may arrive asynchronously.
- 2026-09-05 07:59 — Closed P1.A1's full-renderer audit recovery in game commit `2acfb6c` after
  one bounded cycle and an independent re-review GO. The schema-2 D3D11/SM5 composite is 19/19
  PASS; SURFACES is 7/7 and FOLIAGE 11/11. Evidence `gates/level_audit.json` hashes
  `d593225e…d2bef`, nonce `4ca2760f-89bd-4705-b048-ef150b1d9cf1`: 162 actors, 35 used material
  interfaces, only 48 level-reachable project materials preloaded, 49 HISM / 8,086 instances,
  map `ec36c09b…` and all 820 content files unchanged. The native bridge regression test passes,
  including mounted `/Game` discovery and the zero-slot billboard case. A focused aggregate run
  consumed `LEVEL.audit`, `SURFACE.audit` and `FOLIAGE.audit` as PASS; its 89-row snapshot is
  56 PASS / 29 FAIL / 3 SKIP / 1 INFO (`2f27dbad…5e1f0`). Those remaining states are prior queued
  work. P1.A1 remains active and moves immediately to null-mode and stale-manifest controls.


- 2026-09-05 — Documentation audit requested by the user. Confirmed prior runtime thread
  initially idle; it later resumed and completed recovery commit 2acfb6c. Preserved that
  session's ownership/changes and inspected source, saved JSON/hash bindings,
  three old-map game captures and the current-map emulated stereo pair. No runtime was
  rebuilt/launched and no gate promoted. The audit found stale capture/level bindings,
  missing client-flight coverage, optional boarding that contradicted the user journey,
  overconstrained reference matching, stale orientation/status docs and physics/mooring
  contract drift. Updated PLAN/RUNBOOK/STATE/spec routing, added the seven style references
  and explicit visual/journey acceptance, retained cycle caps and all historical raw results.
  Next runtime action is remaining P1.A1 null/coverage/freshness recovery;
  the detailed measured baseline is in the dated audit/evidence snapshot.

- 2026-09-05 08:47 — Closed P1.A1's strict capture-freshness sub-item at game commit `059d7ff`
  and docs commit `c92e37d`; independent re-review returned GO. A fresh three-shot capture published
  a schema-2 PASS manifest bound to both current checkouts, UE 5.8.2/runtime DLL, bundle build ID,
  map `ec36c09b…`, 868 exact inputs (836 Content, six Config and all canonical script/spec/sequence/
  reference inputs) and three exact PNG hashes. Fingerprint `7e95f789…de9ce`, manifest
  `634e7450…fe722`; all 13 manifest negative controls pass. Shot gates remain truthfully 34/55 PASS.
  The post-commit level refresh is 19/19 (`8602ef65…54415`, nonce
  `57a2f7d6-58ce-46a5-bc8d-2ef87dca79ef`) with surfaces 7/7, foliage 11/11, 162 actors,
  35 interfaces and 49 HISM / 8,086 instances. A focused skip-build/capture/perf aggregate is
  90 rows = 57 PASS / 28 FAIL / 4 SKIP / 1 INFO (`53808465…70b`); it is not a replacement
  no-skip suite. P1.A1 advances to exact named client-flight coverage and filter-owned freshness.


## Current acceptance checklist — Pass 2 checkpoint, still open

Build: `G/gates/journey-package/build-p2-recovery-1/archive/Windows`; build/cook/archive PASS,51files/1,607,929,485bytes. Exact source/package/control proof is in G/docs/audits/2026-09-06-recovery; the current full audit and seven static views are in G/docs/audits/2026-09-06-pass2-exit. No current packaged startup or headset attempt was made at the Pass2 exit. Last all19 startup PASS remains p2-trim-1 shore2; that later startup campaign ended PARKED3/3. This historical Pass2 blocker was repaired during Pass3. Current departure/return remains unaccepted pending changed-powerplant validation and the remaining journey/device work. No complete-flight sign-off is requested.
All results below are **UNVERIFIED**. The user is not being asked to test missing features.

| check | required evidence |
|---|---|
| Startup / tracking | current default shore launch, actual headset/controller profile, stereo and tracked poses |
| Approach | move from beach to pier/aircraft with Sense, believable floor/scale, no snag or desktop intervention |
| Board / calibrate | reachable entry; stand-to-sit confirmation, correct seat height and no double tracking/world jump |
| Controls / departure | grab stick/throttle, rudder and engine/moor controls; taxi, plane onto step and fly out through the approved corridor |
| Return / recovery | circuit, landing, mooring, safe exit; reset and focus/tracking interruption recover without stranding |
| Graphics | seven style rows reviewed in current stills and moving stereo; user approves target quality |
| Performance | matched Shipping/instrumented route, actual per-eye dimensions, compositor counters and spec §6.5 statistics/45-minute soak |

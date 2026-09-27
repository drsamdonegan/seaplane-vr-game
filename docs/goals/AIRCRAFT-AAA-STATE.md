# Aircraft AAA — current state

LATEST HANDOFF, 26 September 2026. H231 forest-edge release inspected; current
Journey SHA a2c2b428 and package SHA 794ed5af verified. Both normal selections now
point to home-forest-edge-1. This supersedes H230 as the preservation baseline;
the historical head-fit receipts below remain unchanged. Aircraft has no pending
native batch for the delivered rough repair prototype and has not acquired the
slot. Environment may continue after its fresh survey. Headset playtest remains
the next step for the rough repair loop; the full aircraft objective is incomplete.

PROGRESS, 26 September 2026. Finite cylinder-head interface correction closed.
Head-fit04 is saved/reopened clean and three final images were inspected.
The original 36 head/valve/plug crossings are corrected in this source; measured
seating contacts and sampled valve/plug motion also PASS. Owned Blender26312
closed after identity verification; fresh native/build survey is empty with no
pending calls. Native ownership RELEASED to the environment task.
H230 Journey SHA c5c9d664, both home-cliff-join-1 launch selections and package
receipt SHA 29cbed9e remain exact. No Unreal/package changes or flight tests.
Full aircraft objective remains unmet. Induction impeller/drive and carburetor
feed remain unfinished; complete valve-train motion is still unaccepted.
Receipts: artifacts/aircraft/warbird-v001/head-fit-native-{review,release}.json.

Previous finite induction outlet/pipe source batch closed.
Induction-outlets03 is saved/reopened clean and its three images were inspected.
Owned Blender18256 closed after identity verification; fresh native/build survey
is empty, no pending calls. Native ownership RELEASED to the environment task.
H229 Journey SHA 3ec8c365 and both home-cliff-structure-1 selections remain exact;
package receipt SHA 10c3fe51 also verified. No Unreal/package changes or flight tests.
Nine intake connections pass their scoped checks. Broader checks found inherited
valve/spark-plug intersections on all nine heads; the dedicated head-fit04 batch
above now addresses these findings. Distribution impeller and carburetor feed remain
unfinished. Full aircraft objective remains unmet. Receipts:
artifacts/aircraft/warbird-v001/induction-outlets-native-{review,release}.json.

Previous finite dual-magneto source integration batch complete.
Magneto-installation03 is saved/reopened clean, images inspected, owned Blender9796
closed after identity verification. Fresh native/build survey is empty; no call is
pending at that checkpoint. Native ownership was RELEASED back to the environment task. H227 Journey SHA
c1460b3f and both normal home-wooded-relief-2 launch selections remain exact.
No Unreal/package changes. H229 above supersedes that environment baseline.
Full aircraft objective remains unmet. Review and release receipts:
artifacts/aircraft/warbird-v001/magneto-installation-native-{review,release}.json.

## Reviewed construction additions

- Head-fit04: matched valve crowns and steel seat inserts, open receiving pockets
  with backing lands, recessed plug wells, separate bronze plug bushings and copper
  sealing washers. Preserves valve stems, guides and cylinder datums; adds 36 parts.
  Source total 1,985 parts / 32 assemblies / 4,464,832 evaluated triangles.
  Reopened solid/graph/pose audit, 108 direct pairs, 468 mating-contact probes,
  90 opened interfaces and 486 valve-opening/plug-withdrawal pair samples PASS.
  The same original 36 failing head pairs now PASS. Intake surface/contact/bore
  and removal samples, rear joint, magneto mounts and 840 shared cylinder instances
  retain their focused checks. Cutaway, plug fittings and full-engine images read.
  This is source construction, not new repair gameplay, manufacturing validation,
  full valve-train dynamics or continuous hand/tool access acceptance.
  Notes: docs/reference/aircraft-warbird/HEAD-INTERFACE-CORRECTION.md.
- Induction-outlets03: nine manifold risers, flexible sleeves, split clamps,
  bent head pipes, gland packing and independent hardware; 153 new service parts.
  Source total 1,949 parts / 32 assemblies / 4,162,990 evaluated triangles.
  Integral manifold outlet bosses and shared head intake bosses have actual bores.
  Reopened solid/graph/pose audit, 324 selected new-part pairs, 45 contact planes,
  234 bore probes, 108 rigid removal samples and 900 pairs restricted to the changed
  head region PASS. Prior rear-joint/magneto interfaces and all 808 shared cylinder
  instances retain their checks. Full-engine, connection and exploded images read.
  Historical finding: all 36 whole-head valve/plug pairs fail in both baseline
  magneto-installation03 and this candidate. Those saved reports remain
  REVIEW_REQUIRED; the later head-fit04 source corrects the interfaces. Local
  intake checks do not establish whole-head fit. Flexible sleeve deformation,
  hardware paths, full hand/tool access and operating induction remain unaccepted.
  Notes: docs/reference/aircraft-warbird/INDUCTION-CONSTRUCTION.md.
- Magneto-installation03: preserved magneto02 fitted twice to engine-integration02.
  Left impulse unit has a separate 40 mm spacer and two-dog drive adapter; right
  unit has a shortened shaft and direct coupling. Mounts remain on the gearbox
  during unit removal. Combined 1,796 parts / 22 assemblies / 3,679,848 evaluated
  source triangles. Fixed inherited 0.15 mm boss/gasket intrusion, flange bolt
  seating and Boolean wire remnants. Reopened solid/identity/graph/pose audit,
  38 left and 28 right internal pairs, 139 mounting pairs, eight gasket planes,
  external engine proximity, 34 removal samples and affected existing interfaces
  PASS. Full engine, installed and detached images inspected. No full sweep,
  hand/tool clearance, timing or impulse-operation acceptance.
  Notes: docs/reference/aircraft-warbird/MAGNETO-INSTALLATION.md.
- Engine-integration02: reviewed engine03 plus gearbox/generator/oil assembly now
  share the engine coordinate frame, with 107 new rear-joint service parts.
  Combined total 1,586 parts / 17 assemblies / 3,259,320 evaluated source triangles.
  Separate casing halves, dry access towers, seals, gaskets, mounts and keyed shaft
  coupling bridge the engine/gearbox gap. Refined the coupling bore after native01
  exposed faceting inside its nominal crank clearance. Reopened structural audit,
  2,316 selected joint pairs, six gasket planes, prior focused mechanism/accessory
  checks and 17 generator service sample distances PASS. Preserved 808 cylinder
  instances and joint positions. Full rear, opened-case and drive images inspected.
  Notes: docs/reference/aircraft-warbird/REAR-JOINT-CONSTRUCTION.md.
- Generator-installation01: generator and oil pump mounted together on a fresh
  accessory candidate. 355 separate parts, 584,830 evaluated triangles. Reopened
  solid/graph/pose and selected accessory/generator/pump/mount surface checks PASS.
  Eight bolt-withdrawal and nine generator-detachment sample distances PASS.
  Corrected hidden mounting bolts with a wider flange and accessible bolt circle;
  matched the case pad/gasket and shortened coupling entry for shaft shoulder room.
  Installed, fasteners-withdrawn and detached images inspected. This does not prove
  continuous removal, containment or complete tool/hand access.
  Notes: docs/reference/aircraft-warbird/GENERATOR-INSTALLATION.md.
- Oil-pump04: 58 separate parts, 158,594 evaluated triangles. Reopened solid/graph/
  pose audit, 50 selected surface pairs and four washer contact-plane checks PASS.
  Pressure/scavenge stages, relief valve, shafts, bushes, keys, gaskets and unions
  are separate. Four standalone images inspected. Spring end-seat interference,
  coupling shoulder fit and flange bolt seating corrected.
- Oil-pump installation02: 168 separate parts, 432,564 evaluated triangles. Reopened
  generic audit, 40 accessory pairs, 50 pump pairs, four washer contacts and 207
  mounting pairs PASS. Flange/gasket gap zero; shaft ends separated by 7.4 mm.
  Installed and detached images inspected. Assembly metadata records whole-pump
  removal after four flange bolts; this is source construction, not new gameplay.
  Receipt: artifacts/aircraft/warbird-v001/oil-pump-native-review.json.
  Notes: docs/reference/aircraft-warbird/OIL-PUMP-CONSTRUCTION.md.
- Accessory02: 111 separate parts, 276,544 evaluated triangles. Generic solids,
  identities, service graph and assembled transforms PASS after reopening; all
  40 selected surface pairs PASS. Assembled/gears/exploded images inspected.
  Lowered overbright review lighting and fixed the clipped exploded-view framing.
  Separate rear casting/cover, gears, keyed shafts, bushes and fasteners are built.
  Four transit covers explicitly protect unfinished accessory installations.
- Generator02: 188 separate parts, 154,768 evaluated triangles. Generic audit and
  all 439 selected surface pairs PASS after reopening. Assembled/internals/armature
  images inspected. Native01 found coupling/round-shaft shoulder interference;
  shortening the coupling rear edge 0.5 mm fixes it, leaving 0.3 mm nominal room.
  Layout07 includes a new shoulder check and passes. Winding route07 also passes.
  Separate yoke/end frames, field packs, 24 continuous two-turn lap coils, insulated
  slots, commutator, brushes, bearings and coupling are present.

Sources, source hashes, image hashes and exact review limits:
`artifacts/aircraft/warbird-v001/accessory-generator-native-review.json`.
Construction notes: docs/reference/aircraft-warbird/ACCESSORY-CONSTRUCTION.md and
GENERATOR-CONSTRUCTION.md. These supersede the prior offline-only checkpoints.

## Next unfinished work

The main engine, rear support, gearbox/pump/generator and both magnetos are now
integrated in one source candidate. The current induction batch adds nine outlet
connections. Its broader head audit found inherited valve/spark-plug intersections
on all nine heads; both baseline and candidate reports retain those findings.
Correct these interfaces before declaring the engine mechanically complete.
Generator end turns are sparse construction
routes; production winding fill/bindings, field interconnects, brush/output bus,
cooling duct and regulator are unfinished. The crank/input connection is built, but
the induction chamber still needs its inlet and distribution impeller/drive.
Starter, magneto phase/impulse motion/ignition wiring, oil tank, pickups, filter, cooler,
hoses and engine galleries remain unfinished. Generator coupling/shoulder fit is
now checked in the combined candidate; electrical/cooling connections remain open.
Selected assembled surface tests do not prove containment or complete
removal/motion clearance. Full-aircraft exterior/interior, finishing and Unreal
integration are still required by AIRCRAFT-AAA-GOAL.md.

Next native batch, after reacquiring ownership: correct the inherited head/valve/
spark-plug fit, then complete induction distribution/drive/inlet construction in a fresh candidate;
then build starter, remaining oil/fuel/ignition connections and engine mounts.
Preserve earlier sources and the
playable repair prototype. Do not repeatedly polish a small finished module while
leaving required engine/aircraft systems unbuilt. Physical repair-playtest feedback
can guide the next gameplay iteration; it does not block independent source work.

## Latest user direction — rough repair first

User explicitly requests a quick rough engine/component model and an executable
repair loop before more AAA detail: access engine, remove pieces, replace a faulty
part and reassemble. AIRCRAFT-REPAIR-PROTOTYPE.md owns this immediate priority.
Previous audio-only continuation: NO PROGRESS for the aircraft goal. This turn is
PROGRESS: reviewed/reopened magneto02 and delivered the rough repair prototype.

Current prototype implementation (DELIVERED; packaged loop PASS): independent
workshop map plan, lightweight radial/cowling/lead/plug Blender authoring script,
Unreal maintenance-bay actor and explicit repair rules, existing explorer grip/
trigger integration, forgiving refit/tray handling, fault/repaired idle test,
and focused rules/native placement tests. Files: scripts/aircraft/repair_prototype.py,
scripts/game/repair_prototype{.json,_native.py}, and Source/SeaplaneVR/{Public,Private}/
Maintenance. Rough source now generated through Blender MCP:151 components,
8 exports/59348 triangles; assembled/open renders inspected, reopened clean and
Blender26380 closed. Final editor build04 PASS;23 Maintenance/Journey/Audio tests
PASS without warnings. Eight meshes and52-actor workshop saved/reopened via MCP;
Python rotation ordering and player/bench clearance fixed;7 walking surfaces use
IslandTraversalQuery. Final workshop map SHA5dbefe8e97e357e8ae561046beff163e375298bf3e55140df87b599baca32a9b.
Two native runtime full repairs and the final packaged repair PASS, correctly
replacing the plug, reassembling and reaching600RPM/complete. Reviewed packaged
cowling-off/new-plug/complete images. Player spawn clearance check also PASS.
Editors12648/2068 and runtime3912/second runtime are closed; no native MCP call
pending. Temporary REPAIR_ dispatcher route restored/removed. H223 island map
remains ef0b3dd952579566bd59efd38532f7b1238fc22dbedf2783c87b14290ee0fd1c.

NATIVE/BUILD OWNERSHIP RELEASED: package exec session96751 completed exit0; build
run repair-prototype-2 has a PASS build/cook/archive integrity receipt at
gates/journey-package/build-repair-prototype-2/package.json. Playable archive:
D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows. First package repair-prototype-1
failed after a compiler stall; verified UBT22320 stopped, children exited, wrapper
failure preserved. Fixed PackageWin64.ps1 NoUba: explicitly build editor/game with
global -NoUBA, then BuildCookRun -skipbuild. UE5.8 UbtArgs were target-local and
failed to disable detouring for the combined build. Second build compiler modules
confirm no UbaDetours; second native wrapper, cooker, archive and integrity checker
all completed successfully. Packaged runtime24024 closed exit0 with full repair
PASS; no live native/build handles remain. Both root launchers passed actual
Windows PowerShell dry runs. Delivery and release receipts are in
D:/SeaplaneVR-Assets/aircraft/repair-prototype-v001. Code is stable for environment
thread01a099e6-8286-7080-9e11-e1a188f77df7 to resume H224/native/ordinary packaging.
The rough repair awaits the user's physical VR feel/fun feedback. The full-goal
continuation above adds missing assemblies rather than polishing the magneto. H221
normal launch selection is unchanged. docs/ENGINE-REPAIR-PLAYTEST.md has controls.

Magneto02 checkpoint:112 separate parts,213918 evaluated triangles. Three assembled,
interior and impulse-coupling views inspected. Shared partial-lathe cap winding
fixed after four nonmanifold solids in01;02 solid/id/dependency/pose and38 selected
surface checks PASS. Saved source reopened clean, same audits PASS; SHA256
74a8f5abe3f37ec6cb658f66f4b0242c02b723b004f3b01cd4e2136595a7042b.
Blender8036 was closed after identity/reopen verification and native ownership
explicitly released to the environment H223 window. Environment subsequently
acquired Blender18000. Receipt magneto-review-02/native-slot-release.json.
That magneto release is historical. Environment H223 completed and returned the
native slot; current repair ownership and next steps are recorded above.

Current magneto.py/geometry.py also contain NEW UNEXECUTED lead/insulator/round-bore
drafts made before the user's rough-first redirection. They are not in saved02 and
have no geometry/clearance/image acceptance. Park them. Detailed engine03 and
magneto02 remain durable construction sources, not the first gameplay mesh budget.

## Earlier detailed construction history (superseded queue below)

Previous goal turn PROGRESS: engine-core checkpoint committedc410f1e.
Current continuation PROGRESS: original magneto source and standalone authoring/
review entry points are prepared offline. magneto.py/magneto.json include housing,
shaft/magnet/core/windings, distributor gears, breaker/contacts/leaf spring,
condenser and saddle, insulated distributor/brush,9 terminals/glands and hardware.
FAA ignition pages4-6/9/10/11 and induction3-7 rendered/inspected; hashes and exact
scope in docs/reference/aircraft-warbird/MAGNETO-CONSTRUCTION.md. Syntax compilation
and pitch/ratio/firing-order arithmetic PASS. No magneto native generation, image,
fit or saved-source acceptance yet. build-magneto-01-request.json is prepared but
UNEXECUTED. It resets a dedicated asset scene, so inspect the fresh session first.
Environment owns native package/scenery window for H221; its latest observed
live job was python16304 finishing beach-stone-composition-2. Wait for explicit
release; do not infer handoff from closed Blender/editor processes alone.

Latest native aircraft milestone: Engine03 saved/reopened with1,124 separate parts and
13 assemblies,2,509,070 evaluated source triangles. The crankcase, nine cylinders,
crank/counterweights, master/articulated rods, compound gears, cam and18 tappets
are now authored. Source SHA706b589af4f551eae7a38f89bb92bb61de0067d67237be981e0e43e6918c2c18.
Solid/identity/dependency/pose checks PASS; all9 actual pin/bushing centres agree
within0.067 micrometres;808 repeated pieces share geometry but remain separate
objects. All45 selected evaluated surface pairs PASS at the saved crank angle.
These are narrow checks, not complete motion/manufacturing/service validation.
Engine02 assembled/rotating/timing views and corrected03 assembled/timing-rear
views personally inspected. Corrected2 nonmanifold heads,6 intersecting rollers,
timing spindle/retainer fit and buried nose bolt heads. See ENGINE-CORE-REVIEW.md.
Cycles OptiX kernel compilation failed; CPU renders succeeded. Saved03 reopened
clean; repeated native audits PASS. Owned Blender15504 closed after identity/hash
verification; fresh native process survey empty. Explicit native RELEASE sent to
environment thread01a099e6-8286-7080-9e11-e1a188f77df7 for its beach-stone window.
Receipt: engine-review-03/native-slot-release.json. No live aircraft native call.
No Unreal/runtime/map changes by aircraft. Continue accessories offline until handoff.

First cylinder construction milestone:101 separate service parts,214132 evaluated
source triangles. Latest source: cylinder-review-09/Warbird-cylinder.blend;
SHA256 d8e43fb3e4333804c782a5400914500cecd0e1c003a5b8149a61e8da06588dd0.
All101 solid/transform/dependency checks PASS. Native render review corrected
boxy covers, excessive studio bounce, missing rocker housings and a spring-pocket
cut that breached the housing lip. Base gasket now has matching stud holes.
This is a construction candidate, not a finished model or runtime budget.
Details and remaining scope: docs/reference/aircraft-warbird/CYLINDER-REVIEW.md.

## Observations

- Current original procedural source: artifacts/aircraft/reference-v1/
  ReferenceFloatplane-contact.blend (latest contact/cockpit correction); also retain
  ReferenceFloatplane-finished.blend. Authored by scripts/game/author_reference_aircraft.py
  and finish_reference_aircraft.py, with reference_aircraft.json configuration.
- Manifest reports 19 exported parts, 39,202 triangles. Wing is one combined mesh;
  Nacelle combines cowl, rudimentary nine-cylinder front detail and shaft. Float
  fittings and struts also combine multiple independently removable pieces.
- This partition is inadequate for the user's requested mechanical teardown.
- Config uses centimetres in the established aircraft body datum; +X nose, Blender
  +Y port, Unreal +Y starboard. Approximate existing span 10.5m and length 8m.
  The new engine will use metre local coordinates with an explicit integration map.
- Historical runtime image decoded without editing into warbird-v001/
  baseline-runtime-20260909.png and visually inspected. It is a dated baseline,
  not a fresh native rendering of today's map.
- Old AIRCRAFT_PROVENANCE.md concerns a different unresolved intake GLB. New work
  will be original authored geometry; do not import that GLB or claim its license.

## Paths and next work

- Scope and completion matrix: AIRCRAFT-AAA-GOAL.md.
- Source/scripts: scripts/aircraft/warbird/.
- Artifacts: artifacts/aircraft/warbird-v001 -> D:/SeaplaneVR-Assets/aircraft/warbird-v001.
- FAA chapter downloaded intact; pages 1-10 through 1-14 and 1-18/1-19 inspected.
  Source record and precise scope: docs/reference/aircraft-warbird/ENGINE-CONSTRUCTION.md.
- Initial original authoring modules: engine.json parameters/materials, geometry.py
  solid helpers and stable part metadata, cylinder.py complete representative module,
  mechanism.py master/articulated train, author.py build/render entry points and
  review.py solid/transform/dependency checks. All syntax compile. MCP tools and
  original saved source inspected; cylinder revisions01-09 generated, failures retained.
- Latest reviewed render: candidate09 assembled image. Internal geometry reviewed at08,
  exploded arrangement at07. The09 changes affect head spring-pocket depth and
  base-gasket stud holes. Fresh assembled09 image inspected; post-render and reopened
  saved-source audits PASS with101parts and original matrices, source dirty=false.
- Historical magneto work order (superseded by the reviewed additions above):
  after explicit native handoff, inspect then generate magneto-review-01
  using author.build_magneto. Run solid/dependency audit and28 named magneto surface
  checks, review assembled/interior views, correct actual failures, save/reopen.
  Complete impulse coupling and internal lead terminations; integrate two units
  after the representative magneto is reviewed. Do not claim the draft is finished.
  Then rear accessory housing and drives, starter/generator, induction/
  carburettor and oil equipment, then intake/exhaust/ignition routing, cooling
  baffles and mounting. Prepare source offline during the environment native window.
  Continue with fresh engine04 outputs when handed back; do not overwrite03.
  Finish valve lift/phasing and matching rocker/pushrod/spring poses before calling
  the operating internals correct. Engine03 remains a static construction candidate.
  crankcase.py/timing.py and author.py engine mode are now executed/reviewed.
  Do not restart the cylinder milestone or substitute it for the whole aircraft.
- Removal vectors now derive from each part's actual axis by default; explicit
  vectors are in assembly coordinates and converted to part-local coordinates.
  This corrects the old pin/angled-valve metadata; full-engine direction audit PASS.
- Remaining cylinder detail: threaded head/barrel shrink joint, thread/retention
  finishing, port mating flanges, material wear/UVs/LODs and complete-engine fit.
  All are unfinished, not covered by a part-count claim.

Whole-aircraft exterior/internal systems, native integration and final visual/
performance review remain incomplete. These detailed source batches change no
Unreal aircraft asset or map. Current normal launchers point at H231
home-forest-edge-1. The separate rough repair prototype remains available through
Play Engine Repair VR.cmd and Play Engine Repair Desktop.cmd; its complete repair
loop passed packaged checks, but physical headset comfort and fun remain untested.
NEXT source work after explicit native handoff: coherent induction chamber and
impeller/drive construction, then carburetor feed and the remaining engine systems.

# AAA102 cliffside vegetation composition

The compact reference has small pockets of growth on inner ledges and a fuller wooded rim.
Read photo4/photo6 in docs/reference/new-island-compact-arch-2026-09-13. The fresh native survey
found oversized mature tree silhouettes on ledges. Historical AAA43 already thickened beach
tufts and AAA91/92 added420 understorey shrubs; this study does not repeat either treatment.

431 tree root-centre vertical traces were valid.159 near-face root candidates were measured
against terrain6m/12m outward from the basin centre.23 have terrain12m outward more than8m
above the root, distinguishing cliffside pockets from the wooded rim. See ledge-selection.
The selection is deterministic and explicitly listed. The smaller silhouette was reviewed
before source authoring. The source is a105400byte linked placement library, not a duplicate
terrain or crown mesh. It links accepted Continuous69 terrain and7 TwigContinuity prototypes.
Source dependencies and fourLOD export arrays are pinned in source-manifest.json.

source.py runs only through official Blender MCP/source-client.py. It reconstructs native
poses/root deformation and checks foundation vertices plus triangle/3cm-plane intersections
sampled at5cm. Nearest-surface signed distance checks every point;12 samples/LOD use three-ray
volume parity. The original2cm tolerance is unchanged. Native/Blender ground agreement is
under2mm. Scaling alone failed one early footprint check; author_fit retained that failure,
then selected the minimum downward step of2.5cm needed, bounded by50cm. Only three trees need
correction:12.5cm,30cm,2.5cm. All23/fourLODs pass. Saved/reopened source preserves scale and
root modifier; physical wind/stereo/gameplay are not established by static foundation tests.

Fresh Unreal preview applies exactly23 scale changes and three height changes through MCP.
Instance arrays are individually checked within1e-10, then their derived hashes are masked
only for the affected components before comparing the remaining complete625actor world.
Original world is restored by reloading the unchanged production map, verified exactly.
Repeated transform roundtrips caused4.44e-16 differences and hash failures during the first
timing attempt. The successful timing reconstructs each phase from the saved original map;
it never relaxes exact production restoration. Four-second settling does not exclude every
reload/streaming stall: retain the900.9442ms frame maximum and280.5842ms GPU maximum.

Operations: launch-owned.ps1 with a fresh numbered owner, list_toolsets, describe NewIslandTools,
then COMPOSITION_REVIEW1_OPEN, SELECT_FITTED, VIEW_*, optional finite MOTION_START_WALL/TIMING_START,
MOTION_STATUS and CLOSE. All calls serial. No C++/Blueprint changed. No promotion method in
this study. Source is saved; native preview is restored; current playable remainsAAA101.

visual-review.json distinguishes inspected stills from merely captured motion frames.
Candidate improves scale but still has repeated isolated tree forms; it is not fullAAA
acceptance. Integrate the exact source recipe, save/reopen, package and review runtime next.

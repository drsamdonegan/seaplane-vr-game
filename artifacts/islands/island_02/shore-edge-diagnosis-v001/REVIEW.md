# AAA163 shoreline edge decomposition

Progress, 2026-09-23; parent897cec30. The current production scene was inspected
and matched against H160's complete625actor snapshot and WaterFacet01 graph before
any diagnostic selection. No production geometry, materials or map were saved.

Twelve native2038x788 originals were opened: three matched views (arch mouth,
arch passage and beach toward water), each with production water, local radiance
disabled, neutral refraction, and both sea/deep layers hidden. Every final capture
has three warmups. All48 captures verify actual camera position within.02cm,
rotation within.001degree and90degree FOV. Wave/caustic phase was not locked.

NoLocalRadiance01 disables Custom27 and30 only: lagoon/exterior baked reflections
and the local direct-sun addition disappear; existing volume colour and built-in
lighting outside the local masks remain. NoRefraction01 replaces only Custom10
with neutral PNO1. Both preserve the other graph fields, instance parameters and
all11explicit texture bindings. Four assets compiled without errors and were saved
unassigned in ShoreEdgeDiagnosis_V1Trial. They are diagnostic controls, not art
candidates and must not replace WaterFacet01 in production.

## Findings

- Neutral refraction retains the broad hard arch and beach transitions in all
  three views. Refraction strength is not a supported primary fix.
- Removing local radiance eliminates bright reflection patches and exposes the
  depth/shape contrast more clearly. The angular arch-foot boundaries and steep
  bank remain; removing reflections is not a fix either.
- With water/deep surfaces hidden, the mouth exposes a deep vertical cut and
  folded-looking/pointed basal geometry. The inner bank appears as a steep, rather
  uniform band. These observations support correcting the submerged junction's
  shape, rather than repeating opacity, foam, reflection or fairing parameter
  sweeps. They do not prove a mesh intersection or a specific topology defect.
- Terrain depth colour, existing underwater caustics, lighting and materials stay
  active in WaterHidden. It is not a neutral grey geometry render, so appearance
  cannot be assigned solely to shape. Prior current-source cross-sections and a
  new explicit coarse patch must establish the geometric correction.
- Cliff caustics, accepted exposed cliffs, trees and jetty remain present. The
  final restoration/reload compares the complete world, not just selected actors.

The older fairing's15new boundary edges all come from removing five exactly
zero-area coarse triangles. inspect-coarse-boundaries.py verifies original/later
face correspondence and the edge sets. This invalidates treating those edges as
proof of production holes. It does not establish production watertightness or
excuse the older fairing's visual rejection. Initial host JSON serialization of
NumPy IDs failed before output; corrected native integer conversion is recorded.

## Separate pacing inspection

Existing AAA162 overhead rows253..259 show90.0105ms RenderThread/EventWait at255,
then the GPU/basepass spike at256 and93.0835ms GameThread/EventWait at256. Pending
texture-stream data and level loads are0, desired texture data loaded is100percent
through that window. These counters narrow the investigation but do not identify
the waited task, driver stall, all I/O, or profiler overhead. Engine code permits
query waits; no trace connects that code to this event. A256-entry CSV marker list
is not evidence of a256-frame periodic stall. No new pacing or VR90 pass is claimed.

## Next bounded art step

Build one **newly constructed continuous submerged arch-foot patch** from explicit
wall and bed boundary curves, with shared vertices and controlled cross-sections,
through Blender MCP. Work from current ShoreGrade sourcebbca346d; the older coarse
control is reference only, not the accepted candidate. This is a replacement
junction, not more smoothing, radial erosion, detached cover rocks or stacked
bedrock terraces. Start with the previously identified local submerged region;
inspect the current cross-sections before choosing boundaries.

Keep geometry at/above-.25m exact, preserve whole faces touching the22.6m taxi
corridor and preserve the external crop boundary. First prove continuous joins,
oriented nondegenerate faces, no unintended internal boundaries/folds and the
protected geometry. Obtain a neutral shape view and matched water-on arch mouth,
arch passage and downward views before any dense terrain, bathymetry or LOD work.
Reject if the folded curtain/pointed lip persists or the patch adds a detached
ledge. Do not reset AAA133/147/149/152 failure history. The broader beach bank is
a separate issue; do not broaden this candidate to the entire lagoon.

Owned editor10292 restored/reloaded canonical production and exited normally.
The MCP client's session-termination warning occurred after the successful close;
the native log records clean exit and actual process/listener absence is checked.
Preservation covers current source/map/BuiltData/24packages/19unrelated/31external/
2selectors and all51archive payload files. Raw native evidence is archived with
every member hash checked. Current playable remains new-island-water-facet-1.
Whole NI-AAA remains ACTIVE; user visual acceptance, played route and stereo exits
are unproven. No C++/Blueprint work, gameplay mutation or new cook occurred.

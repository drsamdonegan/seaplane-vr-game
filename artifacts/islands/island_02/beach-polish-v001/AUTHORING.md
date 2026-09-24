# Beach and seabed shading study

NI-D09 / NI-AAA, 2026-09-19. Parent production commit37df165d. The retained
revision is saved, reopened and delivered as **new-island-beach-polish-1**.
The prior water-polish archive remains intact.

The observed defect is a faceted, steep-looking shoreline lip in the camp view.
This experiment isolates the inherited cliff normal clamp before any geometry
change. It is not a new cliff revision and does not change the accepted cliff
material. Full AAA quality remains open.

## Source

Official Blender MCP, sole process25456, loopback9876; controls
`gates/mcp/aaa10-beach-polish-source-1`. Start from the saved CoveIntegration
source, SHA b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d.
Inspect, survey, author, save/reopen and export serially through `source.py`.
The original source was reopened cleanly before the Blender server exited.

`shore-survey.json` retains3,135 vertical casts across11 beach sections.
Dry sand is mostly a gentle slope; the submerged edge is steeper. The entire
shared terrain had custom normals capped8 degrees from each triangle face,
including sand and seabed. `normal-config.json` selects only sand/seabed faces
with normalZ>0.25. It uses angle-weighted corner normals with a35-degree cap.
The original custom normals are copied unchanged for every other corner.

Saved/reopened candidate SHA3d910242afd728a59340abe3aabd75f9feb82004a210b8c53d6b94a3ce87c6f8.
FBX SHA950698c0cc543d21c6f17d0fc142601d87da1d6352a8a78f3e195b85564387c4.
Every vertex, triangle, material index and UV is exact. All6,447 other objects
are exact, including1,162 plants, camp and jetty. Protected corner normals are
byte-exact. Of29,299 eligible faces,13,778 corners change by more than0.1degree.
The complete source contains6,448 objects and the terrain has2,985,174 triangles.

## Native review

Official serial Unreal MCP, process21244; controls
`gates/mcp/aaa10-beach-polish-native-1`. Fresh list_toolsets/describe_toolset
precede operations. Entry point is `ART_ROCK_PATCH_BEACH_POLISH1_*` through the
existing NewIslandTools. No C++ or Blueprint changes are required.

`native-pilot.py` inspects the current584-actor canonical world and accepted
light/material/HISM custom-data/LOD/velocity fields. The candidate is imported
into a new BeachPolish_V1Trial namespace. It inherits the accepted static-mesh
build/collision settings and four existing materials. Only the terrain mesh
binding may change in the preview. `verify-native.py` compares every native
triangle/corner against the source and fresh dumps of the accepted mesh;
protected rock/ground normals must also remain exact.

Four matched native pairs were reviewed: camp arrival, beach detail, shore
detail and beach-to-water. The angular shading along the lip beside the jetty
is visibly reduced. Retain this shading improvement. The physical steep bank,
an isolated pale triangular patch on the sunlit sand, distant arch reflection
and close jetty facets remain open; this does not finish the beach or NI-AAA.

Every native triangle position and UV matches both source and accepted mesh
exactly. Rock and ground normals match the original native values exactly.
Maximum source-to-native normal quantization error is0.3891degree. Mesh bounds,
four slots, build settings and complex collision settings match the original.
Static route/depth probes pass; no played flight/taxi claim is made.

Four alternating600-frame editor camp captures retain exact camera readback
and scene restoration. GPU medians: baseline11.6561/11.6664ms, candidate
11.74325/11.6854ms; paired differences+0.08715/+0.019ms. Median draw calls661
in every phase. These small observed changes are not statistical equivalence
or headset acceptance. GPU residency dropped after the first phase in both
variants; do not claim a candidate memory saving from that transition.

Save/reopen and packaged delivery receipts are separate from these native
comparisons. The whole goal remains active and final visual approval is open.

Delivery: fresh20752, seven packaged camera pairs/600-frame CSVs, native exit0,
startup and full source/cook/archive checks PASS. Both launchers select the
new independent archive. See the2026-09-19-beach-polish audit.

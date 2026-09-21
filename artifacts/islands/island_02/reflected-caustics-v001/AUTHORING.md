# NI-D12 reflected water light on lagoon cliffs

The user explicitly asked for beautiful moving and flowing ripple light on the rock
faces. ReflectedCaustics02 adds a localized, animated emissive light contribution
to the existing limestone material's previously unused emissive output. It is an
artistic reflection approximation, not a ray-traced caustic simulation.

## Retained version

Duplicate LagoonShore01 parent/instance into ReflectedCaustics_V1Trial. All existing
nodes, material settings and outputs remain exact. The only new output is emissive;
only the production terrain component's limestone slot0 changes. Other material
slots, geometry, physics, trees, beach, jetty, water, sunlight and underwater caustic
light function remain exact. Production world625actors; map77a4e8cf, BuiltData148e438f.

Use the original project-authored64frame,2048x2048 refraction-density atlas from
ShallowCaustics_V1. It has padded8x8 cells and no external image source. Two blended
vertical world-space projections keep scale coherent on different cliff faces.
The14second morph cycle includes gentle drift. Lagoon-facing normals, island radius,
height and distance filter the illumination. Fine detail fades at distance to limit
shimmer. Existing cliff base colour tints the added light.

01 was rejected as small and sparkly. Keep its source recipe/HLSL, candidate and
assets as diagnostic history.02 uses16m horizontal/8.5m vertical texture repetition
with larger connected caustic cells, strength1.25, softer ribbon thresholds, height
rise0.1..0.65m and fade4.5..13.5m. Native imagery showed a much more legible flowing
network while retaining rock relief. Original right camera was too close and was
replaced by the corrected right-context framing; no geometry adjustment.

## Verification and resumption

Serial NewIslandTools.operate ART_ROCK_PATCH_REFLECTED_CAUSTICS1_* through official
Unreal MCP; never overlapping native calls. native-pilot.py is the versioned helper.
Fresh owner pointer gates/mcp/aaa95-reflected-caustics-1/editor-process.json.
Do not replay setup,PREPARE,PREPARE_V2,PROMOTE_IN_PLACE or prepare-delivery: outputs exist.
Save is in-place on canonical map, with exact prior-map rollback. Never SaveAs over
the canonical map; that previously deleted BuiltData in an unrelated earlier pass.

Fresh review: OPEN_PRODUCTION, VERIFY_ASSETS, VIEW_*, wait for/inspect actual PNG,
CLOSE, wait for process exit before building. GetStatistics explicitly finishes
shader compilation before captures, following AAA94's saved-material diagnosis.
Fresh editor20316 verified the whole world, graph/parameters/packages and actual wall.
Native stationary wall41captures;0/20/40 inspected to establish visible pattern change.
Mono right-wall ABAB600frames per phase:16.6687,16.62615,16.6178,16.69735ms GPU;
paired-0.04255/+0.07955ms. Not headset90Hz or complete temporal acceptance.

Package helpers target new-island-reflected-caustics-1; keep lagoon-surface-2 as
rollback until verified. Static review uses wall_close/waterline/aerial/home_water.
Packaged motion deliberately holds wall camera fixed to inspect animated light,
then moves through waterline. Its wall pose verifier requires exactly one unique
position; waterline still requires at least140verified changing poses. Both have
1200telemetry frames. This is a change in review intent, not a relaxed moving-path gate.

Use python from PATH for Pillow-bearing CSV/image checks; the MCP venv is for MCP
capture and lacks Pillow. Use pwsh for the owned package builder. No C++/Blueprint
change in this task. Full NI-AAA remains active after NI-D12 delivery.

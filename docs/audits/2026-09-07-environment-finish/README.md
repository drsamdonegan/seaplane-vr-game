# Environment finishing checkpoint — 2026-09-07

The user prioritised the AAA environment ahead of remaining gameplay implementation.
This checkpoint saves a visible improvement to water, shore colour and plateau ground.
**The environment is still below the reference quality and is not AAA accepted.**

## What changed

- Unreal MCP: a new water parent retains the existing animated normals, surface lighting,
  renderer settings and water MPC displacement. DepthFade drives shallow/deep colour and
  absorption; a separate 30 cm intersection fade softens contacts. The square 2.4 km seabed
  boundary is no longer visible in the matched aerial/exterior views. Deep opacity reaches
  1 at 18 m of view-ray depth. This is an artistic depth blend, not spectral transmission.
- Unreal MCP: a separate sand instance changes only underwater absorption/deep-colour
  parameters on five render substrates. Dry beach parameters are retained. The pier view
  now reads turquoise instead of grey/beige. Grazing reflections and shoreline geometry
  still need work; this does not close the whole water style row.
- Blender MCP: an original deterministic 2048², 8 m tile supplies soil, olive/pine litter,
  limestone grit and a DirectX normal map. The packed source is
  `artifacts/environment/ground-finish-v1/GroundLitter.blend`.
- Unreal MCP: ground blends onto three plateau render meshes with irregular coverage and
  a slope mask, retaining exposed limestone. Existing tree geometry/counts are unchanged.

Seven new assets under `/Game/SeaplaneVR/Environment/Finish_V1` and one production map
changed. The other 1080 existing Content packages are byte-identical to the dock-route
baseline. Nine material slots changed across 410 observed components; all other exposed
render/collision/instance fields match. No C++, physics, mass, input or flight changes.

## Review and verification

`before/`, `cycle-1/`, `cycle-2/`, `cycle-3/` retain the three water change/render/review
cycles. Cycle1 removed the square; cycle2 reduced the bright shallow tint; cycle3 adjusted
the underwater substrate. Cycle3 is saved. This independent depth-absorption approach
does not repeat the earlier backing material or backing-grid controls.

`ground-cycle-1/` retains the first ground review; that result is saved. `final/` contains
seven fresh Unreal MCP Game View captures after a full editor restart. Both changed
material graphs compiled through MaterialTools.recompile without an error. Fresh native
readback reports COMPLETE_EXPOSED_FIELDS, zero observation errors and no dirty packages.
`verification.json`, `component-diff.json` and `content-diff.json` record the scope.
These checks do not attest hidden native registration fields or headset behaviour.

MCP authoring corrections are retained in the request files: full object paths were
required for material references; a Python helper argument name conflicted with a
parameter name; CollisionProfileName is not a directly readable component property;
unary material input pins use the empty/default name. Each correction resumed the
already-created candidate without overwriting original assets. No shader compile failed.

Use the fixed `scripts/game/environment_*_finish_mcp.py` recipes through the official
ProgrammaticToolset. Inject their adjacent JSON as `PARAMETERS`; the author recipes create
new assets and expect the original slots, so do not blindly rerun on this saved checkpoint.
MCP calls remain serial. Prior native tests are retained; no unchanged C++ suite was rerun.

## Next visual work

1. Replace the regular cliff terraces with irregular limestone masses, fissures and
   ledges, starting with the beach/pier view. Use Blender assets and Unreal placement,
   preserving the usable departure corridor and reviewing collision where geometry moves.
2. Improve canopy crown variation and coverage, shrub/rock transitions and rim silhouettes.
   Ground colour alone is insufficient to produce the dense forest in the references.
3. Finish beach detail, shoreline stones, weathered pier, camp dressing and aircraft finish.
   Assess water motion, reflections, shore contact and sunlight in those player views.
4. Measure the finished moving scene on PSVR2 at native 90 Hz. The added material work has
   not been GPU-profiled in stereo. Refresh water diagnostic material scopes to include
   the new instances before rendered null-mode acceptance; old scoped receipts are stale.

The current package is stale. Full Sense journey, AAA user review and native 90 Hz remain
open. Island scale remains flexible; physical player/aircraft scale remains consistent.

![Current Unreal exterior](final/exterior.png)

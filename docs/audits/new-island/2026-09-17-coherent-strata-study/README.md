# Coherent strata — source41 working study

**Retain the weathered2 sculpt recipe as a working direction; no qualified source41
blend, FBX or native asset exists.** Source38 remains the saved local art base. The
589 bulky trees have already been replaced; all 822 improved plants remain intact.

## Visual result

Ten actual clay images were reviewed against original reference2 and compact reference6.
A shared cubic backing, fitted to 6,689 spatially balanced inner-wall samples, replaces
the incompatible existing treatments across04/05. There are49 unequal depositional beds,
shared curvature, varying shoulders/lean, local differential erosion and58 finite joints.
The broad blank panel and etched-wall mismatch are substantially reduced. This is a
more coherent starting point for layered limestone, not final AAA acceptance.

Remaining defects: several bands run too continuously; the mesh creates conspicuous
small facets and sawtooth ledge/joint edges; the upper, lower and adjacent-rock transitions
need integration. Trees are hidden only in these temporary clay views. The first40mm
wide view under-framed the reviewed wall, so before2/weathered2 add an oblique context
view and a24mm whole-lagoon view. All before/after pairs use matching cameras and light.

## Experiments and limits

- `study-v1.py` produced before/weathered. It applied the target field to internal caps
  as well as walls, moving some internal vertices9.742641m. Reject that implementation.
- `study.py` produced before2/weathered2. It refines inner-wall edges, restricts the
  field to inner-wall ancestry and omits shared internal caps for a temporary union view.
  Maximum wall movement is1.430620m/1.962789m; temporary meshes contain281,444/209,188
  vertices and230,352/418,340 faces. The five refinement rounds are not a proof that
  every edge meets the0.22m target. These are not closed individual sector assets.
- `resample.py` attempted layer-aligned tessellation in physical Y/Z. Initial selection
  had five degree-four boundary pinches; pruning revealed small disconnected components.
  Keeping the largest edge-connected component selects323,234 faces with an814-edge
  boundary, discarding components of12,6,2,1,1,1 faces. The proposal generated54,036 grid
  points and107,484 constraints, but failed exact boundary preservation (812 returned
  boundary edges versus814 expected). No cache was saved.
- Diagnosis found five proper crossings in the projected boundary and87 reversed
  projected source triangles. These are projection failures, not proof of3D source
  self-intersection. The current script stops before CDT on that condition. Executed
  pre-guard bytes and failed MCP results are archived in raw evidence.
- `chart-survey.py` checked the stored stable coordinates. Their boundary has no proper
  crossings and a minimum projected edge of0.076326m, but20,630 selected triangles have
  reversed orientation. This does not establish an injective chart; provenance aliases
  or existing deformation need investigation before using it for remeshing.

Each temporary study reopened unchanged38. Final source inspection matched all840
objects and822 plants. Blender11500 reopened clean canonical26 and closed. Engine owners
and8000/9876 listeners are empty. No Unreal session, native package mutation, startup
retry or launcher switch occurred. Canonical map, V35, canopy26, source38, seven unrelated
edits and both selectors are hash-exact. Earlier native/package checks are not rerun here.

## Next action

Build a closed, reproducible42 candidate from38 using the41 weathered2 wall-only recipe
as a provisional art improvement. Preserve original vertex identities and interpolate
reference/UV/parent data during bounded edge refinement. Exclude external-cap edges from
refinement, keep external caps exact and apply the same field to the common wall boundary.
Rebuild the shared cap with39's actual-perimeter method, adapting its collar to41's changed
height range. Save/reopen and check actual geometry, normals, roots and shared boundaries;
use the existing native correspondence/contact route before matched native visual review.
Do not postpone every native comparison until the sculpt is perfect; retain improvements
incrementally when they pass their actual technical and visual scope.

The clay's sawtooth defects remain open. If they require remeshing, use a verified surface
parameterization or controlled local topology; do not force folded physical coordinates
into CDT, loosen exact boundary checks, or assume a field named stable_chart is injective.
Native art review must judge whether41's layer rhythm and coarse forms remain convincing
with the real material and in context before propagation to the remaining cliffs. Keep
822 plants, the arch/shore/aircraft/jetty envelopes and the home island; full NI-AAA is active.


## Matched clay comparisons

Before, oblique context:

![Before](study-before2-context.png)

Working layered surface, oblique context:

![Weathered study](study-weathered2-context.png)

Working layered surface, close detail:

![Detail](study-weathered2-detail.png)

Working layered surface, lagoon context:

![Lagoon](study-weathered2-lagoon.png)

All ten viewed images, hashes and preservation evidence are in `manifest.json`.
`raw.zip` contains MCP inputs/results, failed proposals, diagnosis and clean closure.

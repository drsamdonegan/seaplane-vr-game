# Smoother beach and underwater sand

2026-09-19. NI-AAA remains ACTIVE. This pass improves the faceted shading along
the sand edge beside the jetty. It preserves the accepted cliffs, wooded rim,
WaterPolish02, beach layout, camp and floating jetty.

The native comparison shows a smoother sand edge in the camp and jetty views.
The actual shore still has a steep bank, and an isolated pale triangular patch
remains in the sunlit sand. The wider beach, water reflections, leaf-card quality
and close barrel facets remain polish work; this is not final AAA acceptance.

## Change and preservation

The shared terrain mesh used an 8-degree cliff normal clamp on sand and seabed
as well as rock. The revision uses angle-weighted sand/seabed corner normals
with a 35-degree maximum, confined to upward-facing sand/seabed faces. It
changes 13,778 corners by more than 0.1 degree. The exact configuration and
source process are in [AUTHORING](../../../../artifacts/islands/island_02/beach-polish-v001/AUTHORING.md).

- Every one of 2,985,174 native triangles and every UV matches the original.
- Native cliff and ground normals match exactly. Their material bindings stay fixed.
- Source save/reopen verifies all 6,447 other objects, including 1,162 plants.
- The complete 584-actor world differs only in one terrain mesh binding.
- Lighting, water, canopy instance custom data, LOD and velocity settings are exact.
- Mesh build/collision settings and bounds match; static route/depth probes pass.

The saved map is1398ed52c13075b857f70f06cbb7751453a4333ab4ad1dc64df4d120c15c08fe.
Fresh editor20752 reopened the world and assets exactly after editor21244 saved.
Reflection BuiltData remains148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
Both editors have native close receipts and completed LogExit. The close HTTP
disconnects happened after their exit requests; they were not retried. An early
fresh-session tool-list request failed before the server was listening; the
fresh list/describe succeeded after startup. No failed asset mutation occurred.

## Rendering cost

Four alternating 600-frame editor camp captures give GPU medians
11.6561/11.74325/11.6664/11.6854ms: paired candidate differences+0.08715/+0.019ms.
Median draw calls remain661. Both variants share the same triangles and materials.
These observations do not establish statistical equivalence or native90Hz VR.
GPU residency changed after the first phase for both variants; it is not a
candidate memory saving. Native camera readbacks and complete CSVs are retained.

## Delivery

Both existing local PSVR2 launchers now select the verified archive
**D:/SeaplaneVR-Builds/new-island-beach-polish-1/archive/Windows**.
Build/cook/archive checks and the post-run full-source recheck pass. Package
receipt SHA256:`83c2f4548658f83ecc1ffe6c31cd44a50c14d9cb6869ed5597d55c90fe00db1c`. The previous new-island-water-polish-1 archive and
all earlier working builds remain intact.

![Packaged beach and camp](packaged-camp_arrival.png)

![Packaged beach detail](packaged-beach_detail.png)

See [shore](packaged-shore_detail.png), [lagoon](packaged-beach_to_water.png),
[overhead](packaged-lagoon_overhead.png), [canopy](packaged-canopy_detail.png)
and [arch](packaged-arch_passage.png). Compare the matched editor
[original edge](baseline-detail.png) and [smoother edge](candidate-detail.png).
The [fresh reopened camp](reopened-camp.png) verifies the saved appearance.

The game exited0 after seven paired camera views and seven complete600-frame
CSVs. Native camera positions/directions and1600x900 resolution are verified.
Normal initial startup confirms one explorer, one independent aircraft and
boarding-ramp state0. Only the diagnostic spectator moved; this is not a played route.

| Packaged view | Median GPU | GPU p95 |
|---|---:|---:|
| camp arrival | 7.2058 ms | 7.5868 ms |
| beach detail | 6.1522 ms | 6.4931 ms |
| shore detail | 6.6868 ms | 6.7441 ms |
| beach to water | 11.3623 ms | 11.7954 ms |
| lagoon overhead | 11.3982 ms | 11.4647 ms |
| canopy detail | 11.1257 ms | 11.2394 ms |
| arch passage | 10.1827 ms | 10.2605 ms |

Monoscopic D3D11/SM5 on RTX3070; not a native90Hz or headset acceptance result.
265 protected files and all seven unrelated edits are byte-exact. Only the two
authorized launcher package selections changed. Build-generated log edits were
retained as evidence and restored to their original user bytes. All editor,
Blender, build and game owners are closed; no MCP listener remains.

[Saved manifest](saved-manifest.json), [fidelity](native-fidelity-review.json),
[metrics](packaged-metrics.json), [cook dependencies](island-cook-verification.json),
[source/archive recheck](package-reverified.json), [startup](packaged-startup-contract.json),
[preservation](preservation.json), [launcher selection](launcher-selection.json)
and [raw evidence](native-build-runtime-evidence.zip) retain the results.
The evidence manifest verifies every archived entry and copied image by SHA256.

Normal flown arrival, offshore landing, arch taxi, close berth, physical headset
review and final user visual approval remain open. Prior working archives remain.

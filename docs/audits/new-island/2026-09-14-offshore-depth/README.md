# Compact island — deeper offshore coast

The island remains about **260.37 × 258.01 m**, enclosing a cosy lagoon behind a natural
rock arch. This pass improves its offshore water transition by deepening the submerged
outer shelf. The lagoon floor, dry island, passage, aircraft/jetty scale and all 822 plant
placements remain unchanged. The full NI-AAA environment goal is still open.

## Actual Unreal comparison

| Before | Retained after fresh reopen |
|---|---|
| ![Visible shallow shelf boundary](island-before.png) | ![Deeper offshore transition](island-retained.png) |

The broad visible shelf and most of its bright outline recede below deeper water. Small
view-dependent bright lines still appear at some cliff edges. Coarse canopy shapes and
sharp foliage shadows, near-shore transitions, exterior geology, beach/jetty/camp detail
and integrated lighting remain substantial visual work.

![Natural arch entrance](entrance.png)
![Enclosed lagoon from the passage](lagoon-from-arch.png)

These actual game views are not a claim of matching the references at AAA quality.
The [six compact-island references](../../../reference/new-island-compact-arch-2026-09-13/README.md)
and [seven original references](../../../reference/new-island-2026-09-13/README.md) remain
the visual target; their dimensions are not literal scale requirements.

## Diagnosis and scope

Temporary native comparisons isolated the thin shelf fringe: disabling refraction or
zeroing foam left it visible; MSAA1 and opacity1 removed it. The broad shallow shelf colour
patch remained. Every diagnostic restored MSAA4, refraction2 and the original material.
The four NoFoam/Opaque assets are saved **unassigned diagnostics**, never accepted art.
This evidence concerns the current D3D11 forward renderer, not a universal MSAA diagnosis.

V8's global depth compression below 6.4 m also compressed the outer coast. A representative
toe was −8.632 m, with the bottom at −11.632 m. V25 uses the measured outer coastline to
restore offshore depth, returning the bottom to −50 m. It deepens 44,574 vertices while
preserving every XY coordinate, every vertex at or above −6.4 m, vertices within the
protected inner 85 m and the entire lagoon-floor mesh. Independent saved Blender review
checks all 18 closed solids, 1,351,828 triangles, 8,588 exact shared-boundary controls,
positive volumes, the full 16 × 8 m passage box, 19 depths and the jetty hinge.

The new optical atlas is derived from the V25 exported coordinates and pinned native
expectations. Water V5 changes exactly one existing texture reference in Water V4.
Every other represented graph node, connection, output, setting, shader expression and
material parameter remains exact. The original Water V1–V4 chain and package hashes are
checked. No shared wave, foam, refraction, lighting or physical-water setting changes.
Compilation succeeds; statistics remain 13 samplers and 2,862 pixel instructions.
These are static statistics, not measured GPU cost or PSVR2 approval.

Comparing the new atlas with its inherited V11 source also reveals differences beneath
dry terrain. The 85 m source-vertex protection is **not** an all-texel optical guarantee:
large submerged triangles can span that region. The exposed basin core and every route
sample inside the atlas remain numerically exact; out-of-atlas controls are excluded.
One coverage pixel differs. Exact measurements are in depth-v002/comparison.json.

## Native verification and remaining limits

- Native import has zero coordinate error across 18 meshes. `aaa04-coast-v25-check-1`,
  `save-1` and fresh `fresh-audit-2` pass: 105 terrain contacts (maximum error
  0.00046644 cm), 19 depths, 7 clear route sweeps, 16 jetty contacts and 822 plant/root
  controls (maximum error 0.00556636 cm). Native instance bounds and spatial queries pass.
- All 529 home actor records and 1,697 protected packages remain intact; 41 destination
  actors. An initial cold home capture was excluded for unfinished texture loading.
  The warmed [Water V5](home-water-v5.png) and temporary [Water V4](home-water-v4.png)
  comparison shows no visible home-water regression. The diagnostic restores V5 with
  no errors or dirty packages; a separate status query confirms it is inactive.
- `aaa04-coast-v25-motion-1` records 60 native PNGs and camera samples over 41.366 s.
  Frames 000/029/059 were reviewed offshore, inside the lagoon and at the barrel jetty.
  Restoration errors and dirty-package lists are empty; status and cancel report inactive.
  This is sparse monoscopic editor-camera evidence, not a piloted seaplane journey,
  smooth video, stereo, shimmer acceptance or a performance measurement.
- First native replacement applied the candidate bindings, then stopped at a missing
  compact-audit file. A source-array check remeasures the same nine retained arch contact
  segments without moving probes or changing tolerances; the complete checks then pass.
  Fresh audit 1 found an inherited, now-unassigned depth texture still compiling before
  dimension readback. Verification now finishes texture loading before the unchanged
  dimension/settings checks; fresh audit 2 passes. Failed receipts are retained.
- No C++ or Blueprint changes. Existing D3D11 debug-shader and collision/CPU-access warnings
  remain. No entirely clean engine log, cooked CPU-access or headset performance is claimed.
  The public launcher still points to the older package; current packaging and played
  review remain part of the open goal.

## Saved checkpoint and reproduction

- Map SHA256: `06228492149f979a86462e02fd55dab974677d1a8be6a1b9c0aea9484193e886`.
- Massing V25 source: `b756410f467748b1b5a05b5d808e20894da01af48c8399b4199b7dd1357d6839`.
- Canopy-v013 source: `54bbd1f9645efb5981e1d65a5b97f40466a77a21675040f76fbc4a58f3f3f3e8`.
- Depth-v002 PNG: `a74a4bfe0c77efdde661b9ebb11a25c03324b998bc8d722220ca45e025a7886f`.
- Water V5 graph: `03357dd0028b5abd3a899f0e15abfa0cb9f04c7470a9f3958d068f144e26915b`.

Production recipes are new_island_massing_v25.json, new_island_canopy_v13.json and
new_island_water_coast.json. Surface V6 and Lagoon V1 remain. The pipeline selects
previous V24/candidate V25. Source authoring/reprojection use Blender MCP; native preparation,
import, binding, verification, captures and saves use serial Unreal MCP.

`raw.zip` preserves the source/owner receipts, finite diagnostics, native import/save/fresh
audit/motion results, editor logs and final helper/config snapshots. Its manifest pins each
payload; archive-verification.json records ZIP CRC/hash checks. checkpoint-files.json pins
the actual saved source, native assets and scripts. Prior water/surface audit archives remain
required provenance; restore their native receipt paths as documented there on a clean machine.
Blender 16540 and Unreal 8008/24236 have exited; clean-source/close receipts and host exit
proofs are archived. V25/canopy-v013 use verified D-drive source junctions without changing
public project paths. Preserve both links and targets.

Rollback is commit **1867a1f1**, pairing V24/canopy-v012/SurfaceV6/WaterV4 with map SHA256
`10ba88f85d6ff5ba7ecb0ed9a5b26444250a6f237c2560659a45874833b3e3db`.
Restore the paired source-selection, canopy and water recipes with that map. Do not assign
the diagnostic materials or treat the older package as delivery of this new checkpoint.

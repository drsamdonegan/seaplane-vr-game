# Source57 native review: next working base; AAA art remains incomplete

Continues verified `ce035f6d`. Source38 inspected the actual saved57 scene and
generated current contacts and boundary expectations. Native25 imported, previewed
and checked57 in Unreal, captured fourteen matched views, then restored the full
canonical world. Source57 is selected as the next art working base. This is not
production promotion or final visual approval; canonical production remains V35/C26.

## Actual visual comparison

All fourteen new native images, three prior53 native images (context, foot, wide),
and the latest reference photo6 were actually inspected. New before views are
canonical V35/C26, not53. Compare against the explicitly labeled prior53 images
when evaluating the incremental change. Seven before/after camera positions and
targets match; six match the prior53 session. FOV was not independently measured.

| View | Canonical before | New57 | Previous53 |
|---|---|---|---|
| Bounded patch | [Before](before-patch-native.png) | [After](after-patch-native.png) | No matching prior camera |
| Wall context | [Before](before-context-native.png) | [After](after-context-native.png) | [Prior53](prior53-context-native.png) |
| Cliff foot | [Before](before-foot-native.png) | [After](after-foot-native.png) | [Prior53](prior53-foot-native.png) |
| Whole lagoon | [Before](before-wide-native.png) | [After](after-wide-native.png) | [Prior53](prior53-wide-native.png) |

The lower-wall scan relief gives more varied overlapping planes and recesses than53.
The improvement is localized and modest in the wide view. Close views still show
flat triangular/trapezoidal facets, long dark slit grooves and straight fractures.
Soft upper panels, an abrupt coarse right transition and waterline streaks remain.
The wider lagoon still needs a coherent geological treatment and finished shore,
lighting and motion. The references have richer, irregular weathered strata and
more convincing transitions between large and small forms. These defects remain open.

## Verified source and native correspondence

- Saved57 SHA `9c5be963590b3e14ea8b8943a01066e7a68c67cc16fb7b919de22aa0b32b4016`
  is unchanged. Source38 compared all840 objects,822 plants, the two actual mesh
  arrays and saved normals with their recorded source data.
- 801,186 imported LOD0 triangles and all declared coordinates exactly match source.
  The two chunks have980 exact, opposite-wound shared edges; the welded exterior
  is closed with no unmatched boundary edges. Their external added deformation
  remains zero; the documented geometry-conditioning approximation is below0.5mm.
- 673,502 declared smooth faces /2,020,506 corners match imported normals with
  maximum angular error0.383020464 degrees, below the existing1-degree threshold.
- 450 static first-hit contacts pass, maximum point error0.001817674cm. Coverage
  includes24 new-patch,24 waterline,24 lower-wall,12 right-transition and48 seam
  probes, plus318 distributed/focused contacts.
- All822 plant ground controls pass; all7 static landing/taxi/arch/turning sweeps
  remain clear;16 static jetty contacts pass. Editor water_valid=false, so this is
  not evidence of moving water, floating-jetty motion or played arrival.
- Home529 actors/1697 packages and destination41 actors are preserved.

The two meshes have236,362 more triangles than53 (about42% more). Performance was
not measured here. Unreal still reports high-triangle navigation export warnings;
these do not establish the final collision/navigation or VR performance budget.

## Failure diagnosis and corrected expectation

The initial source inspection helper assumed an older `config.sectors` field.
It stopped without modifying the scene. The corrected helper iterates the actual
saved manifest's mesh records and passed; both executions are preserved.

The first native CHECK stopped because one lower-wall probe expected sector05 but
hit sector06. The complete diagnostic reran all450 read-only queries and found
exactly that one actor discrepancy, with0.000385858cm point error. Independent
float64 segment intersection against all18 source meshes proved that05 and06
contain exactly the same three vertex positions with opposite winding at that
external cap. Both intersections have exactly equal parameters and hit points.
The source BVH had selected05 from a tie; Unreal selected06.

`contact-interface-proof.json` preserves the exact triangles, independent
intersections and all18 source hashes. One explicit expectation now permits those
two proven owners at the same checked surface; the other449 remain unique-actor
checks. No ray, source point, geometry or distance threshold changed. The original
contact set/export manifest, failed CHECK, full diagnostic and corrected CHECK are
retained. This is a correction to an invalid uniqueness assumption, not removal of
a failing query or relaxation of the position gate.

The original `candidate-status.json` is historical source-only status. The new
`native-decision.json` owns the current working-base selection.

## Restoration and remaining work

RESTORE verified the complete canonical world. All six trial packages were
SHA-archived under57/native-packages, checked for outside references, then removed
through Unreal. All2778 previously existing packages remained exact. Unreal19024
closed normally; final process/listener inspection and the log prove shutdown.
The close client reported ReadError as the server exited; it was not retried.
Blender19980 had already reopened canonical C26 and closed before Unreal started.

Map/V35/C26, the prior53 source, both launch selectors and seven unrelated tracked
edits remain exact. No C++ or Blueprint changes were made. No new package boot,
selector change, moving/performance/headset result or final user approval is claimed.
The existing package foreground-readiness question remains unanswered.

Next: fresh source39 should start from57 and candidate58 should address connected
geological masses across the visible lagoon-facing wall, particularly the abrupt
right transition, inherited long slit grooves and faceted lower-to-upper blend.
Reuse the proved conforming representation and external support separation instead
of repeating55/56 failures. Compare full context and water-level views, then use
fresh native26 for the selected revision. The full AAA goal remains active.

`manifest.json` hashes source/helpers, all17 archived viewed images and the reference,
native qualification/restoration, and raw MCP evidence. `raw.zip` preserves source38,
native25 and native operation receipts, including failures. Whitespace-only cleanup
preserves exact executed bytes when applicable. The scoped checkpoint is independently
verified against Git and its LFS objects before and after commit.

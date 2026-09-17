# Refined lower limestone: native61 review

Session began 17 September 2026; restoration and checkpoint completed 18 September
(Australia/Sydney). Continues source40 at commit
`e28c51742c5c72677bd51f7d7a24109369087859`. This is local progress in AAA-03;
the full NI-AAA environment goal remains active.

Source61 is selected as the next **working base**. Lower beds continue through the
previous 8–13 m shelf and read more consistently with the middle wall. The close view
still exposes regular quarter-metre facets and straight grooves. The coarse right
neighbour, unworked upper/left panels, vertical cuts, scan repetition, waterline streaks
and unfinished beach remain. The whole lagoon is substantially below reference quality.
This is not production promotion or user visual approval.

The user's tree replacement is complete: 589 bulky originals replaced, 233 improved
plants retained, 822 total. All 822 native instance and ground controls still pass.

## Actual visual comparison

All ten fresh native captures below, all five archived prior59 views, and compact
reference photo6 were actually viewed. Before is canonical V35/C26, not source59.
Recorded camera positions/targets match across all three sets. Native FOV was not
independently measured. No moving footage or runtime performance was measured here.

| View | Saved scene before | Source61 trial | Prior source59 |
|---|---|---|---|
| Context | [before](before-context-native.png) | [after](after-context-native.png) | [prior59](prior59-context-native.png) |
| Cliff foot | [before](before-foot-native.png) | [after](after-foot-native.png) | [prior59](prior59-foot-native.png) |
| Whole lagoon | [before](before-wide-native.png) | [after](after-wide-native.png) | [prior59](prior59-wide-native.png) |
| Right transition | [before](before-right-native.png) | [after](after-right-native.png) | [prior59](prior59-right-native.png) |
| Relief detail | [before](before-detail-native.png) | [after](after-detail-native.png) | [prior59](prior59-detail-native.png) |

The waterline repair has no visible spike or hole in these views. The wide improvement
is local and subtle. These stills do not establish final AAA quality, frame pacing,
headset behaviour, live floating-jetty motion, or a played arrival.

## Geometry and affected gameplay checks

- Source61 SHA256: `fdf32a561ac2ee5667ab65b4111edbd88e9c4ec5334c635c4b96cf83fdd0762a`.
  Parent59 remains exact at `eb6f0024130da0eb5326f9ad65365e8770a1aabdc308fd5462b406bf40b81965`.
- Native04: 462,050 triangles; native05: 543,138. Total 1,005,188, up 25.5% from59.
  Actual positions and triangles match the source exactly. All 1,050 shared edges
  match with opposite winding; the paired exterior has no unmatched or bad-winding edges.
- 877,504 declared smooth faces / 2,632,512 corners pass the existing 1-degree accuracy
  check. Maximum angular error is 0.382227230 degrees. Source normal limits stay unchanged.
- All 485 first-hit contacts pass, maximum point error 0.001180486 cm against the unchanged
  2 cm limit. Coverage: 317 distributed/focused, 24 refined lower, 12 waterline repair,
  24 broad wall, 24 waterline, 24 lower, 12 right, and 48 shared-boundary probes.
- All 822 plant controls, seven static route sweeps and 16 jetty contacts pass. Home
  529 actors / 1,697 packages and all 41 destination actors remain unchanged.
  Static editor jetty telemetry reports `water_valid=false`; live water and motion are
  not covered. Editor collision-triangle warnings are preserved, not suppressed.

### One boundary contact, investigated rather than ignored

CHECK1 failed because `lower61-SM_Island02_Sector_05-lower-0` hit actor06 instead of05.
The complete diagnostic found exactly one identity discrepancy; all 485 point errors
were below 0.001180486 cm. A fresh independent float64 intersection proof over all
18 source meshes found an identical unordered triangle in05 and06, with identical
first-hit parameter (0.5000105942911286) and point. Native inspection independently
found both exact float32-centimetre triangles in actual imported mesh arrays.

CHECK-interface-2 accepts only that proved05/06 pair on that unchanged ray. The other
484 owners remain unique. Original rays and export metadata are preserved alongside
the updated ownership annotation. No coordinates or tolerance changed; no prior59
precision exception was copied. Failed CHECK1, full diagnostic, source/native proofs
and successful CHECK2 are retained in the raw evidence.

## Saved state and next work

The preview changed only two mesh references and was never saved over the canonical
map. RESTORE verified the exact full canonical world. Six trial packages were copied,
SHA-verified, checked for external referencers and removed through Unreal. All 2,778
previous packages remain exact. Canonical map/V35/C26, parent59, both launch selectors
and seven unrelated tracked edits remain unchanged. Unreal8436 logged normal exit;
final engine/game owners and ports8000/9876 are empty. The close client received a
ReadError as the server exited; closure was verified and not retried.

Source41 should investigate whether the regular cell planes come from relief-field
interpolation or normal fans. Test continuous interpolation on the existing finer mesh
before adding triangles, retain sharp geological bedding, reject melted results, and
keep geometry, root, contact and normal gates unchanged. This is a proposed diagnosis,
not an established fix. The broader cliff, shore, water, beach, jetty, lighting, motion,
performance and current-package work remains outstanding.

`manifest.json` records source/helper/image hashes, decision, validation and restoration.
`raw.zip` preserves native27 transport, logs, failed and successful results, full world
observations and executed helper versions. Native61 trial packages are archived with
their SHA manifest under `artifacts/islands/island_02/cliff-cage-v061/native-packages`.

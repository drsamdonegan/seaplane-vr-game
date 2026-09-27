# Home canopy near-leaf family pilot — AAA188

The four-variant pilot preserved canopy fullness in the inspected native stills,
but did not improve total GPU time at the home lagoon camera. **Keep these prototypes
unassigned and pause expansion to the remaining 14 mature variants.** The delivered
softer cliff light and refreshed home environment remain in the H182 package.

## What changed in this trial

Fresh editor 1168 verified the previous H187 R2 prototype's saved metadata and full
render buffers. Blender 19724 then authored, saved, reopened, independently measured
and exported three more original tree shapes. Each retains all 35,885 authored leaf
components, original surviving vertex/corner attributes, bark/twigs and exact geometry
bounds. The operation reduces near leaf tessellation; it does not delete leaves or
replace different tree shapes with one common mesh.

| Original variant | Original near triangles | Candidate | Reduction | Surface samples |
|---|---:|---:|---:|---:|
| A01 | 258,427 | 235,714 | 8.79% | 1,703,849 |
| B04 | 258,427 | 213,882 | 17.24% | 2,442,405 |
| R05 | 258,427 | 233,676 | 9.58% | 1,809,703 |

Independent symmetric surface samples stay within 4 mm in source space, before
instance scaling. These are sampled bounds, not a continuous geometric proof.
Interpolated normals and UVs can change: the largest sampled normal differences are
87.81°, 102.75° and 86.54°. Median **per-component maximum** normal differences are
9.38°, 12.07° and 9.72°. No claim of identical shading is made.

The 18 family sources share authored component membership but differ in some triangle
diagonals/order. Matching by source polygon membership is essential; triangle ordinal
transfer would be incorrect. The initial A01 serialization failure left its original
source intact; the unsaved candidate was inspected and retained, then an explicit
recovery/retry produced the saved source. Both attempts are recorded.

## Native import and review

Editor 17304 imported three separate copies under `NearLeafFamily_V1Trial`. Every
oriented native triangle matches its export's positions, winding, UVs and normals
within documented import quantization. Bark/twig buffers and all three distant LOD
buffers remain exact. Materials, LOD thresholds, collision and original final bounds
remain exact.

Interchange's LOD0 import initially reset its imported bounds to the near mesh alone.
The original bounds included distant geometry. A read-only inspection and all-LOD
geometry proof explained the discrepancy; explicit extensions restored the exact
original bounds. This preserves culling/LOD behavior. The failed initial import and
recovery are retained, including `bounds-restoration.json`.

The temporary pilot covered 941 home plants in four original shape groups: H187's
canonical group plus A01/B04/R05. The other 14 mature groups, all small plants and
the second island were unchanged. Reviewed baseline/candidate index-1 pairs for all
three exposed leaf close-ups, home water and home aerial. The five pairs show
comparable fullness with local shading/shape differences and no conspicuous new gaps.
All six captured camera records per view agree exactly. This is bounded still review;
no continuous-motion or full-family visual acceptance is claimed.

## Measured result

One native mono-editor fixed-camera run: 600 frames each, original → pilot → original,
eight-second settling per phase, identical actual camera throughout. All settings and
original bindings restored successfully. Raw CSV bytes are retained.

| Metric | Bracketing original | Pilot |
|---|---:|---:|
| Median GPU time | 35.32225 ms | 35.35980 ms |
| Median RHI primitives, across passes | 11,284,246 | 11,284,246 |
| Median draw calls | 1,387 | 1,387 |

The pilot is 0.1063% slower, smaller than 0.1741% baseline drift. There is no measurable
total-GPU improvement here. Identical submitted primitive medians suggest the changed
near geometry may not be exercised at this camera; that is an inference to investigate,
not a proven LOD diagnosis. Do not extrapolate the source triangle reduction into
rendering gains, and do not extend all variants on this result.

**AAA189 correction:** the D3D11 primitive counter omits indirect draws, so its
unchanged value cannot support that possible LOD explanation. Actual HISM logs show
near and distant batches in the inner approach. Packaged material-event profiles
identify distant leaves and wood/root draws as much larger costs than near leaves.
See [AAA189 review](../home-foliage-lod-v001/REVIEW.md). The measured lack of total-GPU
gain still stands; the next target is a bounded distant branch geometry prototype.

## Preservation and next action

The original 625-actor production world was restored and reloaded. All three owned
processes (1168, 19724, 17304) are closed. Map, built data, package receipt, both launch
selectors, 21 original native tree assets, 18 original sources, parent source and
19 tracked/31 external unrelated files retain their hashes. Four saved prototypes
remain unassigned; H187 R2 has fresh-editor verification, while the three new saved
assets still require fresh-editor verification before promotion. Logs/receipts and
native buffers are archived with exact hashes. No new production package was made.

Next, establish actual submitted foliage LODs/passes along the costly approach, and
use a bounded close-view control to show when the pilot's reduced LOD0 is exercised.
Only resume family expansion if a relevant gain is demonstrated while retaining the
accepted canopy. Do not repeat rejected thinning, bounds, forced-LOD or shadow cuts.
Full AAA quality, actual played route and headset performance remain open.

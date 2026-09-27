# AAA184 — home tree deformation trials, not promoted

Production remains H182, with its softer reflected cliff light, refreshed home
island and corrected sky panorama. Both launchers still select
`new-island-sky-seam-1`. No map change or new playable package was retained.
Serial editor 14492 restored and reloaded the complete 625-actor world, then exited.

## New evidence

All 21 home canopy components have zero custom-data floats and empty custom-data
arrays. The twelve custom-data expressions in their six root materials have zero
defaults and no connected default inputs. The root-fitting offset is therefore
identity for these home instances. The second island has a different root-data
contract and must not receive the same optimization blindly.

`root-inspection.json` records 22 materials, custom-data expressions and actual
deformation code. `original-root-graphs.json` records the six original root graphs
and output connections for the next experiment. The existing breeze has horizontal
components bounded by 9 and 3 cm, hence length at most sqrt(90), or 9.487 cm.
All source material files remain identical to the H182 package-input snapshot.

## Trials and outcome

All measurements are mono editor GPU timings at the same home-water camera. Each
phase has 600 actual CSV frames, an 8-second warmup and matching start/end poses.
Baselines bracket each candidate. They are not packaged or headset measurements.

| Trial | Baseline ms | Candidate ms | Reduction | Decision |
|---|---:|---:|---:|---|
| Corrected 250 m WPO cutoff | 34.891 | 34.786 | 0.30% | Not retained |
| Corrected 150 m WPO cutoff | 34.808 | 34.562 | 0.71% | Not retained |
| Root displacement cap 10 cm | 34.852 | 30.334 | 12.97% | Rejected after aerial review |

Distance trials use six isolated `HomeWindDistance_V1` material copies, changing
only the always-evaluate-WPO flag. Near wind, geometry, placements, shadows and
surface graphs remain present. The small measured gain does not justify removing
distant animation. No cutoff is enabled in production.

The `HomeWindBounds_V1` copies instead retain the original always-evaluate flag,
surface/deformation graphs and unlimited wind distance; only the maximum displacement
cap changes from inherited 28–195 cm values to 10 cm. This gives a substantial timing
gain, but its aerial canopy looks lighter and less dense. The difference persists
in matched captures after six seconds of settling and reverses when originals are
restored. It is not accepted as an appearance-neutral optimization.

Installed UE5.8 source provides an explanation to investigate: in
`HierarchicalInstancedStaticMesh.cpp:1654–1695`, maximum WPO displacement contributes
to the sphere radius used for LOD and cull distances. Tightening the bounds therefore
also changes detail selection. The precise contribution of main-view LODs, shadow
LODs and visibility was not isolated; do not describe the 13% as a free improvement.
`decision.json` rejects promotion, and `SAVE_BOUNDS` is explicitly guarded by it.

## Diagnostic corrections

The first 250/150 m run changed component properties without rebuilding their
non-Nanite render proxies. Its near-zero differences do not prove active cutoffs
are ineffective. `StaticMeshComponent.cpp:2570–2583` calls a proxy setter whose base
implementation is empty in `PrimitiveSceneProxy.h:378`; `StaticMeshSceneProxy.cpp`
stores the cutoff at construction. The corrected run recreates the proxies after
each change. Original shadow flags are restored before any intervening frame.

An inherited profiling helper attempted `r.GPUStatsEnabled`, which this engine
reports as unavailable. The actual CSV timing control is `r.GPUCsvStatsEnabled`.
The unsupported setting was removed from the corrected trials. All 7,800 CSV rows
are retained, but the first run is recorded as an ineffective setup, not optimization
evidence. An initial read-only inspection used the wrong property spelling; the
installed header established `const_default_value`, and the same editor resumed.

## Visual review and preservation

Actually inspected: original/candidate water, beach and aerial image 2 in each set;
then both settled aerial image 2 captures. Close stills appeared consistent, while
the aerial comparison rejected the candidate. There is no moving-view or physical
headset acceptance, and no candidate runtime build was launched after rejection.
The twelve native material copies compiled without reported errors and were saved
as unassigned trial evidence. Original assets, world, launcher selections and
unrelated work are checked in `preservation.json`.

## Next action

Test a home-only identity-root specialization, starting with one inspected group.
Keep the original displacement caps, always-evaluate policy, LOD/cull settings,
surface outputs and full breeze. With zero root data, the existing root offset is
zero and its normal correction returns its `Original` input. Inspect the exact
connections before bypassing those unused calculations. Measure a bracketed trial
and compare close/aerial appearance before broadening or packaging it. Do not repeat
the completed cutoff/bounds experiments or ship the rejected tighter bounds.

The full AAA goal remains active. This pass contributes evidence and rejects a
visual regression; it does not claim a delivered performance improvement.

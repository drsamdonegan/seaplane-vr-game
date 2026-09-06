# Hull buoyancy implementation audit

The saved Unreal aircraft now derives buoyancy from the actual enclosed hull and floats.
Native geometry/force/impulse checks and all27 editor tests pass. **Takeoff, the complete
playable journey, AAA visuals, current packaging and actual PSVR2 acceptance remain open.**

Blender MCP38256 derives a separate compact boundary from unchanged source491bf412.
Derivation1 uses323 vertices/634 triangles but loses2.79% float volume, beyond the2%
approximation budget. Derivation2 increases float detail:447 vertices/882 triangles,
0.231% hull-volume error and1.180% float-volume error. It passes384 full-mesh comparisons:
maximum volume error0.01648m3, centre error7.43mm and buoyancy-moment error178.99Nm.
The original86-object source is reopened clean and preserved; its owned background
Blender process is then terminated. The two derivations remain2/3; no third was needed.

![Measured approximation](raw/gates/p3-hull-hydrostatics/geometry-validation.png)

The new standard-library kernel clips closed outward boundaries against the sampled
flat water surface, integrates displacement and centre, and applies one resultant about
the live COM. Old panel buoyancy is removed in geometry mode; the existing bounded
damping, planing and drag contributions remain. Game-thread snapshot creation verifies
topology and indices. Runtime is allocation-free with fixed512-vertex/1024-triangle capacity.
The [runtime contract](../../vr/HULL_BUOYANCY.md) describes ownership and limits.

| Verification | Result |
|---|---|
| Native vs independent clipping,384 poses | PASS; maximum recorded error2.576e-14 |
| Invalid topology/index controls | PASS |
| Editor build1 | PASS80.03s; existing SetBase deprecation warning |
| Focused FlightComponent1 | PASS1.620s; saved geometry still disabled at this point |
| Editor build2, native impulse assertion added | PASS6.85s |
| Focused FlightComponent2, saved geometry enabled | PASS1.614s; total enclosed volume5.796623216m3 |
| Real Chaos impulse, analytic unit cube | 0.04903749m/s measured vs0.04904711m/s start-force prediction;0.0196% difference |
| Broad editor/common suite,PID30436 | 27/27 PASS; zero test warnings/errors; native exit0; inputs unchanged |

Current compiled proof: `0261b7fbff2ba356d22f73c9275b93a52285f2fbecda035a7f4bc76e4b206ab3`.
The host clipping call including ctypes averages14.3–21.7microseconds across five batches.
This measures one calculation and does not establish full-game90Hz or headset performance.

Unreal MCP36664 PREFLIGHT/APPLY1 saves only three buoyancy properties on the shared
DataAsset: version, vertices and triangle indices. Fresh MCP14868 AUDIT1 reloads exact
values. All three complete worlds and other1080 Content packages remain unchanged.
Shared DataAsset changesc4df83fd to
`a313f14bda878eec99c31452d48a87bc33d737dbbf01ad13758929fd76ec3d9b`.
Editor1 closes by verified clean owned termination after normal close is ignored;
editor2 closes normally. No owned editor, Blender or test process remains.
The canonical [Content baseline](baseline.json) advances explicitly; the three map/world
baselines remain the tachometer audit. No Blueprints or visual assets were changed.

The earlier static powered study uses the pre-change production kernel and substitutes
full-detail geometric buoyancy only. All64 CSV rows completed, but JSON serialization
failed on a NumPy boolean. The exact executed script and producer failure are retained;
`result-recovered.json` was recovered from the CSV without repeating force evaluation.
Unconverged rows are marked and are not physical equilibria. Converged full-power rows
remain nose-down; geometry alone does not establish a successful takeoff. Quarter-power
rows suggest a different planing branch but provide no dynamic or pilot acceptance.

The subsequent read-only panel survey finds **all ten dynamic pressure/drag stations
approximately0.15m above the actual mesh bottom at the same XY**, matching the old source
datum shift. The v3 save has not changed those stations. Next: correct their body-datum
mapping through MCP, verify changed planing/powered pitch and an ordinary-input takeoff
procedure, then use the reserved flight attempt. Do not increase control limits or add
unsupported uniform elevator propwash to conceal the force-balance defect.

The flight campaign remains`p3-mass-flight`2/3. All7 selected rendered campaigns now read
UNVERIFIED against the changed source/data, retaining their historical passes/failures.
No flight attempt was run here. The earlier level-flight worksheet remains3 invocations;
all parked taxi, depth, water-art, foliage-detail and old startup/gangway caps remain.

[Payload manifest](payloads.json) retains raw measurements, native/MCP receipts, exact
executed source snapshots, save backup and inspected plot. Initial powered-probe compiler
inputs are recovered byte-for-byte fromG2bcf6512, separately from the new runtime source.
Rebuildable DLL/object/linker outputs and duplicated report web UI are omitted; their
hashes, compiler commands and sources remain. Six unrelated tracked changes are preserved.

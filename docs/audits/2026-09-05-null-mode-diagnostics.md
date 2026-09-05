# Null-mode diagnostic audit — 2026-09-05

The disabled control, water-hidden, vegetation-hidden, rock-unlit and flat-water modes
completed all three desktop shots. The physics mode completed a 900-frame functional
probe. The runtime and host accepted their diagnostic evidence; every manifest remains
`acceptance_eligible: false`. These runs do not pass the visual, performance, flight or
PSVR2 journey gates. The physics probe's busy-GPU timings are excluded from performance acceptance.

## Purpose and contract

Null modes remove one named contribution so a later comparison can investigate rendering
or simulation. They run transiently in a fresh game process on `L_Island`; they do not save
the changed world. The normal runtime default is disabled. Configuration selects exact
material/mesh paths and component/instance counts from the current level inventory.

| Mode | Required observable effect | Current configured scope | Capture status |
|---|---|---:|---|
| `disabled` | No component or water changes | 0 selected | Complete: 3 shots |
| `water_hidden` | Selected visible components become invisible | 3 components | Complete: 3 shots |
| `vegetation_hidden` | Selected HISM components become invisible | 32 components / 7,624 instances | Complete: 3 shots |
| `rock_unlit` | Exact rock slots use the preserved unlit clone | 16 components | Complete: 3 shots |
| `flat_water` | Exact water slot uses flat clone; flat provider and zero wave amplitude | 1 component | Complete: 3 shots |
| `physics_kinematic` | Aircraft body changes from simulating to non-simulating | 1 component | Complete: functional probe only |

Host acceptance requires native capture/log success, unchanged bound inputs, matching
run/config hashes, exact scope and before/after effects, zero out-of-scope changes,
complete frame output and stationary camera evidence. The camera guard allows at most
1 cm per-axis span across complete XYZ samples. Physics acknowledgement is deferred until
the aircraft BeginPlay hook and first-tick check; a late extra body invalidates proof.
Flat water supports the authored zero-centimetre sea plane only.

The runtime compares the observed primitive fields across the whole world and emits
individual snapshots for selected components. Disabled and unselected component
invariance therefore relies on that reviewed runtime comparator, with exact host count
checks; the host independently checks the emitted water snapshots. It does not reconstruct
all unselected component snapshots.

## Material and test evidence

The four diagnostic material assets were cloned, changed, compiled and explicitly saved
through Unreal MCP. Rock is unlit with Base Color routed to Emissive and instanced mesh
usage retained. Water has tangent-space normal `(0,0,1)` and disconnected world-position
offset. Scalar, vector, texture and base-property instance overrides were checked.
The four production source materials and map retained their hashes.
See [material authoring receipt](../../gates/null_materials.json).

A fresh editor process, PID 34168, reloaded the assets and confirmed unlit/instanced rock,
flat normal and disconnected displacement; all eight material hashes matched, and the
editor closed cleanly. This is a fresh readback, not a second authoring run.
See [reload result](../../gates/null_materials_reload.json) and
[MCP editor receipt](../../gates/mcp/p1a_null_material_reload_20260905/receipt.json).

Three C++ tests passed: `SeaplaneVR.Diagnostics.NullModes.ConfigContract`, `HashContract`
and `ScopeContract`. Their real engine results are preserved in the
[13-test checkpoint](2026-09-05-test-coverage-13/editor/report.json). The full checkpoint
has 12 product passes and one FlightSmoke failure; diagnostic tests do not resolve it.

The host negative-control run reported **134 checks passed** in the observed tool result.
There is no separately archived transcript for that run. Its frozen file hashes are:

- `null_modes.ps1`: `80e16dd1b60e3b9116a31a0af820657f40ba08cb92f32f3b746beb16576b402e`
- `null_modes_selftest.ps1`: `7c07943965676b7dc223a316c4bc842d2375490062c67954c1f4bc8d4688ec09`

The controls cover absent mode effects, unexpected component changes, incorrect material
slots/counts, invalid flat-water/provider samples, malformed schemas and mutated inputs.

## Actual captures

The first disabled attempt was rejected because `null_modes.ps1` changed during its run.
Its [failed acknowledgement](../../diagnostics/null-modes/capture-3f370e7ece7d4dfe8c344217ca990692/shot-8acca7996c164a0a85ecbb3150a1f694/acknowledgement.json)
is retained. No complete three-shot manifest was published for that attempt.

The completed [disabled control](../../diagnostics/null-modes/capture-6765e98d3f964396bd3329fe91706435/shots/_manifest.json)
finished at 01:18:59 UTC. Each shot records 161 component comparisons, zero selected
components and zero out-of-scope changes. The completed
[water-hidden run](../../diagnostics/null-modes/capture-98f0eb425b974d9cb173b087ed80ad6c/shots/_manifest.json)
finished at 01:23:01 UTC. Each shot records 3 applied components, 158 unselected comparisons
and zero out-of-scope changes.

The completed [vegetation-hidden run](../../diagnostics/null-modes/capture-00d5c2b56ac04c9fb7fb76d1cf5a7f0b/shots/_manifest.json)
finished at 01:26:58 UTC. Each shot records 32 applied components, 7,624 instances,
129 unselected comparisons and zero out-of-scope changes.

The completed [rock-unlit run](../../diagnostics/null-modes/capture-d698d976a9804e2caf92bcbb9624ec0a/shots/_manifest.json)
finished at 01:31:00 UTC. Each shot records 16 applied components, 145 unselected
comparisons and zero out-of-scope changes.

The completed [flat-water run](../../diagnostics/null-modes/capture-b0ff4058694e4e9eb5ef0f86d7f93692/shots/_manifest.json)
finished at 01:35:20 UTC. Each shot records one applied component, 160 unselected
comparisons and zero out-of-scope changes. Its three host receipts are `DIAGNOSTIC_COMPLETE`
with runtime `PASS`.

All five visual runs use UE 5.8.2, D3D11 SM5, 1920×1080, MSAA 4, fixed exposure and `-nohmd`.
Each selected PNG is frame 14 of 15. Content identity, capture settings, source hashes and
each camera sequence hash match between runs. The collector checked fifteen PNG hashes and
bound the manifests, configs, acknowledgements and logs by SHA-256.

| Mode / shot versus disabled | Mean absolute RGB difference (0–255) | Pixels with any channel difference >8 |
|---|---:|---:|
| Water-hidden / cove | 15.989 | 27.232% |
| Water-hidden / sea | 28.549 | 69.281% |
| Water-hidden / aerial | 46.904 | 75.140% |
| Vegetation-hidden / cove | 26.529 | 19.599% |
| Vegetation-hidden / sea | 18.519 | 21.584% |
| Vegetation-hidden / aerial | 0.049 | 0.042% |
| Rock-unlit / cove | 15.527 | 37.660% |
| Rock-unlit / sea | 5.175 | 10.609% |
| Rock-unlit / aerial | 6.004 | 21.123% |
| Flat-water / cove | 0.704 | 3.805% |
| Flat-water / sea | 0.431 | 0.029% |
| Flat-water / aerial | 1.642 | 2.713% |

These full-frame differences describe the images; they have no pass threshold. Separate
runtime processes may differ in time-dependent rendering and simulation. Without a repeated
disabled control or a region mask, perfect pixel isolation is unproven. No headset result
is supplied.

The lead agent's direct PNG inspection found the water-hidden cove exposes the seabed
gradient, and vegetation-hidden removes plants while retaining rocks and driftwood.
The rock-unlit cove loses directional rock shading as intended while water, vegetation
and aircraft remain rendered.
The flat-water cove retains its water surface with the ripples removed.
Inspection of the disabled sea/aerial frames found conspicuous trees floating outside or
above the island, pale water, a low-detail shore, faceted foam edges, and flat sand and
jetty surfaces. The island/cove shape is present, but **G-VISUAL remains below the requested
quality**. These observations are separate from diagnostic acknowledgement success and
the numerical image differences.

## Physics functional proof and timing exclusion

The [physics diagnostic summary](../../diagnostics/null-modes/perf-a7e269149d2f46e18ab9d8beda704838/perf/summary-20260905-113809521.json)
records 900 frames, with 300 warm-up frames dropped and 600 retained samples. The host
accepted a stationary camera with a maximum span of 0 cm. The
[runtime acknowledgement](../../diagnostics/null-modes/perf-a7e269149d2f46e18ab9d8beda704838/acknowledgement.json)
records the aircraft PhysicsBody changing `simulating_physics` from true to false,
one applied component, 172 unselected comparisons and zero out-of-scope changes.

The default launcher first [refused the run](../../gates/p1a1-null-physics-perf.log) at 24%
ambient GPU utilisation, above its 10% guard. The subsequent functional proof used an
explicit `-AllowBusyGpu` override and recorded 23% background utilisation. Its native
process exited 0, and its summary is `DIAGNOSTIC_COMPLETE`, `acceptance_eligible: false`.
**Its timing values must not count toward performance acceptance or a timing comparison.**
The probe uses emulated stereo, not a PSVR2 headset; stationary proof does not establish
a working flythrough or flight controls.

## Checkpoint provenance

The [machine-readable summary](2026-09-05-null-mode-diagnostics.json) pins all five visual
runs plus physics. The exact execution-time
[game_tunables.json](2026-09-05-null-mode-diagnostics/game_tunables.json) is archived with
Git text conversion disabled: 6,413 bytes, SHA-256
`0b9f04d0d41df9df68b00028ee1077664b0248b3fcd03695c19e3a4bb4e2dfe0`.
The copy and original matched before and after copying. These runs bind the earlier
level-inventory audit hash `8602ef6525a6c5f0871b894474e230ec1d2bfee6999c5974121ab93ea3854415`.
The lead agent subsequently obtained a passing level audit with unchanged map/content
and prepared to rebind its hash in current configuration. Such later metadata or source
edits make these retained bindings historical; they do not silently refresh them or
require relabelling the observed runs as current-source proof.

The [read-only collector](collect_null_mode_diagnostics.py) accepts explicit completed capture
IDs, with the disabled baseline first; it writes only under `docs/audits` and does not run
an engine or replace the host acceptance validator.

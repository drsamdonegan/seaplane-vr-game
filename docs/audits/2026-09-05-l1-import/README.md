# Recovered L1 aircraft import contract — 2026-09-05

Current status: recovered L1 assets pass native Unreal MCP verification and a byte-stable
fresh-editor no-op. The first import's naming failure is retained below. The current runtime
still selects its existing S21 assembly; visual Blueprint/runtime integration is next.

## Passing engine consequence

Cycle 2 `p1g-l1-import-r2`, PID 28244, recovered only the exact first-import packages.
All 28 meshes / 47,840 triangles, four materials, section roles, source local/assembled
bounds and five named UCX hulls (including all eight vertices each) passed before metadata
was saved. All 32 packages were then explicitly persisted with source provenance.
Fresh editor PID 27300 ran `p1g-l1-import-noop`: PASS, action `noop`, identical bytes for
all 32 packages. Both receipts preserve 300 actors, the original map/selection and zero
dirty packages. Both editors closed normally through Unreal MCP.

`engine-execution/manifest.json` binds the raw failure, passing receipts/readbacks and
logs plus every persisted package hash. The imported source includes the solid cockpit
UCX limitation; no traversal, animation, material appearance, draw-call or device gate is
passed by this check. The separate Journey visual Blueprint recipe is prepared but unrun.

## First engine cycle and exact recovery

MCP run `p1g-l1-import-r1`, editor PID 13520, UE 5.8.2, imported into an empty destination.
The failure `import produced no persisted package for AileronL` occurs because unbaked
Interchange uses connected FBX Geometry names (`AileronL_L1`), while runtime identities are
Model names (`AileronL`). `first-import-builder.json` preserves the original source hashes
and every saved package hash, SHA256
`e44cd680b65e7784d4465c3b3aa49dfc135175b0c26c210ecbbffa62ae5744c1`.
No package was stamped with current provenance. The map, actors and selection were untouched;
MCP inspection found no dirty packages, and the editor closed normally.

The corrected profile derives all 33 Geometry/Model links from the pinned binary directory,
retains the 28 exact asset names separately from canonical runtime identities, and agrees
with the installed Blender parser's independent OO-connection traversal. No source asset
was renamed or changed. The narrowly scoped recovery requires byte equality with all 32
packages in that exact failure receipt, the original empty destination and identical source
and Interchange-helper bytes. Modified, missing or unrelated partial imports are refused.
Full geometry, section, source and named UCX verification precedes any metadata save. This
does not waive a failed geometry/collision check or change its threshold.

An independent source review found no blocker in this order. Source hashes and, for recovery,
saved package hashes are checked again immediately before provenance saves.
The updated 33 host controls pass. `results-before-name-repair.json` retains the previous
26-control source result. Engine cycle 2 and fresh-editor verification subsequently passed.

The source is A commit `12234a1`, protected under
`docs/audits/2026-09-05-aircraft-recovery/`. Its recovered FBX is
`5f23a659f5fc6727c83fbb3a16496a31d657ae83c444fdc12d2b999d04d04db7`;
its sidecar is `011aa7e83e517a339b115c4902b1c77b87208e56a3f028b2f08bf6517a575ef0`.
Seven exact file pins include the saved/reopened signatures and the independent 157-check
FBX recovery report. This is a new recovered binary identity. It is never renamed L0 and
does not claim identity with the lost original FBX.

## Source-derived contract

`scripts/game/aircraft_import_profile.py` checks all protected bytes before deriving the
committed `aircraft_profiles/s21_l1_recovered.json`. It converts saved local vertices and
transforms from source centimetres to Unreal centimetres `(x,-y,z)` exactly once. All 45
identities, local/parent/world pivots, 28 render bounds, section material roles and 5 named
UCX owner-relative bounds/vertices come from saved source, independently compared against
FBX by the pinned recovery audit. All source rotations are zero and scales one; unsupported
transforms fail. The historical sidecar rounds origins to 0.0001 m, so its comparison allows
0.0051 cm while retaining full saved transform precision in the actual profile.

The render inventory is 47,840 triangles. CockpitWell and Seat each use Metal/Wood in two
sections; Panel uses Paint/Metal/Wood in three; the other 25 meshes have one section each.
Unreal may prune unused material slots. Verification reads each actual section's material
slot and compares used named roles, rather than assuming original slot indexes survive.
PropDisc remains a child of PropHub with local X = -10 cm and aircraft X = -105 cm.

All five UCX meshes are still eight-vertex primitive boxes. Their cooked bounds and vertex
set must match the independently derived helper geometry, not the render geometry. In
particular, UCX_Hull remains solid through the visible cockpit opening. Neither this import
nor its source profile proves capsule access or runtime box clearance.

## Implementation and focused controls

`import_s21_l1.py` reuses the established Interchange settings and collision/provenance
readback from `import_s21.py`, through a reusable module import. The only P0 change is its
final invocation guard; both normal `__main__` and MCP's `__seaplane_mcp_builder__` still run
P0 exactly once. Importing it as a helper does not start a second transaction.

L1 has a separate `/Game/SeaplaneVR/Aircraft/S21_L1` destination and evidence path. It refuses
an existing destination with changed/unbound metadata except the exact reviewed first-import
recovery above. A clean destination imports, proves all 28 package replacements, verifies
geometry before explicitly saving provenance, and verifies exact inventory,
local bounds, mesh triangle totals, section roles, collision counts/bounds/vertices, source
FBX identity and metadata. A current destination verifies without saving and requires
unchanged package bytes. No fallback primitives or acceptance thresholds were introduced.

The installed UE 5.8 editor source provides the readback APIs used here:
`UStaticMesh::GetNumTriangles` (`StaticMesh.h:2153`) and
`UStaticMeshEditorSubsystem::GetLODMaterialSlot` (`StaticMeshEditorSubsystem.h:466`). Both
are reflected UFUNCTIONs. Actual Python availability and imported results are still to be
checked in the integration run; unsupported behavior fails the transaction.

Host command, from the R/G checkout after applying the source changes:

```powershell
python docs/audits/2026-09-05-l1-import/check_import.py --asset-root ../seaplane-vr-assets-mcp
```

`results.json` binds source and reports 33 controls. They cover deterministic profile bytes,
protected FBX pin rejection, forged profile refusal, pivot/nonfinite errors, P0 invocation
preservation, and mocked positive plus negative engine readbacks. Missing sections,
misassigned material roles, dropped triangles, wrong local/UCX bounds or vertices, stale
metadata, wrong source paths and escaped helper assets are rejected.
The host staging command was also exercised against a temporary destination: exact byte
copies passed and a conflicting existing staged file was refused. A separate read-only
review by the aircraft source owner found no source/pivot/UCX contract error; actual
Interchange normalization remains unverified.

## Root integration through MCP

1. Integrate this source commit. Apply only `builders.patch` to the current main
   `Content/Python/seaplane_toolset/builders.py`; it adds the fixed `import_s21_l1` operation,
   its own source/input snapshot and aircraft evidence key. It preserves the existing
   foliage repair and journey-input branches. The patch was produced from a read of main,
   not by replacing its builder with R's older version. Check the patch context if main
   changed again. No builder file was edited in R or G by this task.
2. Stage the seven pinned recovered files under this checkout's fixed artifact folder.
   This is a byte-for-byte host copy; it neither authors nor reexports assets:

   ```powershell
   python scripts/game/aircraft_import_profile.py --asset-root ../seaplane-vr-assets-mcp --output scripts/game/aircraft_profiles/s21_l1_recovered.json --check --stage-root .
   ```

   The stage command refuses conflicting existing bytes. Files remain named recovered L1;
   no binaries are included in this source commit. The MCP builder's fixed-root receipt
   binds every staged input, profile, importer, helper, toolset and initialization script.
3. Root owns the engine window. Refresh/reconnect the Python toolset, or restart the editor
   for a clean integration lifetime. Use `list_toolsets` and `describe_toolset` to verify
   `seaplane_toolset.builders.SeaplaneBuilderTools.import_s21_l1` is actually discovered.
   Call `inspect_editor` first, resolve dirty packages, then invoke `import_s21_l1` with a
   fresh run ID. Its snapshot must retain the same map, world, actors, selection and empty
   dirty-package list. Calls must remain serial.
4. Inspect all receipt and builder checks. Restart/reopen the editor and call the same
   fixed L1 operation with another run ID. Require action `noop`, identical destination
   asset hashes across both lifetimes, exact section/triangle/UCX evidence, and no source
   hash changes. A partial import is not rebound automatically; inspect it before a
   separately reviewed repair/retry.
5. Inspect the assembled L1 at real metre scale through Unreal MCP. Source/profile origin
   data is available for assembly, but modifying runtime asset paths/anchors, collision
   clearance, stopped/turning prop visibility and boarding are a later integration change.
   Section triangle distribution, imported normal/tangent fidelity and visual quality
   require actual engine inspection. No product gate is promoted by this importer.

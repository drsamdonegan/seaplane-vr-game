# Fixed Python pilot source — unrun in Unreal

The recipe owns one new derivative of `SM_Veg_broadleaf_a_00`, with LOD0 cloned
from the current pinned native original and LOD1/2/3 from the three frozen FBXs.
It has no actor, scatter, collision-authoring or scene-placement operation. Originals
are not edited. Native import, save/reopen, materials, bounds, visual quality and
runtime performance have not been validated by this source-preparation task.

Use the **dedicated** native patch from commit2283ae0. Do not apply the earlier
shared-navigation-helper patch. Build/restart must precede the first preflight;
the dedicated class is `unreal.SeaplaneFoliagePilotAuditLibrary`. The recipe checks
its two source files against the dedicated candidate (allowing checkout newline
style), records their actual byte hashes and binds the current tests DLL's logical
and resolved paths. The fixed Binaries storage junction is supported; source payload
paths cannot escape their root. Root must retain the source-bound build receipt
and confirm that the restarted editor loaded that build.

## Files and boundaries

- `scripts/game/foliage_pilot_profile.py`: pure host contract. Pins frozen plan
  SHA8f6f37e54a2f49141164ec57b94a68dd667d16fb6ebd6ada723b19752ecb6150;
  selects only the first exact prototype; verifies seven geometry payloads and24
  original mesh/Blueprint/material package hashes. No configurable asset path.
- `scripts/game/import_foliage_pilot.py`: fixed MCP-invoked `PREFLIGHT`, `IMPORT`,
  `AUDIT`. Original-to-clone LOD0 corner/material streams, slot identities and
  section ranges/collision flags must remain identical after each lower import.
  It creates a fresh transient generic Interchange pipeline on clone-owned import
  data; recorded original pipelines remain unchanged. Lower imports explicitly
  preserve normals, disable generated lightmap UVs and require no auto reduction.
  The original and cloned BodySetup objects must be distinct; their observed shape
  representation is compared without authoring new collision.
- `scripts/game/verify_foliage_pilot.py`: host-native correspondence, reusing
  `verify_navigation_import.py`'s NAVRDB01 reader and triangle/corner comparator.
  The actual serialized centimetre arrays are adapted once to its metre input;
  positions/normals receive one Unreal Y reflection. FLGMAT01 material names are
  compared per oriented triangle, catching swaps that preserve aggregate counts.
- `scripts/game/foliage_pilot_selftest.py`: synthetic host fixtures derived from
  the actual serialized lower LODs, negative controls and static Python parsing.
  It supplies no Unreal API and never runs the engine recipe's main function.

The new `scripts/game/.gitattributes` stabilizes itself and these four new Python
files across Windows checkout. It changes no existing source rule.

## Root MCP registration seam

No toolset files were edited in A. Add three fixed reviewed wrappers to the existing
project toolset and run them serially through normal `call_tool` after discovery:

| Suggested registered operation | Fixed environment | Prior receipt |
|---|---|---|
| `preflight_foliage_pilot(run_id)` | `SEAPLANE_FOLIAGE_PILOT_MODE=PREFLIGHT` | none |
| `import_foliage_pilot(run_id, previous_run_id)` | `SEAPLANE_FOLIAGE_PILOT_MODE=IMPORT` | successful PREFLIGHT |
| `audit_foliage_pilot(run_id, previous_run_id)` | `SEAPLANE_FOLIAGE_PILOT_MODE=AUDIT` | successful IMPORT; different editor PID |

All three set `SEAPLANE_FOLIAGE_PILOT_RUN_ID`; the last two set
`SEAPLANE_FOLIAGE_PILOT_PREVIOUS_RUN_ID`. IDs are1–40 ASCII alphanumeric/underscore/
hyphen characters, leaving room for native record suffixes. Invoke only the reviewed
`import_foliage_pilot.py` entry point (`__seaplane_mcp_builder__`), with no code/path
argument. The recipe writes its immutable result to the fixed location
`G/gates/foliage-pilot/<run_id>/receipt.json`; the wrapper should load that result
and include it in its standard outer receipt. It does **not** consume the old generic
`SEAPLANE_WORLD_EVIDENCE` path. Register this exact result-path behavior explicitly.

Toolset input binding must include all four new scripts, current `import_s21.py`,
the frozen plan, dedicated native patch profile, dedicated native .h/.cpp, the
tests module build rules/current DLL, all seven selected geometry payloads and24
original packages. The recipe additionally binds the saved current map and loaded
material-parent package chain before mutation, then compares all protected bytes.
Its screen sizes come from the pinned plan JSON (`[1,.15,.05,.01]`), marked untested;
there are no cull/instance settings because this pilot never places HISM actors.
Any later change to those values needs a separately bound revised configuration.

Wrapper success validation must bind mode/run/prior-run/source hashes and require
`ok=true`, `acceptance_eligible=false`, unchanged protected inputs/scene and clean
final editor state. Expected statuses are `PREFLIGHT_ONLY`,
`NATIVE_COLLECTED_HOST_PENDING`, `FRESH_NATIVE_COLLECTED_HOST_PENDING`, respectively.
No status means host geometry correspondence or product acceptance. A raised error
still writes a FAIL receipt with partial destination-file hashes. Preserve partial
assets/receipts; there is no retry, deletion, overwrite or automatic recovery path.

## Required execution sequence after review/build

1. Register/refresh tools, restart on the reviewed build, inspect the clean editor.
   Preflight requires the derivative destination to be absent, including unregistered
   files. It reads the original and creates only a transient pipeline for API/settings
   validation. It requires Interchange FBX already enabled; no global CVar is changed.
2. IMPORT against that preflight receipt. It refuses stale source bindings or any
   existing derivative. Custom LOD import is synchronous, uses exact existing bound
   filenames and validates count, physical bounds, named slots and unchanged LOD0
   after each addition. Original/package/scene readback is repeated before success.
3. On the host, run the verifier below against the IMPORT receipt. It checks exact
   native file paths/hashes, staged identities, native source bindings, saved bytes,
   lower geometry/normals/colors and each triangle's material assignment. Preserve
   any failure; do not broaden the pilot or invoke an unchanged import again.
4. Close/reopen the editor and call AUDIT against the successful IMPORT receipt.
   Its saved package must have the same hash and it must run in a different PID.
   Run the host verifier on this fresh receipt too. Only these actual results can
   establish one saved prototype's native correspondence.

```powershell
python -B scripts/game/verify_foliage_pilot.py --receipt gates/foliage-pilot/<run_id>/receipt.json
```

The importer assigns the existing four named bark/leaf roles to derivative defaults,
reads the proposed LOD screens, derives minimal bounds extensions from the all-LOD
union and checks persisted native bounds. These behaviors remain untested. The
original107 navigation assets/helper, saved navigation world and other tree meshes
are unchanged by this preparation. No full-forest operation is exposed.

## Host checks actually run

From A (which intentionally retains older baseline engine helpers):

```powershell
python -B scripts/game/foliage_pilot_selftest.py --support-root C:/Users/User/Desktop/seaplane-vr-game
```

The support root supplies only the already-reviewed current navigation correspondence
helper and frozen source/protected-package inputs for read-only host validation.
No G file is written. In integrated G, omit `--support-root`. The source check report
is `python-host-controls.json`; it records exact script hashes and the synthetic
fixture limitation. Native patch application was checked only in a temporary A
filesystem fixture. C++ compilation and all real engine outcomes remain pending.

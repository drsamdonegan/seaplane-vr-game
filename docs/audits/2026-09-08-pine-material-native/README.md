# Repaired pine imported and saved in Unreal

The repaired Blender pine now exists as six saved, unassigned Unreal packages. Four source-aware
materials compile, the mesh retains four custom LODs, and fresh editor audits reproduce the
saved asset facts. All 333 production actor observations and all 1,205 earlier package bytes
are preserved. This prepares a replacement tree; it does not change the production forest or
pass the AAA visual gate.

## Visible result

The native Static Mesh Editor comparison shows the repaired tree without the rejected asset's
large flat branch triangles. Foliage is dark olive/green, with finer branch detail. The editor
uses its own preview lighting; the upper crown is cropped in these captures. These are genuine
Unreal captures, not island-lighting, full-crown, distance or headset acceptance images.

Repaired asset:

![Repaired pine in the Unreal Static Mesh Editor](pine-prepared-editor.png)

Rejected earlier asset, using the same editor preview:

![Earlier pine with broad branch patches](pine-old-editor.png)

The 256-pixel native thumbnails are also retained as `pine-prepared.png` and
`pine-old-rejected.png`. The [source checkpoint](../2026-09-07-pine-material-source/README.md)
contains matched Blender views and original material provenance.

## What was verified

| Check | Result and scope |
|---|---|
| Native packages | One sRGB 4096-square transmission mask, four compiled materials and one four-LOD static mesh in `PineMaterialParity_V1`; explicit saves, zero dirty packages |
| LOD triangles | 36,184 / 24,234 / 7,762 / 2,082; four distinct source roles, full-precision UVs, no automatic collision, Nanite disabled |
| Native correspondence | All four LODs pass triangle topology, multiplicity, winding and role checks. MeshDescription positions/UV0/UV1 and render positions/UV0 have zero measured error. Render-normal component error is at most 0.003937, below the existing 0.02 tolerance |
| Verifier controls | Four serialized-FBX positive fixtures and eight corrupted-data controls pass. Fixtures are explicitly simulated coordinates; actual native readbacks are checked separately |
| Fresh persistence | Editors 44084 and 43300 reproduce the first session's mesh/material/texture/reference facts; 333 actors preserved, zero dirty packages |
| Host preservation | 1,211 packages total: six new, all 1,205 earlier bytes unchanged. Production map remains `d4149cb770364d6d291dfbfb1181241fe66e822c96c2dba03bab0a011d6b254d`; six unrelated tracked modifications preserved |
| Production references | New mesh has no saved referencers; the other five assets reference only within this six-asset set |

Source material inputs restore separate live/dead bark mappings, UV1 trunk blending, object
projection, source reflectivity and foliage transmission. Unreal parameter blending and
Two Sided Foliage approximate Blender's BSDF composition. Render UV1, tangents, complete BSDF
equivalence, moving LOD selection, stereo appearance and GPU cost remain unverified.

## Failures and corrections retained

- Installed Epic source and a transient native preflight identified public pin aliases:
  raw `Input` is exposed as `None`, while texture coordinates use `UVs`. The builder checks
  single-input nodes before using the unnamed connection. All four materials then compile.
- The first fresh audit failed the mask-size/colour-space check. Its receipt omitted the
  actual failing values, so the exact transient dimensions are unknown. Saved registry tags
  report 4096x4096/sRGB. Epic's `Texture2D::GetSizeX` explicitly permits default texture
  dimensions during asynchronous compilation. The verifier now drains compilation before
  reading size and includes observed values in failures. A retry and another fresh editor
  both pass; no package was rewritten and no threshold was relaxed.
- A host close guard refused before acting because PowerShell reparsed an automatically
  converted JSON date with the wrong culture. `ConvertFrom-Json -DateKind String` preserves
  ISO time; exact executable/start-time verification then allowed normal closure.
- An earlier host discovery check read stale `$LASTEXITCODE` after a PowerShell script.
  Discovery itself had returned successfully. Subsequent calls use exceptions and receipts.

The user explicitly finished easy-start-1 testing. Its exact renderer38948/bootstrap10152
closed normally before root's NoHMD work. Root editors38320/44084/43300 also exited normally;
controls source/package and runtime C++ were not edited by this checkpoint.

## Next work and limits

1. Review this saved pine under island lighting at player/cockpit distances and inspect each
   LOD silhouette in an isolated preview. Preserve the accepted scene and matching cameras.
2. If that review passes, record the scope, exits and cap of a subsequent foliage work pass
   before placement. The repaired source and native evidence are prerequisites, not a reset
   of EF3/EF4/EF10, which remain parked at 3/3.
3. Review moving stereo cost before broad forest rollout. Continue cliff joins, shore/water
   contact, grass distance quality, pier and aircraft finishing. Combined packaging and the
   actual PSVR2 journey/native90 acceptance remain open.

The preparation profile now disables further imports/material construction and prohibits
production rollout. Read-only `prepare_pine_material_assets` / `AUDIT` remains available through
serial Unreal MCP after list/describe. There is no reason to repeat unchanged source authoring,
four-LOD readbacks or successful fresh audits.

`evidence.zip` and `index.json` retain raw native receipts/readbacks, world observations, host
controls, process exits, captures and executed helpers, including pre-fix helper bytes.
`native-correspondence.json` and `preservation.json` expose the principal checks directly.

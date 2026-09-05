# Full navigation import collection

`scripts/game/aggregate_navigation_import.py` is a host-only consumer of the fixed
107-asset profile. It does not import assets, invoke Unreal, edit receipts, or
promote a graphics/gameplay gate. Keep the importer, native module, source bundle
and MCP wrapper frozen while collecting the initial imports and the fresh-editor
audits. Current hash checks deliberately reject receipts made by superseded code.

Supply two explicit JSON lists, one for initial imports and one for fresh reopens.
Each list entry names the original recipe output, its host correspondence result,
and the enclosing MCP receipt. For example, the first initial entry is:

```json
[
  {
    "recipe": "gates/mcp/nav-first-3/builder.json",
    "correspondence": "gates/navigation_correspondence_nav-first-3.json",
    "mcp": "gates/mcp/nav-first-3/receipt.json"
  }
]
```

That example covers six assets only; complete each phase with the remaining
unique scopes of one to eight assets. Each phase must cover exactly all 107
profile names once. Initial rows require `created: true`, including the explicitly
recovered first asset. Reopen rows require `created: false`. Reopen operations must
start after every initial import completed, in PID/session identities absent from
the initial collection, with unchanged saved package hashes. The two phases may
use different batch boundaries.

The outer MCP and recipe status must both be
`SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING`. The existing host
verifier is rerun and must reproduce each complete
`PASS_SCOPED_IMPORT_CORRESPONDENCE` JSON exactly. A native operation alone cannot
satisfy the collection. The consumer verifies current profile/bundle source pins,
wrapper and recipe sources, compiled native DLL, packages and all native binaries.
The DLL's declared resolved path permits the configured offload junction while its
logical module path stays fixed. Receipt paths, bytes, run IDs and asset scopes
cannot be duplicated or shadowed; explicit receipt locations must match their
MCP envelope, so use the original files rather than renamed archive copies.

From the main project, with complete list files written beside the receipts:

```powershell
python scripts/game/aggregate_navigation_import.py --bundle artifacts/navigation/island-nav-900x30-runtime-v1 --profile scripts/game/navigation_profiles/island_nav_runtime_v1.json --imports gates/navigation-import-list.json --reopens gates/navigation-reopen-list.json --output gates/navigation-full-correspondence.json
```

An existing output is preserved. Success is
`PASS_FULL_107_ASSET_CORRESPONDENCE_AND_FRESH_REOPEN`, always with
`acceptance_eligible: false`. Output retains both inventories, each receipt's
PID/session/timestamps, per-asset package hashes, input receipt hashes, and the
current source/native bindings. Saved destination packages must also be exactly
the 107 named assets. All bound files are rehashed before returning.

Run `python scripts/game/aggregate_navigation_import_selftest.py` for focused
host collection-policy controls. Those synthetic controls test incomplete and
duplicate inventories, process freshness, timestamps and package continuity;
they are not evidence of an imported asset or a native runtime pass. Full live
aggregation still requires both complete actual receipt collections. Component
collision channels, level placement, rendering, flight, boarding and PSVR2
acceptance remain separate work.

Source-preparation validation: all 17 host policy controls passed. An additional
read-only partial-collection control used actual `nav-first-3` evidence: the
consumer validated its six assets, envelope, current hashes and recomputed
correspondence, then correctly refused the incomplete 107-asset phase. No full
collection pass is claimed by these controls.

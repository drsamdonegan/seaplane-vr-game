# P1.B current-world MCP checkpoint — before P1.C

**Historical checkpoint; visual regression. WORLD.build, repeat-build, LOD and navigation
acceptance remain UNVERIFIED.** No visual or gameplay gate is promoted by this archive.

This preserves the current-world work after three bounded import attempts and a saved-scene
collision repair, before the sky/material correction started in P1.C. The source bundle is
`island-6a94452fb58f8072`. The final shared-lighting map identity and the capture manifest agree:

`71cff45f5fc07c2ee2bcab250a79f7a0492b0c7ee82831d6260289ef93d39d6d`

The [archive manifest](archive-manifest.json) binds **67 raw evidence files, 11,396,948 bytes**:
MCP receipts/builders and response records, lighting publication, bundle manifest/checksums,
the capture manifest, six capture logs and exactly three PNGs. Every copied payload was read
back and SHA-256 verified. `.gitattributes` applies `* -text` so Git preserves those bytes.
The collector, this audit and the archive index are administrative files outside that payload
count. No FBX, uasset, umap or executable is duplicated here.

## What the evidence establishes

| Step | Retained result |
|---|---|
| [R1 import](gates/mcp/p1b-r1-build/receipt.json) | FAIL: sector bounds were 100× the expected centimetre envelope; maximum error 2,546,596.801 cm. |
| [R2 import](gates/mcp/p1b-r2-build/receipt.json) | FAIL: Unreal Transform construction could not convert a Quat into its Rotator parameter during foliage placement. |
| [R3 import](gates/mcp/p1b-r3-build/receipt.json) | FAIL: QueryOnly comparison rejected the readback string `QUERY_ONLY: 1>`. This receipt is not a clean-build pass. |
| [Saved-scene verification](gates/mcp/p1b-r3-saved-verification/receipt.json) | FAIL: generated tent retained QUERY_AND_PHYSICS collision. |
| [Bounded collision repair](gates/mcp/p1b-render-collision-repair/builder.json) | Operational PASS after changing 91 generated render actors, explicitly saving and reopening the map. The builder expressly leaves repeat-build acceptance UNVERIFIED. |
| [Shared-lighting restoration](gates/mcp/p1b-shared-lighting/builder.json) | Operational PASS/save at the map identity above, but its own sky readback identifies the wrong source actor. It does not establish correct sky geometry or visual quality. |
| [Three-shot capture](renders/game/_manifest.json) | Capture pipeline PASS, completed 2026-09-05 02:46:38 UTC. The archived images are a visual regression. |

All 20 archived MCP receipts carry `acceptance_eligible: false`. Their PASS values describe
individual operations and inspections. They must not be converted into WORLD.build or
G-VISUAL PASS. The archive verifies each of the 12 available builder hashes against its
receipt, and verifies the byte-identical lighting publication against the shared-lighting
builder and receipt.

The repair's expected and observed inventories agree at **138 generated actors**:

| Tag | Count | Reopened collision/render readback |
|---|---:|---|
| `gen:colq` | 44 | QUERY_ONLY; hidden; main pass disabled |
| `gen:colv` | 3 | QUERY_AND_PHYSICS; hidden; main pass disabled |
| `gen:sector` | 22 | NO_COLLISION; visible; main pass enabled |
| `gen:prop` | 26 | NO_COLLISION; visible; main pass enabled |
| `gen:sea` | 2 | NO_COLLISION; visible; main pass enabled |
| `gen:veg` | 41 | NO_COLLISION; visible; main pass enabled |

The 41 HISM batches contain **20,271 instances**. The first two rows account for the 47
collision actors; the last four account for the 91 repaired render actors. These are saved
scene inventory/profile observations, not tests of traversal, boarding clearance, navigation
or performance. No fresh repeat build, sector LOD readback or navigation proof is archived.

## Visual inspection and the sky defect

The three preserved PNGs were independently opened for this audit:

- [Cove](renders/game/ue01-cove-from-water.png): black sky, strongly glossy brown cliff faces,
  dark shadow bands, coarse foliage shapes and pale blue water. The red aircraft is visible,
  but the limestone/turquoise-water reference quality is not achieved.
- [Island from sea](renders/game/ue02-island-from-sea.png): the island/lagoon massing exists,
  but foliage reads largely brown, the background is flat blue and the water extent is visibly
  rectangular. This is unsuitable as a finished visual presentation.
- [Aerial into cove](renders/game/ue03-aerial-into-cove.png): pale water, angular shoreline
  transitions and glossy brown rock with simple scattered green shapes; near-field detail
  remains below the reference style.

The shared-lighting builder records `label_before: A_Island_Sectors_SM_Island_Arch`,
`label_after: SkyDome`, scale `[1,1,1]`, and the sky material on that actor. It also records
the old `ENV_SkyDome` as hidden. This directly corroborates selection of island arch geometry
as the sky dome. Root traced that selection to the builder's `choose(allActors)` fallback;
the archive task did not execute or modify that builder. Root began a separate P1.C repair.
That diagnosis does not by itself explain or resolve all rock, foliage and water defects.

Captures used 1920×1080, MSAA 4, manual exposure, no HMD, 90 warm-up frames and frame 14 of
15 captured frames per shot. Shared-lighting records EV100 13.5 and the canonical sun bearing
92°/elevation 62°. Operational setting readback does not imply that the image is acceptable.
No pixel metric is used here to overturn the visible regression.

This snapshot remains historical after later map, material, lighting or source changes.
Use its archived manifest and PNG hashes for comparison; do not rebind it to a repaired scene
or treat a later mutable gate file as part of this checkpoint. The game's high-quality
environment and packaged PSVR2 shore → board → fly → return journey remain incomplete.

Archive-only work: no engine/MCP calls, source/content edits, rebuilds or test executions.

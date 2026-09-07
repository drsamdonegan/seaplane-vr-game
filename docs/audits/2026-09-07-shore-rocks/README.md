# EF11 — shore rock preparation, native review pending

The environment remains below the user’s AAA target. This item prepares a source-faithful
coastal ledge and closed boulder for natural beach clusters. It does not yet change the
production scene or pass a visual gate. Rock visual cycles used: **0/3**.

## Sources and authoring

- [Coast Rocks 05](https://polyhaven.com/a/coast_rocks_05), Rob Tuytel, CC0.
- [Boulder 01](https://polyhaven.com/a/boulder_01), Rico Cilliers, CC0.
- [Publisher license](https://polyhaven.com/license). Complete 4K Blender source, declared
  dependencies and publisher DirectX normal EXRs were downloaded against API byte lengths
  and MD5, then recorded with SHA-256 in each source provenance manifest.

Blender MCP process44076 inspected source topology/material graphs with file scripts disabled.
The ledge is an open scan, about3.04×2.82×1m; the boulder is closed, about1.27×1.83×1m.
The authoring script preserves source UVs/material roles and derives four distance levels:

| Asset | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Coastal ledge |32798|12540|4050|1156|
| Boulder |33060|11900|3636|924|

Both `.blend` derivatives were explicitly saved, reopened through MCP and verified against
export manifests.529 unique open-edge vertices across the ledge’s four LODs are retained for
native ground burial checks. The boulder has no open edges. Blender exited after verification.

Independent binary FBX reads match triangle counts, one UV channel, material role, source
bounds within0.000008cm and centimetre units. A first overly strict unit comparison expected
1±1e-8; Blender’s float32 `.01` exports0.9999999776482582cm, so the corrected check uses1e-6.
Normals oppose the geometric face normal on small areas:0.0334% of ledge LOD0 and0.00931%
of boulder LOD0; all LOD counts/area fractions are retained in `normal-diagnostic.json`.
This is an unresolved shading diagnostic, not evidence of globally reversed winding or a
passed material/render gate. Close native review is required before accepting the assets.

## Native work and ownership

A fixed `shore_rocks` MCP wrapper/helper is prepared for INSPECT, SURVEY, IMPORT, PREVIEW,
CLEARANCE, SAVE, AUDIT and RESTORE. It requires a clean production editor, verifies source
hashes, preserves existing observed actors, imports only its destination, compiles/saves
materials, imports explicit LODs, and checks added collision separately from the existing route.
Those native operations remain **unexecuted** at this checkpoint.

Owned editor45208 started08:32:42UTC but stalled after loading TurnkeySupport, before any
MCP connection. Discovery was refused while startup was incomplete. The concurrent controls
task was building its separate playtest checkout and retained its test/cook/GPU slot; the
old packaged game was also running. No cause of the startup stall is proved. CloseMainWindow
returned false; the untouched owned editor was terminated and exit-verified. No asset or
map mutation occurred. The launcher now has an optional `-NoHmd` switch for scene-only
review, leaving its existing default unchanged. Its PowerShell syntax parses; native launch
with the option remains to be checked.

Audio revisions7ac22894 and d9d902b7 belong to the separate audio task. Existing six unrelated
tracked worktree changes are preserved. Full PSVR2/Sense journey, current package, native90Hz,
seven-row visual acceptance and user headset review remain open.

## Next operation

After controls releases the native slot: launch the production map with `-NoHmd`, discover
and describe MCP tools, run INSPECT/SURVEY, pin that complete world observation, import the
ten native packages, then place a small supported cluster set outside dock/departure bounds.
Enable Game View and retain held-camera beach/pier/exterior/aerial plus close shore views.
Save only visible improvement; run native positive rock and additions-only route controls,
then close/reopen and verify full world/asset persistence. This independently defined rock
solution has at most three change/render/review cycles. EF10 and older parked caps stay closed.
Low vegetation remains the next related finishing item; Grass Medium02 is only a researched
candidate so far, not an authored/imported asset.

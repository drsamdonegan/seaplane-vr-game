# EF11 — scanned shore clusters saved and fresh-verified

The environment remains below the user’s AAA target. Fifteen scanned rocks now form three
uneven beach/tree clusters and two foreground accents. The native close view improves
surface detail and breaks up the bare beach. Rock visual cycles used: **1/3**; accepted as
a partial scene improvement, with fresh-editor persistence subsequently verified.

![Native shoreline close view](native-1/shore-close.png)

Fresh NoHMD editor31492 passed `shore_rocks AUDIT` before the EF12 grass import: all328
observed actors and both native rock asset inventories agree with the saved checkpoint,
zero dirty packages, all1191 Content bytes and six unrelated tracked files unchanged.
`fresh-1` retains the exact receipt/world/profile/process and host verification. That same
editor subsequently saved five grass groups as recorded in the groundcover audit, then
closed normally at19:57:09Sydney. Shoreline persistence is complete; full visual/VR gates are not.

## Native result — 2026-09-07, 19:24 Sydney

After the controls task released the slot, NoHMD editor23444 opened successfully. Serialized
MCP discovery/description, INSPECT, IMPORT, PREVIEW, CLEARANCE and SAVE all passed. Ten native
packages contain the two four-LOD meshes, two compiled materials and six textures. Fifteen
rock actors were placed against the actual query ground; all529 unique open scan-edge
samples per ledge instance are buried at least5cm. Full observations preserve all313 prior
actors, including the existing ground, pier, aircraft, lighting and vegetation.

Five held-camera Game View images were inspected: beach, pier, aerial, exterior and shore
close. Rocks show useful scanned relief and contact with the sand, without an obvious open
scan edge in the reviewed pixels. Their shaded faces are quite dark; material equivalence,
moving stereo/LOD appearance and performance remain unaccepted. The broader scene still
shows repetitive terraced cliffs, coarse/pale foliage, a flat pier approach and placeholder
aircraft. These images do not pass the full visual gate.

Both native positive rock collision queries hit, and additions-only dock/departure sweeps
remain clear. Those checks cover the new rocks, not the complete flight journey. Explicit
map save passed with no dirty packages. Camera and Game View were restored; editor23444
closed normally and exit was verified at19:24:35Sydney. The slot was returned immediately
for the waiting controls package. Fresh reopen is deliberately deferred until that cook ends.

The saved map SHA-256 is `13ee9c838c95509eacf9536f01721b322d02662833b5e71f93a8ce684f94f3f1`.
Of1191 native packages, ten are new, the map changed, and all1180 others match the source
checkpoint. Six unrelated tracked files retain their exact hashes. `native-1/content-delta.json`
records the comparison; `native-1/native-evidence.zip` preserves36 exact raw MCP, capture,
source and process payloads, verified against disk. The pinned baseline and saved world
observations are beside it and referenced by the production placement profile.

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
INSPECT, IMPORT, PREVIEW, CLEARANCE and SAVE have now executed as recorded above. Fresh AUDIT
is the next operation. The paragraphs below retain the earlier startup failure as history.

Owned editor45208 started08:32:42UTC but stalled after loading TurnkeySupport, before any
MCP connection. Discovery was refused while startup was incomplete. The concurrent controls
task was building its separate playtest checkout and retained its test/cook/GPU slot; the
old packaged game was also running. No cause of the startup stall is proved. CloseMainWindow
returned false; the untouched owned editor was terminated and exit-verified. No asset or
map mutation occurred. The launcher now has an optional `-NoHmd` switch for scene-only
review, leaving its existing default unchanged. Its PowerShell syntax parses; native launch
with the option subsequently succeeded in editor23444.

Audio revisions7ac22894 and d9d902b7 belong to the separate audio task. Existing six unrelated
tracked worktree changes are preserved. Full PSVR2/Sense journey, current package, native90Hz,
seven-row visual acceptance and user headset review remain open.

## Next operation

The shore fresh audit is done. Follow the groundcover audit for fresh verification of the
new333-actor world; the earlier328-actor shore observation remains its protected baseline.
Do not rerun shore import/placement or compare the larger world directly to the earlier
world without accounting for the five grass groups. EF10 and older parked caps stay closed.
Full visual, PSVR2/Sense, native90Hz and current environment package gates remain open.

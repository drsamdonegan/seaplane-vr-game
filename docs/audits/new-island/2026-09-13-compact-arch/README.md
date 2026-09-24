# Compact island and natural arch — NI-D08

The user's six later references require a smaller island, a cosy enclosed lagoon and a
natural rock arch as the sea entrance. They supersede the original broad open horseshoe.
The destination remains in the same world location; land offshore and taxi through the
rock passage to the original full-size floating jetty.

## Source checkpoint

V7 is a versioned Blender source, authored and inspected through Blender MCP. Its dry
footprint measures260.3685x253.9766m, compared with the previous approximately800m footprint.
The terrain is32% of its prior horizontal dimensions, scaled about the shore hinge at
local[0,237]m. Heights above2.4m use42%; lower shore and underwater heights are retained.
The highest point is79.3m. Actual aircraft dimensions remain8.24x10.5x3.68m.

The added arch closes the old sea gap with substantial rock shoulders and a real roof.
An asymmetric Boolean passage cuts through the rock from sea to lagoon. The opening is
nominally28mwide/22mhigh. Actual source probes at8mheight measure25.7–27.0m between its
sides; three centre roof probes measure20.9–22.0m. These samples are not a minimum-clearance
proof for the full volume; native volume sweeps provide the complementary collision check.
V6 is retained as the earlier smooth-arch shape probe. It was never imported.

V7 source: `artifacts/islands/island_02/massing-v007/DriftwoodCove_Massing.blend`, SHA256
`17c7613e9e135454d7c24a13c0d43324f20b3f6ac072958e6c57fef88a05d867`.
18manifold meshes,1162608triangles. `compact-audit.json` proves15clear passage rays,
9positive roof/side probes,19depth controls,464joined shoulder coordinates and the exact
declared transform of all17retained terrain arrays. Shore support remainsZ0.910503m.
Seven source previews were rendered; whole-island, offshore and entrance were inspected.
They are composition evidence; real Unreal appearance is required for art judgments.

## Native progression

Editor16524 started after the clean Blender2868 source was inspected and its host exit
verified. Fresh read-only survey retained V5 map SHA
`1590caecfcbcaacc2cdf0631816d36e08926643af08a0ee0c068436f477dc7b7`.
`aaa02-compact-v7-import-1` imported all18V7 meshes with zero source-coordinate error and
preserved529home actor records and1697non-map package hashes.
`aaa02-compact-v7-replace-1` retained all17old terrain actor identities and the jetty, and
added only the declared arch.105cliff/arch contacts matched within0.002679cm;19depth samples
passed. `aaa02-compact-v7-save-1` also passed seven conservative volume sweeps: external
landing, three taxi segments,16x10x8m arch passage in each direction and a60x60x8m clear
turning volume inside the lagoon. These are static collision results, not a played turn.
The original16jetty contacts pass. Shore hinge gap10.9496cm; closest barrel bottom now
649.09cm above seabed. Jetty dimensions and actor anchor are unchanged.

Surface V2 and Lagoon V1 were retained by material role:34rock/ground and35sand/seabed
bindings. Explicit combined save passed with map SHA256
`2e59fcec7e885e1525812aa5e46e6a2eceee8096870aa7d7b526fe66390283a9`.
Actual whole-island, overhead, entrance, inner-wall and jetty images were inspected.
The closer whole-island camera was retained after the first framing was too distant.
The lagoon is enclosed; the new arch is a continuous rock passage. Bare ridge, uniform
beach strip, dark centre/abrupt colour boundaries and close rock repetition remain visible.
Editor16524 then clean closed with host exit verified. Fresh editor20296 passed
`aaa02-compact-v7-fresh-audit-1` with the same map hash,69material overrides and all geometry,
clearance, jetty and home-preservation checks. It then clean closed with host exit verified.

`evidence.zip` contains107files,33780416bytes. SHA256
`ac1a753a3435177611f0b1c8ee239ea192727cacb3f828ccf3736b75683533a7`.
All archive members were read back and hash-verified against its embedded file manifest.

Receipts live under `D:/SeaplaneVR-Authoring/new-island/`, with native art operations in
`art-native/aaa02-compact-v7-*`. The canonical live status is GAME-STATE.

## Remaining art work

The compact shape and route are an intermediate AAA stage. The wooded rim must be
reprojected onto this source; the old2182plant source remains parked and was never placed.
Beach variation, close rock/arch weathering, shoreline detail, jetty finish, moving visual
review, measured performance and a verified current package remain in the active goal.
No final AAA or headset approval is claimed by these source/static checks.

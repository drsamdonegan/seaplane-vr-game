# Arch water diagnosis

The sharp side edges in the saved arch view were previously labelled a lagoon/outer-water
seam (N67-V5). Fresh controls do not support that attribution. A plain opaque material on
the same sea plane preserves those side outlines: they follow the near cliff silhouette
and its intersection with the sea. Removing shadows eliminates the broad dark band across
the lagoon; that band is the arch shadow. Do not add a spatial water blend to hide these
features on the basis of the previous still alone.

This is a corrected diagnosis, not a water-art completion or a retained visual improvement.
Underwater cliff faces still look abrupt and stretched, shadow shapes are conspicuous, and
the lagoon needs further reference-led water/shore/light integration and moving review.
The side silhouettes should be improved through the continuing cliff form/contact work.

## Actual Unreal controls reviewed

All nine 1280 x 900 images were opened and inspected. Same canonical V35/C26 world,
camera, exposure and renderer; only the named control changes. Animated water phase is
not locked between images, so these are visual comparisons rather than pixel identity.

| Image | Observation |
|---|---|
| [Baseline arch](baseline.png) | Reproduces the previous sharp side outlines and dark cross-lagoon band. |
| [Refraction disabled](no-refraction.png) | Side outline remains; no useful visible change from this CVar control. |
| [Water hidden](no-water.png) | Underwater cliff and bed geometry remain visible, including abrupt side profiles. |
| [Older water optics](original-optics.png) | Blue/teal colour changes, but the side outline remains. |
| [Water hidden, aerial](no-water-aerial.png) | Reveals the underlying enclosed bed and submerged cliff geometry. |
| [Baseline aerial](baseline-aerial.png) | Current island relationship and unaltered tree population. |
| [Shadows disabled](no-shadows.png) | Broad dark arch band disappears; side outlines remain. |
| [Reflection CVar disabled](no-reflection.png) | No useful visible change. Does not establish absence of forward reflections. |
| [Opaque plain sea](flat-water.png) | Same side outlines and arch shadow on a plain continuous sea surface. |

The current water component is GEN_Sea, a single 20 km plane at Z=0. It uses the saved
ShorelineCoveDepth_V1 material. The read-only census also records the hidden legacy sea
and two deep-ocean backing planes. Graphs for the current water and three terrain material
parents are archived. Original and current optical variants share the side-outline issue;
there is no evidence here justifying replacement of the existing bathymetry or home shader.

Reinspected the user's sixth compact-arch reference for close water/shore relationships.
The reference is not to scale. No reference image was used as a runtime texture.

## Preservation and execution

Sole Unreal owner 23328, official serial loopback MCP. Fresh inspection matched the entire
canonical 570-actor world. Every temporary capture restored the complete observed world,
all saved package hashes, material/visibility/CVar settings and camera. No assets were
created, no map was saved, no C++ or Blueprint changed. All 822 approved plants remain.

The configured MCP connector was unavailable during startup. The existing official MCP
client then connected successfully; toolsets were listed and NewIslandTools described
before inspection. No parallel editor calls. CLOSE lost its client transport during
intentional shutdown; its authoritative receipt and LogExit confirm clean closure, and
the final process/listener inventory is empty. No retry or live callback remains.

Map SHA256: cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1.
Canonical C26/V35, saved sources63/67, launchers and seven unrelated edits are checked in
protected-final.json. The inherited D3D11 debug-view shader warning is not a new water
compile failure; no material graph was compiled or changed by this study.

## Next work

Resume source46/source69: make the limestone angular and reduce geometry cost, comparing
against the actual native67 study. Source67 is the retained construction study and source63
the native-qualified rollback; production remains V35/C26. Resolve full trunk-base support
as terrain develops. Do not repeat completed tree replacement, these unchanged water
controls, or the failed unchanged root-placement search. Full NI-AAA remains active, with
water/shore, beach/jetty, lighting, motion, performance and a current playable package open.

Source helper: artifacts/islands/island_02/water-arch-v001/native-pilot.py.
Raw serial requests, results, inspected graphs, snapshots and shutdown log are in raw.zip;
manifest.json pins its members and the reviewed images. The scoped Git handoff receipt is
gates/mcp/aaa04-arch-water-native-1/checkpoint-head-verified.json.

# Cockpit fit correction

The reference exterior opening was wider and lower than the preserved detailed
cockpit rim. This left visible dark wedges at the back and exposed the outside
of the cockpit bucket. Two obsolete exterior lip ribbons also duplicated its
actual padded coaming.

Blender MCP now joins the original 38-edge fuselage opening to the existing
36-section coaming, with one extra point on its straight front edge. The new
75-triangle fairing shares the original exterior boundary vertices. It meets
the outward face of the padded rim without moving the cockpit insert. The
windshield frame and glass bases follow the fitted skin; their arch height is
retained. The two obsolete lip ribbons are removed.

The aircraft has 39,202 render triangles (493 fewer), still 19 parts, one shared
opaque material and one glass material. The small ring unwrap occupies a measured
unused 200px square in the existing 4096px PBR atlas. Only this reserved region
was baked. Every previously used texture pixel remains exact, with no extra
texture, material section, or draw call.

The straight nose, the other 16 exported parts, all cockpit/hand anchors, physics
data, buoyancy, 38 convex contacts and the saved environment are preserved.
The contact source carries the new visual surfaces; its other 60 mesh objects
were verified unchanged after saving and reopening. No collision or mass model
was regenerated for this visual fit.

## Verification

- Binary FBX positions, topology, UVs and corner normals match all 19 NPZ exports.
- The export verifier checks the complete coaming boundary and two incident
  faces on every original opening edge. A floating overlay cannot pass.
- Independent preservation comparison confirms only Hull, Windscreen and
  WindscreenGlass geometry changed. Physics/contact source files are byte exact.
- Blender outside/pilot views and the native close view were inspected.
- Native import and audit confirm six aircraft asset changes plus the map save;
  all 415 actors' observed state and all other 1,386 packages remain exact.
- The physical aircraft DataAsset and traversal collision asset are byte exact;
  berth overlap check is empty.

The regular full-aircraft `BIND` normalizes redundant material overrides. This
visual-only revision instead uses `FIT_COCKPIT_BIND` to retain those saved
overrides and prove complete observed world equality. An initial atlas preview
caught stale packed texture bytes; the final authoring path explicitly unpacks,
bakes, saves and repacks the images, then verifies the reopened result.

Evidence: `gates/reference-cockpit-fit`, `gates/reference-exports.json`, and
`gates/mcp/cockpit-fit-*`. Durable source and preservation receipts accompany
this audit; the full boundary contract ships as
`artifacts/aircraft/reference-v1/cockpit-fit.json`.

![Before](before-close.png)

![After](after-close.png)

![Unreal close view](native-close.png)

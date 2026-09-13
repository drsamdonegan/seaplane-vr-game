# Compact lagoon shore — AAA-04/06

The V7 island retained the much larger predecessor's basin depths. Native overhead
views showed a dark blue centre, a thin turquoise fringe and a narrow, regular beach.
The existing shared water graph uses vertical depth and underwater path absorption;
the existing sand graph also attenuates submerged irradiance. Both graph receipts were
inspected before choosing a geometry revision. Home water/material assets are retained.

V8 compresses depths below 6.4 m by a factor of 0.12. Its north shore advances toward
the lagoon in an uneven crescent, with a protected strip around the existing jetty hinge.
The cliff foot and all vertices at or above 2.4 m remain exactly V7. The rock roof,
island placement and full-size aircraft/jetty are retained. This is a shore/basin pass;
cliff realism, hero foliage, camp detail and final optical/moving quality remain open.

## Source evidence

- `massing-v008/DriftwoodCove_Massing.blend`: SHA256
  `9e5a18d28c3efc4643ecf85b37db2821614b9d753f3554f916114520dddd09db`.
  All 18 closed manifold meshes and 1,162,608 triangles saved and freshly read back.
- `audit_new_island_shore.py`: exact declared coordinate changes and unchanged dry
  vertices, 15 clear arch rays, 9 positive arch roof/side contacts, 19 route depth samples
  (minimum 7.58542 m), shared sector seams and unchanged hinge Z 0.910503 m passed.
- `canopy-v003/DriftwoodCove_Canopy.blend`: SHA256
  `b5d166bf65f9a8b360dc25f11373bc2aa403875680347a8d492b782cf1f2ba1e`.
  Every one of the 822 accepted roots was reprojected against V8. Maximum support
  difference 0.0000495911 m; all accepted plant poses retained. The complete updated
  Blender terrain/plant source was saved and freshly read back.
- Four Workbench views rendered; overhead inspected for the broader crescent.
  These are source composition evidence, not native art approval.
- Coordinate expectations SHA256
  `cdf14a374bf299123e8f99607fd5a01f801286c219dbdffc597bb14652536473`.
  Host Python lacked numpy; the same read-only extractor succeeded through Blender MCP.

Blender PID19296 authored the source, then its clean file state and matching PID/start
were inspected. Host exit was verified before Unreal PID23800 launched. Initial MCP
connection preceded startup readiness; the same live editor subsequently advertised
its tools. Native baseline `aaa04-shore-v8-before-audit-1` passed, retaining map SHA256
`3617af8ff316a6863384bfc2af4c40734c2c5679088a648c5a236eb7c5388361`.

## Native candidate

`aaa04-shore-v8-import-1` imported the 18 versioned meshes successfully.
`aaa04-shore-v8-replace-1` replaced terrain bindings while retaining actor identities,
material overrides and the unchanged canopy/jetty. All 105 cliff/arch contacts, 19 depth
controls and seven route/return/turning volume sweeps passed. A complete before-map copy
is retained in that receipt directory.

Actual Unreal overhead, inner-wall waterline and float-height jetty images were inspected.
The overhead basin is now teal with visible seabed variation across a broader area; the
north beach is wider beside the jetty. At water level, pale sky reflections still dominate
much of the surface. Soft/repetitive cliff relief, coarse leaf clusters, regular shore
transitions and plain jetty materials remain. This is a retained shore improvement, not
final reference/AAA approval or played/performance evidence.

`aaa04-shore-v8-save-1` passed the combined canopy/terrain/material checks and explicitly
saved the map. Fresh editor26308 passed `aaa04-shore-v8-fresh-audit-1` with the same SHA256:
`54e14748f46025ea89e868d0a76d0d88181caa04efa34280a4a1ec3430d2d99d`.
All 822 plant poses, native ground contacts, material bindings, all-LOD bounds and native
spatial-query inventory persisted. Native root error remains at most 0.0055664 cm.
The 105 cliff/arch contacts, 19 depth controls, seven route sweeps, 16 jetty contacts,
69 terrain material overrides and exact 40 destination actors all passed. The minimum
measured native route depth is 7.5854207 m. All 529 home actor records and 1697 protected
non-map package hashes remain intact. No C++ or Blueprint changes were made.

Both editors closed cleanly and their host exits were verified. No engine/Blender owner
or pending native operation remains. The existing public package was not replaced.

The [evidence archive](evidence.zip) contains 93 evidence files plus their hash manifest,
15,649,284 bytes; SHA256
`1f52005b8de0f6be36466bc8a3ef6736611c3cb013bb272ebb30a68151ab4550`.
All member hashes and ZIP CRCs were verified. Blender sources, FBX/array exports, native
assets and dense coordinate expectations are versioned separately in the repository.

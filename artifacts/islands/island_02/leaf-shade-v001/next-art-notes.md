# Next beach / jetty investigation

Read-only source orientation during the final foliage build; no jetty mutation performed.

`scripts/game/author_new_island_jetty.py` authors closed six-ring drums with 24 circumferential
sides from `scripts/game/new_island_jetty.json`. Its mesh helper triangulates geometry and
does not enable polygon smoothing. This is a concrete lead for the visible facets; inspect
the current Blender corner normals/native import before attributing them solely to side count.
Do not rebuild the whole jetty or change its accepted proportions simply to smooth the drums.

Original source directory `artifacts/islands/island_02/jetty-v001`, source file
`DriftwoodCove_BarrelJetty.blend`; native mesh Jetty_V1/SM_Island02_FloatingJetty.
The active runtime material copies are documented in arrival-camp-v001/native-inspection.json;
query the current Journey actor before changes because that inspection is historical.

Physical source dimensions: deck 26 × 2.4m, top 0.45m; 24 barrels in 12 pairs, each 0.30m
radius / 0.88m long, pair X ±0.72m, centre Z -0.02m. Shore link 11 × 2.4m with the existing
fixed hinge / floating contact.
Runtime SeaplaneFloatingJetty controls the shared assembly transform and collision.
Any source refinement must preserve those envelopes, pivots and functional contacts.

Use a close native view from beach and from float height. First consider separating hard
cap/rim normals from smooth cylindrical side normals, and verify outward winding and UVs.
The beach already has accepted ShoreFinish03 sand and corrected faces. New dressing should
stay outside aircraft/docking/walking space and be justified against the provided references.

# V13 physical-depth diagnosis

Source trial derived from V12 with stronger coherent beds and fracture planes. Saved
and reopened source SHA `cb7a617f03575b812b1bd59b6dbea97a9c4c75bd5d397f1bf800ccf8c531b196`.
Two closed positive-volume solids: 361,804 triangles, 373 exact shared perimeter edges,
8,329 matching opposite-wound cap faces. All 822 plants and 840 poses remain exact.
Join, finite geometry screen and root checks pass. Final finite edge sample errors
0.071060/0.093757 m are not global bounds or 0.02 m passes. No native import or art
acceptance was performed for V13.

Actual saved cross-sections were compared with V12, using geometric triangle normals
and first-hit rays at Y174/187/201 m, Z8..30 m in 0.05 m steps. The chart was viewed.
Ledges are steeper, but remain much shallower than nominal authored depth.
Finite Jacobian diagnosis shows the composition warp transfers a median 0.314609 /
0.698445 normal metres per radial chart metre in sectors04/05. This explains much of
the shallow pilot's problem; increasing nominal depth alone produces uneven results.
The finite sample ranges are not global bounds or revised-surface normal measurements.

V14 follows as a separate source: solve relief along the stable radial chart so its
post-composition normal distance matches the requested final-metre depth. Retain V13
as diagnostic evidence. Blender23272/controller aaa03-cliff-relief-source-13 was reused
for V14 after opening clean canonical c26, then closed normally. No second process
was launched. V14 native review rejected its continuous striped bedding while retaining
the independently verified physical-depth correction; see the V14 README.

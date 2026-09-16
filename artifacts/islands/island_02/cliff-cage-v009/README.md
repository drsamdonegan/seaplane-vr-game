# Planar bed fronts — useful correction, layered appearance unresolved

Both direct-control detail and wider clay images were actually inspected.
The large diagonal pattern seen in Cage8 is removed from the main fronts.
The surface still reads as regular layered sheets, with long clean ledges and
insufficient broken rock masses. It is not ready for a production rollout.

This revision uses exact physical planes for 5,180 front quadrilaterals. Their
maximum double-precision plane residual is 7.05e-15 m and internal diagonal
angle is 0.00000171 degrees. Narrow connecting facets remain nonplanar; their
maximum diagonal angle is 121.675 degrees. The front result must not be
misreported as whole-surface planarity or a full geometry acceptance.

Each bed inherits a shared irregular lower profile. A common physical lean
defines its upper front, ensuring both triangles lie in one plane. Short
connecting facets reach the next bed's shared profile. Cage10 explores actual
finite fracture-plane cuts across several beds to interrupt the sheet-like read.

`IrregularBedControl.blend` saves only the open control object. The direct
preview hides the two canonical sections and shows an unfitted rectangular
surface. This is not a closed/fitted island, route test, native comparison or
material acceptance. No canonical source, plants or Unreal assets changed.
Every preview reopened clean canonical c26. Controller:
`gates/mcp/aaa03-cliff-cage-source-5`; GAME-STATE owns the resume action.

# Joined cliff relief source candidate

V11 carries the qualified V10 short connected bed fronts across the shared boundary of
sectors04 and05. It removes the old unchanged strip only at this internal boundary.
Both external pilot ends remain exact. This is a saved, reopened and exported source
candidate; canonical V35/c26, Unreal Content and the current review package are unchanged.

## Source evidence

- Complete source SHA256: `894ca10cdeaa90217132bf5f5e092668bd30e2d2ed22dca5589819d2979d0405`.
- All822 approved plants, all840 object poses and838 unchanged objects are exact.
  All822 roots pass the existing height, normal, support-height and local-relief checks.
- Both solids remain closed, manifold, consistently wound and positive volume.
  They contain228458 triangles in total. Adaptive wall refinement adds39423 vertices;
  matching cap fills add7950 more. Maximum original/refined wall displacement is2.298182m.
- The shared original perimeter has110 moved coarse points. Both copies receive the
  same field; all9269 original shared-position comparisons agree after deformation.
  Refinement introduces46 common edge vertices, yielding280 matched perimeter edges.
- Cap diagonals are excluded from wall-field refinement. Perimeter splits propagate into
  the old cap faces, then one triangulation replaces both internal caps. Each has8228
  exactly matched faces with opposite orientation and3975 interior vertices. The
  constrained harmonic method comes from `../cliff-closure-v001/author.py`.
- Revised stable radial-height coordinates drive the cap fill; this does not project
  already-composed world XY onto a guessed constant-angle section. All projected cap
  triangles retain orientation; minimum projected double area is0.001317762m².
- Both external caps retain their232 faces and exact positions. Original Z and geometry
  below3m remain exact; all other terrain, arch, beach and jetty source objects are unchanged.
- Refinement preserves original coarse deformed controls and interpolates UVs within
  each parent face. No new exposed-wall UV seams arise from refinement. New internal
  cap UVs intentionally use the radial-height chart; their shading is not approved.
- Final quarter/mid/three-quarter edge sample errors peak at0.036866m and0.052698m.
  These are finite measurements, not a global error bound or a2cm acceptance pass.
- Within-mesh BVH screening finds zero nonadjacent overlap candidates involving revised
  faces after excluding shared-vertex neighbours, hence zero narrow-phase crossing
  tests. It is not a global or cross-mesh intersection theorem.
- TwoFBXs export and the source is reopened after each.48 distributed first-hit contact
  rays are prepared for native checks; those are source rays, not completed Unreal tests.

## Native review completed; art remains unfinished

The native trial inspected eight matched detail/flank/wide/join views and three selected
frames from a54-frame sparse camera path. Native geometry,48contacts,seven routes,
822plants and home preservation pass. The old internal strip is substantially removed,
but broad smooth faces and repeated dark slits remain unlike the reference limestone.
Keep the joined topology method and revise the exposed-face model before full-wall work.
The complete findings, cost evidence and limitations are in
`docs/audits/new-island/2026-09-16-joined-cliff-review/README.md`.

All six trial packages were saved, archived under native-packages, then removed through
Unreal MCP after exact canonical-world restoration and external-reference checks. All
2778 previous packages are byte-exact; the existing review build passes its complete
source/cook/staged/archive correspondence check again. This permits independent native
art reviews while its separate foreground startup check awaits user readiness. Neither
the canonical island nor either public launcher has been switched to this candidate.

The full NI-AAA goal remains active. No final visual, played-arrival, headset or startup
acceptance is claimed. The next source must emphasize angular connected rock faces and
correlated bedding, with small weathering subordinate to those forms.

# Shared angular limestone planes — V12

An isolated two-section art study for NI-AAA. Canonical V35 terrain, c26 canopy,
the home island and the current review package are preserved. No art acceptance
or canonical rollout is implied by source checks.

V11's exact joined boundary, harmonic shared cap and conforming refinement are
retained. The exposed face field is replaced: shared vertices define continuous
angular planes spanning several beds; bedding positions and exposure correlate
across adjacent beds. There are no independent polygon offsets, outlined cells,
or additive slit/pit features. Weathering is subordinate to the broad structure.
The resulting appearance must be judged in the same Unreal cameras as V11.

## Source evidence

- Saved and reopened Blender source SHA256
  `19c5560dade4d8890e8f92116aba55fa9740e8671f7d0f8f78dce4ae0fcf64bd`.
- Two closed consistently wound positive-volume solids, 170,736 triangles total.
- 262 matching shared perimeter edges; 8,202 identical opposite-wound cap faces.
- Both external pilot caps, original vertex Z, geometry below 3 m, 822 plants,
  840 object poses and 838 other objects are exact.
- Source BVH screening found zero nonadjacent candidates after neighbour exclusions,
  so zero narrow-phase crossing tests were performed. This is not a global proof.
- Final finite edge sample errors are 0.032949 / 0.033016 m, not global bounds
  or a claim that every edge meets the requested 0.02 m refinement target.
- Maximum displacement 2.145291 m. All 822 source root checks pass.
- Two FBX exports and 47 visible first-hit contact rays await native verification.
- Blender 11892 closed cleanly; source close receipt and empty ownership readback
  are in `gates/mcp/aaa03-cliff-relief-source-12/`.

## Native review completed; candidate rejected

Eight matched before/after stills and frames000/026/052 from53sparse motion captures
were inspected. Most repeated slit-like pockets disappear, but the wall becomes too
smooth, with shallow bedding and weak broad face orientations. This is not suitable
for full-wall rollout. Keep the joined topology, increase effective ledge depth and
distinct face orientations, and inspect cross-sections before the next native trial.

Native/source geometry agrees exactly.47contacts,7routes,822plants,static jetty contacts,
529homeactors and1697protected packages pass. Maximum contact error0.001843cm. Dynamic
water/jetty behaviour, gameplay and headset performance were not tested. GPU benchmarks
were deferred because the visible candidate already fails the art comparison.

Six saved trial packages were archived under native-packages, checked for external
references and removed through Unreal MCP after exact canonical-world restoration.
All2778previous packages are byte-exact. Blender11892 and Unreal15640 closed normally;
fresh owner/listener checks are empty. The complete existing review package revalidates
as current; public selectors remain unchanged pending the user's foreground startup.

Full comparisons, findings and limits:
docs/audits/new-island/2026-09-16-angular-cliff-review/README.md.
The NI-AAA goal remains active. No canonical rollout or final art acceptance is claimed.

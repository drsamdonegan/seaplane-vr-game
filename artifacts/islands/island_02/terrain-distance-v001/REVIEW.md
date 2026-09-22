# AAA135 — distant terrain detail

The saved trial reduces terrain detail with distance while retaining the exact original
full-resolution render mesh and collision LOD0. It is qualified for integration, but is
not assigned in the saved world or included in the selected playable build.

The three render LODs contain 3,028,866 / 1,514,432 / 757,216 triangles with screen
thresholds 2 / 1.5 / 0.85. Full LOD0 positions, indices, normals, UV0, tangents and vertex
colours match the original across all five sections, including after a fresh editor
reload. Collision configuration and material slots match. Generated render UVs were
checked directly; generated source-description UV counts are not render UV counts.

An initial generation assertion failed because aggregate bounds include the reduced
LODs. The original full-detail bounds remain enclosed, with at most 2.061cm outward
expansion. The failure and the corrected distinction remain in DECISIONS.md and the
original receipt; it has not been relabelled as a passing generation run.

All five paired still views were opened: shore, arch entrance, lagoon overhead, whole
island and offshore approach. No evident new silhouette, shading or water-atlas damage
was seen. The moving distance pass captured 45 native frames from 120m to 520m. Six
representative and likely transition-neighbour frames were opened, with no obvious
pops in those samples. This is not an all-frame or stereo visual acceptance claim.

The 600-frame-per-phase original/candidate/original editor measurement recorded
13.16935ms mean of original GPU medians and 12.61435ms candidate GPU median: 0.555ms
or 4.214% lower. Baseline drift was 0.222%. Whole-frame primitive count dropped from
about 16.34 million to 12.55 million. This is a fixed mono editor camera measurement,
not a packaged route, 90Hz or headset performance result.

Production remains AAA132: 625 actors, map6e835473, BuiltData148e438f, original source
dbe13ab8 and the shallow-colour-1 launchers. Animated cliff caustics and all existing
environment art are retained. Both owned editors closed cleanly.

Next: verify the candidate's berth/arch collision, assign only the terrain mesh with
all five effective material overrides retained, save/reopen and audit, then build and
measure a fresh playable package before selecting it. Preserve the source and rollback.
The full AAA goal, played arrival/berthing, stereo performance and user review stay open.

# Near-jetty shoreline study — AAA133

The current delivered beach is retained. A narrow shoulder-retreat experiment was
reviewed in neutral before/after renders and was not adopted. There is no new terrain,
source blend, FBX, native asset, map save or package in this stage.

Five fresh native views inspected the current AAA132 world. The first jetty-bank
capture had temporarily dark foliage; the settled repeat cleared it. The bank is
continuous, with a relatively steep shoulder outside the protected berth. Cross-sections
and compact reference photos 1 and 6 motivated testing a lower-only retreat around
absX5..32m and localY218.5..234m. Blender Y has the opposite sign to gameplay localY.

Study01 fixed the patch boundary abruptly and produced a new 82.5-degree slope.
Study02 added a 3m boundary fade but still produced 79.6-degree slopes on very thin
triangles. Both are rejected and retained under study01-/study02- filenames.

Study03 fairs displacement over the actual mesh using area-weighted fidelity and
cotangent minimum-curvature regularization, with fixed boundaries and lowering
constrained to 0..0.65m. The final arrays are proposal.npz and retreat-patch.npz;
fair-retreat.py reproduces them from the immutable study02 guide. Do not rerun the
earlier propose-retreat.py over these final outputs without archiving them first.

The final candidate changes 2027 vertices and 4343 faces. Independent checks preserve
topology, material indices, XY, boundary, centre strip, shore link, camp and outside
vertices exactly. It raises no vertices. All tested sediment triangles intersecting
the berth rectangle remain at or below -3.001m. Affected-face median/p95/max slopes
change from 17.05/32.32/53.85 to 15.25/29.34/53.44 degrees. These are source geometry
checks, not a collision or played berthing acceptance.

Official Blender MCP inspected the accepted dbe13ab8 source and rendered four matched
neutral views. All four images were opened. The change is modest and leaves the broad
shelf/berth transition visible. This does not justify moving 1054 stones and 191 other
dressing objects whose support would change (up to 0.410m for the latter). None were
moved. The source was reopened clean after temporary renders and closed cleanly.

Keep AAA132: 625 actors, map6e835473, source dbe13ab8 and both launchers on
new-island-shallow-colour-1. Turquoise absorption, moving cliff caustics, ocean waves,
accepted cliffs, canopy, rickety jetty and outer boulders are preserved.

Next investigate the measured aerial performance gap using a reversible cost
breakdown, then choose an optimization supported by that evidence. Do not restart
the rejected shoulder reshaping. Full played arrival/berthing, stereo performance
and user AAA review remain open; the overall goal stays active.

# Coastal water diagnosis and passage candidate

The current playable build is unchanged. A saved experiment softens the oblique
arch-mouth boundary while preserving the original outer coast. A hard optical region
still appears beside the inner pillar during the moving approach, so it is unassigned.

![Retained experiment at the entrance](aaa76-passage-hit-entrance-entrance.png)

![Remaining pillar-aligned region in motion](aaa76-passage-center-motion-native-025.png)

## What changed and what was learned

Layer controls separately hid the shelf, entrance apron, water and deep plane, then
restored each. Removing the shelf alone does not remove the entrance boundary.
Depth and opacity fields exposed the mixed atlas-column and scene-hit contribution.
The exterior ray trials made an excessive cyan band and were rejected. PassageHit10
changes only the lagoon/passage depth fallback on the retained ColumnShelf03 shader.
It improves the oblique view; centerline sample025 shows why this is still unfinished.

All ten new material/instance packages compiled, saved and passed fresh-editor graph,
parent and hash verification. All607 observed production actors/components were
restored exactly. No source geometry, lighting, C++, Blueprint or Blender edits.

## Evidence and limits

19 stills and nine motion samples were inspected. The first52-frame diagonal sequence
intersects a cliff and is unsuitable as route footage. Corrected baseline and candidate
centerline sequences each contain53 frames; only005/025/048 were inspected from each.
Camera movement does not establish aircraft passage or continuous temporal/stereo quality.

The native fixed-camera ABAB test contains600frames per phase. GPU medians were
12.500/12.428/12.452/12.502ms, p9514.528/14.500/14.490/14.505ms. There is no consistent
incremental cost in this view. The first two phases include >600ms hitches, preserved
in raw CSVs. Native callback camera checks precede each phase; these editor CSVs do not
contain per-frame view-position fields. No VR90 or broad performance acceptance.

The existing CustomDepthWorldUnits debug-material compiler error is retained in logs.
New trial material compilation returned no errors. Client cleanup202 followed restored
motion and did not prevent subsequent native calls. Both editor owners are closed.

## Resume

Read GAME-STATE and coast-diagnostic-v001/AUTHORING.md. Keep both launchers on AAA75.
Investigate the remaining pillar seam with matched optical and substrate controls;
the continuous outer collar/angular skirt is a separate unresolved visual issue.
Preserve the accepted cliffs and jetty. No final AAA/reference acceptance is claimed.

The archive has 448 hash-verified raw records; 28 image copies are explicitly marked as viewed.

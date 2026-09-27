# AAA182 — continuous sky panorama

The thin white vertical streak above the second-island arch is a texture-filtering
seam. Native isolation removes it when SkyDome is hidden; switching back to the old
material restores it. The camera-vector panorama's longitude jumps between 0 and 1
at its wrap. Implicit derivatives treat this as an enormous texture footprint and
sample a bright coarse mip in affected pixel quads.

The new SkySeam_V1 material uses explicit screen derivatives for the destination
panorama sample and subtracts the nearest integer from the longitude derivative.
This preserves local angular texture footprint across the periodic boundary.
Latitude derivatives, source image, rotation, regional blend, lighting and the home
sky branch are unchanged. This does not remove mip filtering or sharpen the sky.

The baseline native seam region contains 274 high-contrast bright pixels; the
candidate contains zero. Across 510,197 visible sky pixels the median absolute
RGB-channel change is zero and p99 is one level of 255. Three arch-facing elevated
views and the home sky were inspected. The original-material control reproduces
the defect. No review image was retouched or generated.

Production was saved and reopened through serial Unreal MCP. A complete 625-actor
observation differs only in SkyDome's slot-0 material and matching override.
Geometry, collisions, foliage instances, water, cliffs, gameplay and lighting are
exact. BuiltData remains unchanged. The old map is retained as
JourneyBeforeSkySeam.umap.rollback. The previous material remains available.

Build new-island-sky-seam-1 succeeded in 404.72 seconds with zero errors. Full
source/cook/stage/archive integrity and 620 selected dependencies passed. Three
actual packaged views were inspected; the packaged seam region fell from 226 bright
line pixels to zero. Initial player, aircraft, gangway and rival contracts pass.
The 180-frame camera sweep has exact adjacent CSV pose evidence. Native samples
0/90/179 were inspected, and sky-seam-fixed.mp4 is an ungraded viewing copy.

Both launchers select D:/SeaplaneVR-Builds/new-island-sky-seam-1/archive/Windows.
The previous home-island-refresh-2 build is retained. Complete archive and affected
source assets were rehashed after the runtime reviews; unrelated files are exact.
Home-water GPU median is 26.366ms versus 26.371ms in H181; arch 10.941ms versus
11.000ms. These single-pass desktop samples show similar cost, not headset readiness.
Home performance and full AAA, flown-route and headset acceptance remain open.

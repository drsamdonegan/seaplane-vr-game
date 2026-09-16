# Staggered primary bed cells — shape study, rejected for masonry appearance

Authored through Blender MCP from clean canonical c26. This replaces continuous
layered sheets with 830 finite cells in 48 variable-height beds. Each cell has one
physical planar front. Shared bed events include both adjacent rows' staggered
joints, so the connected disk has no internal T junctions or boundary holes.

15,316 vertices / 30,387 triangles; disk Euler characteristic 1. Independent saved
object readback matches float32 positions and indices exactly, with consistent
projected orientation, no zero-area faces and minimum area 2.01307e-6 m2.

Both actual `control-detail.png` and `control-wide.png` were inspected. Ledges now
terminate, but independent deep offsets and rectangular outlines resemble stacked
blocks. Preserve the diagnosis; do not deploy this version. Cage14 changes the
primary partition instead of adding more pits to these faces.

Run `build-prototype.py:build()` and `preview.py:run(view, 'control')` through Blender
MCP only. The inherited coarse preview branch is not part of this study and was not
run. Both old sectors are hidden for the direct preview. `IrregularBedControl.blend`
is one open unfitted control object, not the full island or collision source.
Canonical V35/c26, all 822 plants, the map and launchers were preserved.

# Irregular bed-edge prototype — source study only

Four actual source clay images were inspected: `detail.png`, `wide.png`,
`control-detail.png` and `control-wide.png`. The first pair samples the new
surface onto the existing dense walls. The second renders the control surface
directly, with the original two sections hidden. All views use the Cage7 source
comparison camera, light, exposure and neutral material settings.

The coarse pair shows small triangular ridges. The direct pair removes that
sampling pattern but reveals diagonal facets across the bed fronts themselves,
plus long regular bands. This is not ready for wall integration or Unreal.
Cage9 addresses the nonplanar fronts before another expensive full-wall cycle.

The control surface has 15,975 vertices and 31,360 triangles over 74 beds. Each
interface is one shared irregular polyline, with inherited depth and locally
varying lip projection. The first build stopped on crossed interfaces before
scene mutation. Its code/config are preserved in `attempt-1`. Interface wander
is now bounded by adjacent bed thickness; minimum resulting gap is 0.154626 m.
The original crossing guard was not relaxed.

`IrregularBedControl.blend` contains the open control object, not a complete
production island. The coarse preview omits only the temporary internal caps;
it is not closed collision geometry. The direct preview has an unfitted
rectangular perimeter. These limitations are visible in wider frames and must
be resolved before full source/native qualification. No preview changed the
canonical saved source or Unreal map. Each render reopened clean c26 afterward.

The canonical source hash remains
`6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a`.
Controller: `gates/mcp/aaa03-cliff-cage-source-5`. GAME-STATE owns the live queue.

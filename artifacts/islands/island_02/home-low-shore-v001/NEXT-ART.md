# Continue both-island naturalness

Finish H218 delivery first if GAME-STATE still reports a build/runtime owner.
NI-D15 remains active: both islands, reference-led beautiful natural scenery,
no flight testing or pilot tuning. H218 is progress, not whole-goal acceptance.

The home lower rock foot now has thickness. Do not repeat the same underside
deformation or H206's old height-noise pass. The upper bank outline still has
large polygonal corners in `final-home_low_above.png`, and the bank-to-cliff
transition remains broadly smooth in `final-home_shore_wide.png`. Those are the
next visible shoreline shape issues, followed by upper-rim facets and less uniform
bedding. Use original photo2 and compact photo6 for eroded coherent rock forms.

Current geometry authority is H218/HomeLowShore01.blend, SHA
89f9d0a04a98330d7c6a644db955504bb32f460051903fffcb2a79a68b8cef3f.
Its object is HomeLowShore01; original mesh-data name is HomeUnited_Rear03_01.
`geometry01.npz` records current vertices/triangles/materials/normals/UV0.
Native mesh is /Game/SeaplaneVR/Islands/HomeLowShore_V1/HomeLowShore01.
Actor SM_CliffMass_Rear03 and its two query/physical matches share it, transform
[0,-9025,0]cm with native Y the inverse of Blender Y. H207 is the parent source;
using it directly would discard the current foot. Other H207 objects in this source
are historical context and must not replace newer current native geometry.

Held views are in views.json. home_low_oblique was initially inside the cliff;
only the corrected final camera is valid. Preserve source boundaries, upper
limestone, existing root fits and the current water material unless fresh evidence
requires a change. A bank outline edit may affect plants and stones: survey and
fit only the affected instances. H218's490origin checks/285supported instances
require no adjustment for its underside edit; they do not preapprove future edits.

H217 compact-bank/31reef-stone work, H216upper coast/93tree fits, H215normal joins,
H211/H212entrance optics and the broad canopy transfer are already delivered.
Broader art/moving/performance review and user approval remain open. Do not claim
all islands are AAA from these fixed scenery views or repeat the retired flight loop.

Packaged review also found an existing visibility difference: several small trees
on the shaded home bank appear in persisted-home_shore_wide.png but are absent
from delivered-home_shore_wide.png. H217/delivered-home_shore_wide.png was opened
and shows the same absence. Native placements are unchanged. Inspect runtime
visibility/culling and camera state before adding or moving plants; the cause is
not established. This belongs in the environment queue, not in a flight test.

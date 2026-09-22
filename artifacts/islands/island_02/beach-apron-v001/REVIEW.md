# AAA126 shallow apron — rejected after native review

Previous AAA125 was PROGRESS: the integrated broad-bank trial was rejected and
checkpointed at3c80419755bd728e1f4652ac054c459e2d696c19. This turn is PROGRESS:
a different source proposal was authored, transferred faithfully, reviewed in seven
actual Unreal views and rejected for a different visible defect. NI-AAA remains active.

## Source and trial design

Opened the accepted ShorelineForm01 through official Blender MCP, verified its SHA
58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5 and all current
vertices. The first sinusoidal depth-lift study barely widened the shallowest shelf;
its arrays/plots are retained with suffix depth-lift01. The contour-anchored revision
exposed one face whose normal would invert (708001); the proposal was refused before
any source mutation, and that face was pinned with a fade. Revision03 produced a
small shallow depression beside fixed nearshore faces. Revision04 anchors the apron
to the actual fixed upper-face edge, avoiding that larger depression. Source plots
are geometric diagnostics, not environmental acceptance. A copied plot script had
an encoding problem; its labels were replaced with explicit UTF-8/ASCII before reuse.

Final source BeachApron01 was saved and reopened, SHA14b9f53353603b2fd0791ce6cbcf407be9410ae1e56c64785b16e453fefa8ac0.
589 vertices/1441 faces raised only underwater, maximum2.79590893m;2013 normal faces
updated with inherited35-degree normal cap. Whole dry/waterline/central8mhalf-width
and turning faces, all XY/topology/materials/UV/colours and unaffected normals exact.
6054 other source objects exact.982 stone objects/326816 vertices checked;55 stones
moved Z-only, maximum1.24475098m. Other prop support unchanged, grass burial retained.
FBXe88f1489f183140a246ac7c1326b4c3f6eeff81f0262573b8a6b52d5611fd9f3 exports
only terrain; obsolete source vegetation was not imported. Original source unchanged.

## Integrated native evidence

Current625actor production world matched the canonical AAA122 snapshot before changes.
Imported6assets under BeachApron_V1Trial and saved3copied water assets under
BeachApronWater_V1Trial. Every2,985,174 imported triangle corner position and UV exact;
maximum packed-normal error0.38910degrees. All4,891,184 render vertices have exact
source positions and colours within8-bit red packing, GBA exact.

The CURRENT CoastColumn03 atlas was updated in1259geometry/1021encoded pixels;
outside raw pixels exact. Fixed coast/apron source geometry has zero overlap with
this changed footprint. Old atlas versus actual original depth in this footprint
agrees within0.000839cm; unlike AAA125, no old dry-pixel anomaly here. Both texture
bindings in the accepted HorizonFiltered01 copy changed; all other graph fields,
parameters, flags and material appearance settings unchanged. Compile returned0errors.

All2454stones mapped to actual current instances before mutation, pose error below
0.000005961cm. Full625world scope allowed one terrain mesh, one water material and
55stone Z movements only, height error0cm, rotation/scale roundoff3.34e-16 maximum.
This proves transfer/scope, not gameplay or visual acceptance.

## Visual decision

Reopened compact reference6. Opened all seven actual Unreal PNGs listed in evidence.json:
matched before/after shore_close, shore_profile, shore_float, plus candidate shore_close
with the GEN_Sea water component hidden. The revised geometry does widen the visible
pale shallows in the profile view, but produces conspicuous angular steps and a local
mound at the shelf edge in close/float views. The steps remain in the water-hidden
view, establishing a visible terrain-shape problem, not merely a changed water tint.

REJECT this candidate. Do not promote any of its terrain, stone shifts or atlas.
No collision campaign, motion/performance run, production save or package was needed
for this visually failing trial, and none is claimed. Nine new native assets remain
saved and unassigned for traceability. Some inherited helper result identifiers still
say SHORELINE_FORM1/BEACH_GRADING2/BROAD_BANK; authoritative paths, source hashes and
selected=BeachApron01 identify this specific trial. They are not prior-stage passes.

RESTORE reloaded the complete original625world; CLOSE reverified it and restored
camera/game-view before quitting Unreal23284. Blender26024 already exited.
Actual owner/listener absence is recorded. Current map f5742161, camp-detail-1
package/selectors and delivered moving cliff caustics remain unchanged.

## Next action — change the geometry method

Do NOT repeat a whole-bank cubic, sinusoidal depth lift or height-only profile patch
on the same frozen upper faces. More shallow water alone is not sufficient. Use the
accepted ShorelineForm01 again, with both rejected versions preserved.

Inspect the visible sediment surface topology across the full beach-shelf join in
Blender, including existing folded/back-facing faces and the actual protected jetty/
taxi boundaries. Design a continuous two-dimensional beach/shelf surface with a smooth
join and adequate topology, replacing the relevant sediment patch if necessary.
Avoid leaving isolated fixed vertices/faces as little ridges within a height field.
Keep accepted cliffs and actual jetty/root/nav envelopes; exact retention of every
old beach vertex is an implementation choice, not a user requirement. A coherent
beach shape takes precedence over the old height-only method. Check cross-shore AND
alongshore continuity and a neutral source view before another native import.

Reuse verified current-world stone mapping and copied-water/atlas workflow after
revalidating new source/current state. The rejected atlas must never bind to original
terrain. Require native close/profile/float improvement and affected gameplay/motion/
performance before any save/package promotion. User/played/headset acceptance remains open.

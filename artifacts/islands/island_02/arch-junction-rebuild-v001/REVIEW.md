# Arch-foot boundary reconstruction: shape progress, material transition unresolved

The new right-hand submerged junction rounds the old sharp wall-to-bed ridge.
It is a useful coarse shape candidate, **not ready for production**. The ordinary
material view has a conspicuous serrated bright edge. Applying the same existing
rock material to all five slots removes that edge in a matched water-on diagnostic.
The old control still has a sharper crease under the same override. This supports
material separation as a major cause of the visible edge, rather than a new hole.
It does not establish which shader feature, UV transfer or vertex attributes must
change. Do not ship the all-rock override: it removes the intended seabed/sand look.

Open CONTROL-down.png and BOUNDARY-down.png, then their uniform-down counterparts.
All eight final native images were opened: two shapes at inside/passage/down, plus
one uniform-material downward pair. All 32 actual poses, rotations and 90-degree
FOVs verified; three warmups preceded every final. Water/caustic phase is not locked.
Four neutral Blender renders were also opened. These are deliberately cropped
coarse meshes replacing the terrain transiently: far terrain is absent and local
reflections retain the full-island bake. Rectangular/reflection artifacts elsewhere
in these shots are not evidence about the complete delivered island.

## Construction and limits

Current ShoreGrade01 master inspected through Blender MCP: full vertices/triangles
match its saved expectation arrays, identity transform, no modifiers, clean. Master
SHA bbca346d is unchanged. The retained coarse control comes from ArchCornerStudy02;
its region equivalence to the master is the prior AAA147 proof, not a new dense
comparison. This turn creates only ArchJunction01.blend (ded4049f).

The patch replaces 1,343 upper right-foot faces with 1,591 triangles and 737 new
interior points. A thin-plate boundary interpolant and constrained triangulation
join 119 original boundary vertices exactly. All outside faces, dry faces touching
z >= -0.25 m, and whole faces touching the 22.6 m corridor remain exact. New points
stay outside the corridor and below the dry limit. Global coarse open boundary is
unchanged; no new open or nonmanifold edges. Minimum new face area 0.01623 m2.
The valid chart is single-valued; the BVH new/unchanged comparison finds no
nonadjacent overlap candidates. Shared-vertex pairs are skipped, so this is not a
universal self-intersection, solid or collision proof.

Both FBXs imported into a fresh ArchJunction_V1Trial folder; two meshes and five
importer materials explicitly saved, unassigned. Native section coordinates,
winding and semantic slots match export at 0.01 cm precision: 22,213/22,461 faces.
No UV, normal, full-source collision or final material-quality pass is claimed.
The candidate transfers nearest old face materials and nearest-point UVs; it does
not copy vertex colours. That nearest-face classification leaves 66 internal
material-boundary edges, with 379 rock, 31 sand and 1,181 seabed new faces. Their
median adjacent face angle is 6.59 degrees. This is a shading continuity problem
to resolve explicitly, not a reason to repeat broad smoothing or hide it in foam.

Initial chart surveys retained underside geometry and failed the crossing guard
before authoring. The revised upper-bank domain has zero chart self-crossings.
A missing matplotlib import in the bundled runtime was resolved using the installed
Python312 scientific runtime; no asset was mutated by those failed preparations.

## Preservation and next action

Both editor sessions restore/reload the complete canonical 625-actor world and exit
normally. Blender closed cleanly. The clients report session termination warnings
after QUIT; process absence and clean engine logs are authoritative. See preservation.json
and the member-rehashed archive for map, BuiltData, source, 24 production packages,
19 unrelated edits, 31 external files, two launchers and all 51 current package files.
H160 / new-island-water-facet-1 stays selected; no new cook or playable claim.

NEXT inspect current rock/seabed shader inputs and source attributes, then build one
localized continuous material blend for this coarse junction. Preserve dry material
appearance, the accepted cliffs and the current water shader. Repeat the down/inside
comparison only after a concrete material correction; no new geometry/fairing sweep.
Qualify coarse material continuity before any dense full-island remesh, bathymetry,
LOD or collision work. Beach-bank work remains separate. Full NI-AAA, user review,
played arrival/taxi/berth/escape and stereo/performance acceptance remain open.

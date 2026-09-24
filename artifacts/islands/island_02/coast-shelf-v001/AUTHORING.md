# AAA67 — connected outer coast shelf trial

Previous goal turn411ecff3 was PROGRESS: rooted canopy delivered and selected.
This trial is NOT promoted. Production map and both launchers remain AAA66.

## Geometry

Official Blender MCP owner24208 inspected the saved ShorelineForm01 source;
vertex positions/topology match its pinned native export. 720 radial profiles at
six depths locate the outer wall and arch gap. Existing geometry is untouched.
The separate CoastShelf01 surface has 57,600 triangles, starts at -6 m, underlaps
the wall by 2 m and grades to -46 m with variable width and subtle relief.
It drops below the arch corridor. Contact-proof records the actual sampled wall
radii and corridor maximum height. These are not complete aircraft volume tests.

Saved/reopened source SHA5e6f8ed777e279175bbdc9a0bfc96a0c8a81616c8a681bcacad8a63daa886817.
Native14756 import has exact corner positions; maximum packed-normal error
0.38155 degrees, UV error1.91e-6. 72 complex vertical collision probes match within
0.005272 cm. Reuse the existing ShoreFinish03 material, no modified accepted cliffs.

## Optical diagnosis and visual decision

The atlas is rasterized from the verified actual shelf triangles and combined
with the delivered entrance atlas. 101,861 raw pixels change; other pixels exact.
Geometry-only, atlas-only and combined comparisons isolate the mismatch.
Shelf01 makes the foot more legible but creates a hard projected outer boundary.
RayCoast02 confines the existing vertical-depth clamp to lagoon/passage and lets
the exterior use actual ray depth. Its aerial pale fringe improves, but the warmed
coast view still has a dark boundary. DeepClamp03 additionally caps exterior ray
optical distance at the existing uncovered 45m depth; the boundary remains.
All three water candidates remain unassigned, as does the new shelf.
Do not replay these as untried solutions or promote them from the import/collision pass.

11 actual Unreal stills inspected, listed in visual-review.json. The initial
before-aerial request produced no PNG; restored-aerial-1 is the actual baseline.
Later capture work must await the image file before changing the camera again.
One initial MCP discovery request preceded editor readiness; the same live owner
was retained and discovery succeeded. No restart or scene mutation resulted.

## Next action

Use the retained geometry as a diagnostic fixture. Isolate refraction/transmission
versus water color/emission at the actual warmed coast camera, with an explicit
one-output-at-a-time diagnostic material and before/after pixels. The edge is still
not explained completely: atlas-only can expose it, geometry shifts its position,
and a finite optical cap does not fix it. Inspect effective opacity, depth and
refraction outputs before further tuning. Restore diagnostics afterwards. Preserve
home, lagoon/arch optics and all current actor values. Do not add scattered bright
rocks or repeat the rejected ReefBed02 ambient tuning. Once continuous optics work,
refine geological variation, review moving coast/arch/home, measure cost and verify
a current playable package before promotion. Full NI-AAA remains active.

## Final verification

Fresh21952 reloaded the unchanged production world and verified all three saved
material graphs/parents and all nine trial package hashes against14756. Both
Unreal owners and Blender24208 closed. 413 unique protected files,31 external files
and both launchers are byte-exact; all594original actor records restored.
106raw records and11actually inspected images archived and hash-verified.
No production map save, new package, performance or moving review in this pass.

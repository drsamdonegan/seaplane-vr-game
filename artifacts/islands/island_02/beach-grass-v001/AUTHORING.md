# BeachGrass01

AAA23 continues ca81a725. NI-AAA remains active. This is a proportion pass for the
283 beach grass placements, not final plant/alpha quality or whole-environment approval.

`source.py` runs only through Blender MCP. Parent is BeachFoot02, SHA
f36117a100c74fbffff72f744cafa1fa42ffb70fd7434d53a127b670629d6932. Five existing scanned
prototypes have18–55 disconnected blades; their source heights are15–40cm. Earlier
GroundDressing art enlarged beach instances threefold, yielding31–161cm total heights.
The current pass multiplies their current scales by.55/.55/.40, giving12–65cm heights.
Roots sit25mm under measured current sand. Existing X/Y, heading, variants and mesh data
remain; other7,627 source object poses are preserved. Source saved/reopened7910objects.

Native `ART_ROCK_PATCH_BEACH_GRASS1_INSPECT` first verifies the current584-actor world
against BeachFoot02's archive and matches every grass pose to the retained source recipe.
283 beach indices within five existing HISM groups are selected by that verified ordering.
`APPLY` changes their scales and Z origins only. It adds no meshes, actors, materials or
collisions to the grass;4606canopy grass and1855pebbles remain exact. All unchanged world
fields are compared. No flight/jetty/cliff/terrain/canopy asset changes.

Three current grass stills, broad composition and3/21/40of43 moving-camera frames show
lower, more appropriate beach planting. Segmented dark blade edges and weak coverage
at intermediate distances remain. These need source-aware prototype/alpha work on a
separate beach asset path; avoid modifying shared home/canopy prototypes or returning
to oversized grass. Do not claim BEACH-GRASS-01 fully resolved.

First performance attempt stopped before any capture because exact floating point
transform digests changed after setting decomposed transforms. Read-only recovery
measured <=1.34e-15 scale and <=4.45e-16 quaternion differences on owned grass only;
positions and every other instance/field were exact. Run2 verifies selected fields
within1e-12 only on those283indices and compares all other world fields exactly.
Four600-frame phases pass, max final roundtrip1.56e-15.318draws unchanged. GPU deltas
-.155/-.762ms are noisy; basepass+.021/+.076ms. These editor mono measurements do not
establish a performance gain or a90Hz/stereo budget.

Static lagoon reflection06 is1024px/face, captured offline and stored with a duplicate
water graph/MI. Only the cube pointer changes; parameters and enumerated graph fields
match. No live capture remains. Current water physics and known static-reflection
limitations persist. Parent and new asset folders are on D through project junctions.

`native-pilot.py` saves an exact rollback before the map, then a fresh editor must run
`LOAD_SAVED`. `prepare-delivery.py` prepares the guarded build/review helpers. Keep both
launchers on the previous package until the new package's source/cook/runtime checks pass.
All tools are serial; close the current owner and verify process/port absence before
opening another editor, Blender or packaged game.

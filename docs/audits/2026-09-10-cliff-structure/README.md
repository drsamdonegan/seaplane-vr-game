# Connected limestone wall improvement

The saved production scene removes the nearby wall's broad dark shelf and the first replacement's saw-tooth edges. This is a bounded improvement following the removal of 23 repeated scan outcrops; it is not realistic AAA cliff completion. The masonry-like surface, wider terrace patterns, water and some foliage remain conspicuous defects.

![Previous wall after outcrop cleanup](before.png)
![Saved replacement, fresh Unreal](after.png)

A continuous 315,783-triangle source8 mesh replaces three render sectors of InteriorCliff02_A. It preserves 483 original seam vertices and all 54,556 outside faces. Measured relief comes from Poly Haven Coastal Cliff02 (Rob Tuytel, CC0), filtered at 0.16m to remove the first candidate's fracture teeth. The original limestone material remains; the attempted scanned material was rejected as soft/plaster-like with a conspicuous toe transition. No scan material is bound to production.

Traversal queries use the exact new render surface. The physical02 collider replaces only892faces, retaining9,208outside faces and108seam vertices. Its new76,710triangles match the visible wall within0.109m over17,996independent core rays (previous maximum2.457m). A narrow preserved seam retains pre-existing mismatch up to0.954m in the boundary sample set; the all-new-face-centre check shows at most0.056m worsening. This is explicitly not an island-wide collision repair.

All native source/render triangles and winding match both collider exports at0cm error. The render export also passes positions, three UV channels, packed normals and linear alpha-mask checks. Twenty-four native collision-positive rays and isolated beach-to-pier/departure sweeps pass. These are affected-component checks, not a played journey.

Three balanced paired mono GPU comparisons per view show beach8.670-8.769ms (delta-0.010 to+0.219ms, no draw change), and close15.645-15.719ms (delta+0.261 to+0.273ms, three fewer draws). Close total exceeds11.11ms in both controls. The modest incremental cost supports retaining the geometric improvement; current target PSVR2 feasibility and process memory remain unproven. The mesh currently has one LOD; its UV2/resolution4 is not a qualified baked-lighting allocation. Existing Movable Sun/Sky fallback remains unchanged.

Five held source8 Unreal views and five clean fresh-editor views were inspected. The finite7.60m editor-camera move produced50sparse mono frames; first/middle/last000,024,049 were inspected. This checks sampled shape continuity, not continuous video, stereo or physical movement. The initial fresh capture contained editor overlays and is excluded from the clean gallery.

Fresh editor9372 reproduces514actors/1,524packages, clean, with zero unbuilt lights/primitives. Map SHA256: a105ce33781e35ed4605c4cf1dfe8e5e9fb67f5650d9d791f80406f22a68268e. The complete captured world is unchanged except the owned render actor, three old-sector visibility sets and two collider mesh bindings. Original content packages remain unchanged except map serialization. The five rejected V7 assets stay saved but unbound. Source8 adds the render mesh and two matching collision assets.

Structural source8/9 and native3/3 are retained; no fourth aesthetic review is authorized by the existing campaign. Collision authoring and resuming the same candidate did not reset this budget. Full-scan overlay6/6, C-L1 and pier caps remain parked. The saved geometry is ready for the next combined package; the previous environment-finish archive predates these cliff edits. Latest controls and permanent tips/grey-overlay removal are preserved. Full visual fidelity, current packaged gameplay, stereo and PSVR2 performance acceptance remain open.

The evidence ZIP contains the actual comparison images, selected motion frames, native receipts/readbacks, raw paired CSVs, source manifests and fresh lighting log. Every indexed payload was SHA256-verified after archiving. Original Blender/FBX sources, atlas and licensed scan files accompany the project through Git LFS. Failed source7/material trials and their review evidence remain documented; no failure was relabelled as completion.

# Crown_A distant foliage

Parent: verified `4299b57f`, LeafPolish01. NI-AAA remains active.

This pass finishes the source-derived bough LOD method for the remaining 31-tree
`SM_Veg_broadleaf_a_00` group. The saved derivative is
`CrownLOD_V1Trial/SM_Island02_CrownLOD01`; its original CrownPrototype_V2 asset is intact.
LOD0 keeps all 258,676 triangles, positions, normals, UVs, material membership and
collision flags exactly. Native render arrays match the original byte for byte.
LOD1/2/3 use 10,122 / 8,347 / 8,347 triangles instead of 130,013 / 67,088 / 29,328.

`DriftwoodCove_CrownLOD01.blend` derives from the pinned DenseCrown source and the
existing 192-card BoughCrown plan. Far wood comes directly from the original LOD2/3;
cards are inverse-fitted into the original crown coordinates, with corresponding
normal transforms and unchanged atlas UVs. The accepted LeafPolish M_Leaves03 material
serves the new far-leaf slot. Its existing tangent-normal atlas is reused; this is an
appearance approximation checked in native views, not a newly exact normal rebake.
All far triangles have source/FBX/native correspondence, zero position error and
less than .367-degree packed-normal error. No external assets were introduced.

The 584-actor world changes only this group's mesh binding and appended material slot.
All 1,162 placements, custom root data, existing material bindings, LOD screen sizes,
LOD distance scale, lighting, accepted cliffs, ShoreFinish beach, water/atlas and
gameplay actors remain exact. Mesh bounds follow the new geometry plus inherited
extensions; sphere radius is 481.207 cm versus 482.360 cm. No oversized WPO bounds,
tree removal, renderer change or global quality reduction is used.

The master landscape source remains ShoreFinish01. Treat this saved tree derivative
and the runtime binding patch as an additional source layer, like the LeafPolish
material layer. Do not regenerate the world from an old canopy recipe and discard
these layers. `native-pilot.py` is the serial Unreal MCP authoring entry point;
`source.py` runs through official Blender MCP. Creation operations guard their parent
state and destinations. `LOAD_SAVED` verifies retained state; do not rerun old IMPORT.

Four matched 600-frame editor ABAB captures measured paired GPU reductions of
.5213 and .6879 ms, with 822 draws. This is monoscopic editor evidence, not headset
90 Hz acceptance. Baseline/candidate 40-frame camera sequences retain actual pixels
and captured timing. Close and aerial samples preserve crown continuity; foliage
lighting noise remains an open aesthetic issue. No final user visual approval.

Recovery evidence is retained: the restricted foliage collector rejected the unknown
prototype before asset edits; generic native readback then succeeded. An unnecessary
same-pose HISM refresh produced a 1.3e-15 numeric roundtrip in the first preview. That
unsaved map was discarded; final selection never rewrites transforms. The first
profiling cleanup asserted on SetStaticMesh returning false for an unchanged mesh;
the cleanup was fixed, the preview discarded, and fresh editor 14496 verified the
exact original world before final selection. The second ABAB run restored all state.
The initial Blender inspection's `triangles` field counted polygons; the final
manifest/export/native counts are actual triangles. The executed source is preserved
separately; source.py now labels that inspection field correctly.

See saved-manifest.json for the map, mesh, master source, tree source and save/reopen
hashes. Package/runtime receipts and the visual review are in the linked audit.

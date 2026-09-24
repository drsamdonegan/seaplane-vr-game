# Natural crown density and compact-island review

The natural branch crown V2 is a useful improvement over the sparse V1 trial. Its
foliage is fuller at 8 m and 65 m, and pale branch highlights are reduced. This is the next
candidate for movement and cost testing. It is saved as a separate prototype, with no
retained tree replacement or final AAA claim.

![Natural crown V2 in Unreal](crown-v2.png)

The V7 atlas experiment was not selected. Smaller staggered sprays broke up some large
patches, but still produced conspicuously rounded clumps and visible card facets.
Returning to the natural branch distribution avoids that structural problem. Do not
repeat the earlier atlas leaf-size, normal-field or rounded-lobe studies unchanged.

## Source and import

V7 source SHA256 is
`601e5d8623d2ed858bce418739b3f7209afecf72e4913862093dbf3ac81ada4a`.
It uses 32/24/20/16 sprays per lobe with 28,920/16,357/11,297/8,965 triangles. Exact retained
card prefixes across LODs were verified; V5 wood, branches and individual leaves remain
unchanged. Both source views were inspected. No V7 FBX or native asset was created.

Crown V2 source SHA256 is
`a93791d8b7a27574cb23a03e37a370948981e4ad23c1decf8d72640b1a210c71`.
Parent is the existing fitted CC0 Crown V1, preserving its natural branching and roots.
All leaf outlines grow 1.6x about their individual centres, within the existing bounds.
Topology inspection confirms one polygon per disconnected leaf in all four LODs and no
vertices shared with wood. All wood/branch position, normal and UV signatures remain
exact. Leaf UVs and authored normals are copied unchanged. Original four LOD counts
258,676/130,013/67,088/29,328 are retained; no zero normals or degenerate triangles occur.
These counts are not a performance result.

The source also uses the V5 green leaf tint and opaque branch shading. The comparison
intentionally evaluates density and material appearance together. It does not isolate
their individual contributions. Source broadleaf and LOD views were inspected.

All four FBXs and Unreal readbacks pass source triangle, material, position, UV and
normal correspondence: zero position error, no zero normals, maximum normal angle
0.383626 degrees. `/Game/SeaplaneVR/Islands/Island02/CrownPrototype_V2` contains one mesh
and three unchanged material copies from V5. Compilation and explicit saves pass;
HISM and dithered LOD usage are enabled, with no added collision. No new texture is needed.

## Actual Unreal comparison and restoration

Under Unreal 22412, the isolated V1/V2 comparison captured four matched frames in
78.86946 seconds. Twelve trial instances changed; 20 neighbour groups were hidden in both
conditions. Completion restored all 822 original plants, poses, mesh/material bindings,
visibility, camera/throttle and the observed scene. Separate STATUS confirmed inactive.
The comparison passes 529 home actor records, 1,697 original package hashes and 41 owned island
actors. All 19 V3/V4/V5 prototype packages and the production map remain unchanged.

Close/distant stills show a useful density improvement. Movement, leaf shimmer, LOD
transitions, full-scene coverage and GPU cost are not established. The known separate
engine CustomDepthWorldUnits debug-shader warning occurred; prototype material compilation
passed. No shader failure is hidden or claimed fixed here.

## Saved compact layout

![Current saved compact island](whole-island.png)
![Current saved rock arch entrance](arch-entrance.png)

These are fresh captures of the original saved population after restoration. They show
the compact enclosed lagoon and real roofed arch entrance. They do not show Crown V2
rolled out. The current dry footprint is about 260 x 254 m; established whole-aircraft arch
clearance, lagoon turning space and barrel-jetty geometry remain the saved foundation.

The whole environment remains unfinished: repeated cliff bedding, vertical streaks at
the crown/rock transition, shoreline mesh seams, coarse existing canopy, plain jetty and
lighting still differ substantially from the references. Layout acceptance does not
establish AAA appearance. Water_V3/V11/Canopy_V2 remain the saved production scene;
map SHA256 `4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965`.

Blender 25556 saved/reopened clean and closed before Unreal 22412 launched. Both host exits
are verified. Unreal closed clean after all capture files completed. No owner, active
callback or unsaved work remains. No fresh-editor prototype qualification, played arrival,
current package, headset result or user visual approval is claimed.

Next: test Crown V2 in the full scene with a moving close-to-distance camera and measured
cost against the original 12 trees. If suitable, integrate a versioned retained pilot and
then the main canopy variants. Avoid further isolated colour polishing while larger
environment defects remain. `raw.zip` retains receipts, source renders, native readbacks,
restoration and process evidence. Every payload hash and ZIP CRC is verified.

# Home entrance seabed continuity

NI-D15 remains environment art on both islands; no flight testing.

Fresh inspection included all original and current DeepSeabed, EntranceSeabed and
OuterShelf render/query/physical owners. The two older surfaces alone were insufficient
to diagnose the problem. OuterShelf fills the apparent top-down gap between the entrance
and deep bed. Its boundary already matches DeepSeabed exactly.

The actual defect was the entrance component's X scale: .7 versus .525 on its adjoining
shelf. This widened the zigzag terminal edge independently, producing holes and overlaps.
Blender source now tapers the outer submerged section from the existing width at
Blender Y=-120m to its original shelf width at Y=-140m. All vertex heights, original
topology, UVs and the inner channel stay exact. Forty-four terminal edges and forty-five
points share the adjoining shelf exactly. No overlay or opacity masking was added.

Source save/reopen and centimetre FBX checks pass. Three versioned native assets serve
render/query/physical owners, preserving their original collision flags and profiles.
The visible bed retains four distance levels; 384 static rays match within .003223cm.
Half of the direction-paired rays required the expected single-sided reverse trace.
Only three mesh bindings changed among 677 actors. Water materials, depth atlas,
cliffs, plants, beach, compact island and all other observed fields remain exact.

Actual candidate and persisted close views show the conspicuous pale triangles removed.
Candidate aerial and lagoon views preserve the overall appearance. Four persisted views
were inspected. One immediate post-reload aerial shows grey foliage while textures
settle; final packaged warmup views must resolve that observation before delivery.

Remaining art gap: broad angular underwater colour facets at the home mouth remain
visible on the right side of the close view. These are separate from the repaired
bright holes. The old bathymetry omitted EntranceSeabed and needs evidence-led inspection
against the current joined bed. Do not repeat the rejected H210 shader masking trials.
Pale angular skirts around home tree bases remain a secondary environment detail.

Six actual packaged scenery views have now been inspected. The bright seam triangles
remain absent and the home aerial canopy is green after warmup. Both islands retain
their established scenery. See runtime-verification.json and visual-review.json;
delivery.json owns actual launcher selection. This is a scoped geometry improvement,
not final AAA, performance, headset or user approval.

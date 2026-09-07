# Aircraft fittings decisions

## D-AF-1 — cosmetic construction scope

The accepted red-paint source is the starting point. Replace thirteen unpainted render parts: two floats, two float support assemblies, propeller hub/blades, pylon, six side supports and windscreen. Keep their existing component pivots and all collision, physical body, mass/inertia, flight/input data, cockpit, interaction anchors and boarding contracts. Original float and blade geometry stays; cosmetic supports and the windscreen are deliberately rebuilt. Old construction topology identity is not an acceptance claim.

Source inspection found that diagonal mount rays at x=60 cm crossed the cockpit opening and hit the floor. That mount proposal was rejected before authoring. Horizontal rays at root z=60 cm find the same-side outer hull at |y|=55–58 cm; the six lower support mounts use those measured contacts. Float support endpoints use vertical hits on the unchanged float tops. Mounts embed 0.6 cm to close visible joints. These are source attachment measurements, not gameplay collision or flight-clearance results.

## D-AF-2 — preserve source units, roles and surface shading

Geometry is already in centimetres. Identity-pivot exports retain FBX source unit scale float32(0.01) × 100, exact positions, triangle indices, UVs and custom corner normals. Five Blender source roles bake into shared 4K colour/ORM/normal atlases. Twelve opaque meshes export one surface role; the windscreen exports glass first and surface second. Unreal inspects the imported role names before assigning the existing clear glass and new opaque surface material.

The revised source has 13,772 triangles, an increase of 4,748 over the old thirteen parts, below this candidate's 24,000 triangle cap. No UV repairs are needed. Native source/render topology, winding and UVs pass unchanged limits: position 0.02 cm, UV 2e-6, normal component 0.02. Material roles are checked against rendered sections; source MeshDescription triangles independently check topology/UVs. No threshold changes.

## D-AF-3 — save a partial improvement, keep the visual gate open

Cycle 1/3 improves visible support attachment, float bracing, propeller finish and windscreen framing in six held native views. Metal can read very dark and the distant propeller can read pale. The unchanged saved aircraft pose places float surfaces partly underwater; do not move them for a more flattering static capture. Aircraft silhouette, cockpit presentation, moving stereo, performance and whole AAA quality remain unaccepted.

Next diagnose the hard-edged water colour patches visible around the pier/aircraft. Inspect depth inputs, surface geometry and material bindings before proposing a bounded correction. Preserve the physical water provider/wave contract. Keep fittings/red finish at 1/3, pier at 2/3 and parked canopy/cliff campaigns closed; do not repeat successful source/import/persistence campaigns unchanged.

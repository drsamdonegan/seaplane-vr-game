# AAA124 broad beach-bank trial — not promoted

Parent6dbdbbb1 (AAA123) diagnosed the steep near-jetty bank. This stage creates a
meaningful broader profile and takes it through saved/reopened Blender source,
faithful Unreal import and four actual neutral-shading screenshots. It does not
change the current playable map/package or claim finished visual acceptance.

## Source revision

Current ShorelineForm01 exact source hash:
58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5,
verified before opening through official Blender MCP. Its vertices match AAA51.
Current native JettyShape02 transforms and geometry AABBs give deck X[-1.440,1.434]m,
Y[218.493,231.511]m and shore-link X[-1.439,1.381]m,Y[231.422,237.090]m.
The new shape retains all whole faces touching X[-3,3]m, plus the existing turning
region, rocky materials, underside, upper-beach faces reaching1.2m, and sampled plant
root-support faces. These are conservative static protections, not a dynamic test.

Monotone cubic cross-sections connect the measured deep profile atY213m to the
measured0.9m upper contour. A broad lateral/spatial fade prevents a sudden join to
unchanged terrain. Only Z changes:1823vertices/3952faces; delta[-2.1593,+0.8287]m.
4600 affected/adjacent normal faces updated with the inherited35deg cap. All XY,
topology, material roles, UVs and colours remain exact, as do unaffected corner normals.
6054 unrelated source objects remain exact. Of2454stones,427 move only vertically.
1569nearby stones/527722vertices were checked for exposure and burial; maximum shift
2.029m. Root-support deltas are zero and minimum measured grass burial2.04cm.
Current native extra props/vegetation still need relevant integrated contact checks.

Two numerical proposals were refused before mutation: the initial field affected
buried underside triangles, then three sensitive triangles reversed their normals.
The underside and five identified sensitive faces are now fixed with boundary fades.
The narrow lateral blend also worsened a sampled flank slope to70.5deg; widening it
to16m removes that increase. Root-face anchors preserve a previously0.5mm support
change exactly. All failed/intermediate data are retained. Guards were not relaxed.
The stone movement limit is scoped to the new broad grading (2.5m versus the old
narrow pass's0.65m), with every measured contact checked; not an inherited gate pass.

Saved/reopened DriftwoodCove_BeachGrading02.blend:
a6a0e354754b8d18ebabf9bea6535c3d133e7339e5db0c342f57cab764eac2ef.
Terrain-only FBX d137ae3b8d537f66772f060f9d976fe682b5bbc735043428bbe245240fa40f33.
Do not reimport obsolete trees/grass from this full master. Blender19028 exited.

## Native review

Unreal23596 opened the exact current625-actor AAA122 world. Imported six unassigned
assets in BeachGrading_V2Trial. Every2,985,174triangle position matches the source;
UV error0; maximum normal packing error0.3891deg. Native colours and collision query
fidelity are not covered by that check and remain pending. Build/collision settings
and material defaults match the current terrain. No shader or Blueprint change.

Four screenshots were opened and visually inspected: original/candidate shore_profile
and shore_close, all with water/deep ocean hidden and neutral sediment slots1/3.
The candidate broadens the slope and makes it more concave. The inspected source
profile plot also shows a tradeoff: some shallow shelves shrink and the waterline
can move inland. Check this against the intimate clear-water reference; lower peak
slope alone is insufficient. It is a material shape
change worth an integrated trial, not proven reference improvement yet. The near
waterline transition still needs evaluation with real water/shading/motion.
The floating stones in candidate screenshots are expected diagnostic limitations:
source stone adjustments were deliberately not applied to this temporary mesh-only
preview. Neither floating-stone appearance nor the hidden water is a delivered state.
Original mesh/materials/visibility were restored, the saved625world reloaded/verified,
camera/game view restored, and the editor exited. Map and selectors remain AAA122.

## Exact next work

1. Update ONLY changed terrain footprint in the CURRENT CoastColumn03 depth atlas,
   artifacts/islands/island_02/coast-column-v001/depth-atlas.npz. The current
   HorizonFiltered01 water graph uses T_CoastShelf03_Bathymetry in both
   MaterialExpressionTextureSample_1 and MaterialExpressionTextureObject_3.
   Do not regress to AAA51's older atlas: later apron/coastal fields must be retained.
   Raster actual before/after terrain, verify overlapping shelf/apron cannot supersede
   changed pixels, preserve other raw pixels and inherited filter/encoding.
2. Extend the native trial from the current clean625world: duplicate current horizon
   water material/instance, replace both atlas bindings only, compile/save explicitly;
   apply candidate terrain and mapped427stone Z offsets. Existing AAA51 candidate
   scripts are a reference, not a drop-in current-world builder. Validate every mapping
   against actual present stone instances before mutation; preserve later authored props.
3. Verify native colours, paired protected route/jetty surfaces, changed-profile rays,
   source/native prop contact and local aircraft clearance. Review matched water-visible
   close/profile/float/jetty views plus actual movement. Reject if a new shelf/lip is
   conspicuous or if the beach loses its reference-like natural grading.
4. Only if visibly better, save/reopen production and build/verify/select a new package.
   Otherwise retain AAA122 delivery. No package/performance/flight/headset result yet.

NI-AAA remains active. Preserve accepted cliffs, trees, camp, home, controls and flowing
cliff caustics. This pass does not complete the environment or the user acceptance.

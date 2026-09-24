# Outer right cliff improvement

Source38/nativeV26 is saved and fresh-verified as an intermediate improvement. The outer right face now has continuous eroded rock masses instead of deep, regularly stacked ledges. EntranceCliffs beside it, crown details, material repetition, water, vegetation and the overall AAA finish remain incomplete.

![Fresh saved outer face](after.png)

Actor359 renders the new mesh; original render sectors232/261/262/263 are hidden. Existing traversal/aircraft-safety colliders165/198 use the same exact mesh. The current map has520actors/1562packages; SHA256 `743ab1ef6bb42cffccf7a0623b34ba863fcdd47ef246bdebcb61166f56fd980f`. MaterialV9, compact layout, aircraft and controls are preserved.

Source36 was rejected before native import because its front-ray gaps produced jagged transitions. Source37 uses a continuous depth deformation, retaining12% of the original depth separation and protecting the projected boundary. All X/Z and2209boundary positions are fixed; maximum source displacement31.1141m includes submerged geometry. Source38 restores boundary shading without changing geometry/UVs. The retained source has328208vertices/654237triangles/two UV channels.

Five actual candidate views, five of22 sparse mono camera-motion samples and three fresh images were inspected. Native source/render triangles match the FBX at zero position error, UV error2.3842e-7 and normal error0.003938. Fresh buffers are byte-identical and native logs show zero unbuilt light/primitive interactions. Collision checks agree on1100rays/576hits across both roles; four isolated route sweeps are clear. These are not played traversal, continuous video or stereo evidence.

The balanced finite cost campaign is inconclusive: beach candidate medians22.467/19.281/20.875ms, deltas+5.675/-0.618/-3.235ms; close35.543/32.132/33.257ms, deltas+2.575/+0.314/-5.689ms. Equivalent stages vary substantially. Close rendering remains expensive; no speed-up, negligible-cost or headset-budget claim is made. Physical PSVR2 completion remains user-reported.

Both launchers still select the verified waterline35 package on D:, which predates this outer-face improvement. Package the accumulated accepted changes after the next adjoining-cliff work. Unreal9288 and Blender4752 are closed at checkpoint.

The evidence ZIP deduplicates identical bytes and includes an external-D fresh-readback mapping; every indexed payload was hash-verified. New large native readbacks can use the configured absolute D: storage root. Git LFS and Unreal Saved were already junctions to D:; no migration was performed. A separate verified910208664-byte temporary-readback cleanup was rejected by automatic policy review ("blocked by policy"); all twelve files remain, with no alternate deletion attempted. Current gameplay/source/archives remain intact.

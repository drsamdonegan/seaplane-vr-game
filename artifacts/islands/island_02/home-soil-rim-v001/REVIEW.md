# Larger-island tree-base cleanup

The large oval and slit-like patches on the cliff came from scanned soil attached
to tree bases. Five home-only material variants now remove those low soil patches.
The terrain, tree placement, bark shading, root fitting and foliage motion are retained.

Before — loaded H231 scene at the southern forest edge:

![Before: tree-base soil protruding through rock](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-forest-edge-v001/wide02-forest_edge_south.png)

After — same native camera, with the scanned soil charts removed:

![After: larger protruding patches removed](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/root-clean-forest_edge_south.png)

The smaller remnants and the thin projecting terrain cap remain separate work.
This is a bounded improvement; the two-island AAA goal is still in progress.

The material change covers 21 home tree groups. All original material graph nodes
and surface/motion outputs remain exact. The source records the native material
layer and retains all 189 original source objects. Six loaded native views cover
forest, beach and coast. No flight tests were run.

Source and native evidence: [source manifest](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/source-manifest.json),
[material verification](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/root-mask-verification.json),
[visual review](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/visual-review.json).

The build and integrity checks passed. Six actual packaged views were reviewed;
the normal desktop and VR launchers now select `home-soil-rim-1`. The smaller
island lagoon, arch, beach and jetty retain their accepted appearance. All native
processes are closed and all 56 protected files remain exact.

![Larger island in the delivered build](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/delivered-home_aerial.png)

Final build identity and continuation: [delivery](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/delivery.json)
and [next art work](C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/home-soil-rim-v001/NEXT.md).

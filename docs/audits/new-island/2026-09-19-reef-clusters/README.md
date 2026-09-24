# Submerged limestone clusters — working revision

The lagoon shallows now contain flatter broken limestone grouped with smaller fragments,
replacing isolated rounded stones. This improves the submerged shore detail, though some
bright stone tops and the horizontal shelf transition still stand out. Fine foliage noise
and the known arch water band also remain open. The AAA environment goal remains active.

![Packaged lagoon](packaged-reef_broad.png)

![Packaged shallow detail](packaged-reef_close.png)

![Native camera sequence](reef-motion.webp)

The 42-frame animation preserves actual native pixels and 13.373 s timing. Samples 3/20/39
were inspected; before samples 3/20/38 were inspected from 40 frames. This is sparse mono
camera evidence, not full-rate gameplay or a played taxi test.

The versioned Blender source contains 599 fractured stones in 20 groups, using 4 meshes of 572
triangles each. All 7,910 other source objects remain exact. All 172,512 transformed vertices
avoid the protected taxi strip and turn ellipse. Highest vertex -0.682304 m; no stone rises
above water. The four native mesh surfaces match source vertices and topology exactly.
Four existing HISM mesh/populations change; all 593 actor records match otherwise. Accepted
cliffs, trees, beach geometry, water/reflection, jetty, home and controls remain intact.

Source attempt 1 produced 293 stones and failed the count sanity gate; it was discarded
unsaved. A denser attempt produced 599. Interchange initially used an unexpected source
object name; the single unreferenced partial was verified and renamed without deletion.
No gate was weakened. Source and native save/reopen checks pass; no C++ or Blueprint edit.

Both launchers select `D:/SeaplaneVR-Builds/new-island-reef-clusters-1/archive/Windows`.
The previous ShorePattern build remains available. Full source/cook/archive and packaged
startup checks pass; 112 protected hashes and 7 unrelated edits exact.
Map SHA `23f95e359acd9e3c064a6bf6d50e4533c622ec55b17a40bd3ba19d3da521f83d`. Source SHA `5a7d46a7136320b0d5d1319ca182d4227b8ac17cfdaecc31db58a595dc091d75`.

Editor fixed-camera GPU medians: before 13.3289/13.3120 ms; candidate 13.3335/13.6453 ms.
Two 600-frame samples per arrangement, separate before/after runs, not ABAB. Basepass median
rises about 0.06 ms; total varies. Packaged GPU medians: reef_close 5.6525ms, reef_broad 8.1941ms, beach_detail 6.23ms.
Packaged captures are 1600 x 900 D3D11/SM5 RTX 3070 mono. No VR 90 Hz, ordinary flight/taxi or final
visual acceptance is claimed. Next: foliage readability, followed by shore integration
and eventual integrated played/headset/user review.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/reef-clusters-v001/AUTHORING.md).

# Irregular joints and chips — source prototype, not ready for rollout

Both actual detail and wider direct-control images were inspected. The repeated
rectangular pits of Cage11 are reduced. Narrow angular joints and smaller chips
are more varied, but the main cliff still reads as long flat sheets with sparse
surface cuts. The large forms need further work; no full wall or native import
is justified by these images.

The construction uses 12 larger dihedral breaks, 56 narrow joints and 90 small
chips, with irregular five-sided supports and varied orientation. Each cut
retains Cage11's relative boundary/depth envelope. Maximum observed erosion is
0.428428 m; observed outside-support change is zero. The control has 36,704
vertices and 70,069 triangles. It is an open, unfitted prototype.

Saved-object readback matches the intended float32 vertices and triangle indices
exactly, but exposes **two zero-area faces after float32 serialization**. No
geometry pass is claimed. Those microscopic cut intersections need conditioning
with area/winding/shared-edge guards before any full-source integration. The
double-precision builder reported 8.91e-16 square metres of discarded chart area;
neither this nor the partition statistics proves complete watertight topology.
The saved object hash is
`88a7c8385c9dd7d27f1ac8c4443b1df9e9bcb6f249eeead991e1e0b3e4d93d2e`.

Next: change the primary bed layout so its exposed ledges end at staggered
fracture boundaries, forming irregular adjoining masses rather than applying
more isolated pits to continuous sheets. Prototype a small explicit connected
network of those masses with the same detail/wide cameras first. Keep the planar
front and bounded-cut lessons; do not repeat pit-density/depth tuning unchanged.
The full wall must still fit exact shore/top/external controls, preserve roots
and routes, rebuild shared closure and pass saved/native checks.

No canonical source, approved plant or Unreal asset changed. Each render reopened
clean c26. The controller and complete study history are
`gates/mcp/aaa03-cliff-cage-source-5`; GAME-STATE owns the resume action.

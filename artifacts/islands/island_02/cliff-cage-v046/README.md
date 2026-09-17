# Profile studies46

Temporary Blender MCP studies from saved45; no46 blend or native asset. All three
studies restored45 clean (SHA d587dd009a6a2d453e521ef4e5f1ecce6db52f0bb1e79489814165c3d323eb7a).
The six detail/context images were actually viewed against45 and compact reference6.

- `shallow`:45 bed relief scaled to45%. Cleaner but still long plank-like shelves.
- `runout`: shared continuous bed boundaries, finite runouts, reduced fracture depth.
  Quieter grooves, but insufficient angular variation.
- `fractured`: adds continuous piecewise-planar variation within/between beds. Preferred
  direction and saved as47. Shorter ledges read better, but the rectangular treatment
  boundary, coarse neighbouring rock and some stepped joints remain unresolved.

`boundary-continuity.json` samples2700 bed-edge points at ±1e-7m in Z. Parent45 maximum
jump0.137422m, shallow0.061840m, runout0.000000519m. This isolates the old Gaussian
erosion's nonzero boundary values; the new erosion subtracts its interpolated endpoint
values. It is finite sampling, not global geometry or visual proof. Fractured uses the
same shared endpoint construction; its added triangular value fields are continuous.

All studies retain45 topology, YZ and all vertices outside its new remesh vertices.
Temporary clay meshes omit UVs and cannot qualify complete asset attributes. Source47
instead copies45 meshes and preserves their attributes. All imagery is actual Blender
clay rendering; trees are hidden for geometry review, not removed from the source.

Shallow/runout encoded smooth-normal maxima exceed the0.1degree source guard on at
least one sector. They are study evidence, not qualified sources. Fractured04/05 maxima
0.069462/0.065931degree pass, with final fan deviation<25degrees. No tolerance changed.
The chosen study NPZ hashes are pinned in47/config.json.

# Continuous fractured bedding47

Saved/reopened Blender source SHA
`f741542402e94356b694761280c7d5ede184ffa5523d89acdec233413a3417a0`.
Immediate parent45 SHA
`d587dd009a6a2d453e521ef4e5f1ecce6db52f0bb1e79489814165c3d323eb7a`.
Chosen46 `fractured` study inputs are hash-pinned in config.json.

47 replaces abrupt bed-edge erosion with a continuous profile and shorter angular
ledge runouts. Only33013/26059 vertices introduced by45 change in X; all YZ, topology,
UVs, material roles, reference/provenance attributes, boundary/cap geometry,840poses,
822plants and838otherobjects stay exact.04 has194234triangles;05 has247318. The
441552triangle total is unchanged from45. Preserved unused historical vertices are
excluded from native export correspondence, not silently discarded in the source.

The saved source passes scope/822root checks, local delta, closed oriented topology,
shared/external cap checks, float32 centimetre precision and flat/bounded smooth normal
readback. The finite crossing screen reports0nonadjacent tested pairs after exclusions;
it is not a global intersection theorem. Flat errors04/05:0.033742/0.053582degree;
smooth intended errors0.069462/0.065931; intended face deviation<25. No guard changed.
The encoder calibration fallback was not used: both sectors passed at iteration0.

The topology helper wrote a complete passing proof but its MCP wrapper then rejected
a None return value. Added an explicit return without changing geometry, proof or
thresholds; `topology-wrapper-note.json` in source31 records this transport error.

Three actual saved-source clay views were inspected. Remaining art defects include
the rectangular transition to coarse adjacent rock, long surviving ledges, locally
stepped fracture edges and inconsistent treatment across the lagoon.47 is a working
candidate, not final AAA acceptance or a production promotion. Actual Unreal evidence
and the final preservation receipt belong to the linked audit/GAME-STATE checkpoint.

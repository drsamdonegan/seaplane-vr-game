# Normal representation in candidate49

Blender5.2.1 LTS was measured in the actual authoring process. The legacy
`normals_split_custom_set` path created an `INT16_2D` corner attribute. Two new
corners decoded0.222090 and0.116266degrees away from their fixed intended targets.
Corner rotation, iterative input compensation and centroid subdivision did not
resolve the errors. Their failed attempts are retained; the subdivision is absent
from the final candidate.

The final source uses a `FLOAT_VECTOR` `custom_normal` attribute on the `CORNER`
domain. Geometry, corner order and intended targets remain unchanged. Independent
save/reopen readback is exact; measured intended error is below0.000003degrees,
with the original0.1degree guard and25degree fan-deviation bound retained.
Native FBX import must independently pass its1degree correspondence check.

Primary implementation inspected:
[Blender mesh normal implementation](https://raw.githubusercontent.com/blender/blender/main/source/blender/blenkernel/intern/mesh_normals.cc).
This source supports float vector corner normals and retains the legacy compact
fan-space setter. Runtime readback and export checks establish this candidate's
actual behavior; inspecting upstream source alone is not a compatibility test.

The initially saved source consumed one original04 end-cap face. It is rejected
and preserved under `rejected-cap-selection`, not the current working source.
The final cap-safe selection explicitly excludes both original end-cap masks.

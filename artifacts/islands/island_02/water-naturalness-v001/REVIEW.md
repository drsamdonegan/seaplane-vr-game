# Two-island exterior water

NI-D15 remains the task: beautiful, natural environments on both islands, using
the references as art direction. No flight tests. This is an environment increment,
not final AAA or headset acceptance.

References1 and4 were re-opened during review. Their broken highlights and varied
open-water ripple scales guide this pass; their continuous turquoise-to-blue
shore transition is still not met at the old home entrance seams. The wooded
limestone composition, current cliffs and sheltered lagoon remain the basis for
further work rather than being replaced by this water increment.

The accepted change is `waves` in trials.json. It changes only Custom17 code in a
versioned copy of the current shared water material. The previous exterior wave
layer faded away before reaching the home island and used long, visibly coherent
directions around the compact island. Six crossing families now serve both seas,
with varied wavelengths, directions, phase warp and broken amplitude packets.
Each frequency keeps derivative filtering. Both lagoons have shelter masks; the
entire original shore/lagoon tail is byte-identical.

Original textures, reflection cubes, depth, opacity, colour, cliff light, material
settings and instance parameters are unchanged. The map changes one GEN_Sea
material binding. All other observable fields of all 677 actors are exact.
Both new native material packages and the map were explicitly saved and reopened.
No shader compile errors. Five persisted native views were actually reviewed.

The old home entrance seabed triangles remain visible. Diagnostics are retained
to avoid repeating failed experiments:

- Removing foam leaves the triangles unchanged.
- Removing macro normals removes regular distant waves but not the triangles.
- Full opacity removes triangle brightness but destroys shallow clarity.
- Actual ray length reduces brightness but retains outlines.
- Actual depth changes bright triangles to dark triangles.
- Continuous legacy atlas column plus stronger deep extinction produces a much
  worse rectangular dark band. Rejected.

All optical and temporary visibility experiments were restored before save.
`graph-final.json` proves only Custom17 differs from the original graph. Nothing
from author-optics.py, home-column.hlsl or home-extinction.hlsl is in the saved
material. Those files document a rejected experiment, not the delivery recipe.

Six actual packaged scenery views and nine samples from three timed sequences
have been reviewed. Thirty temporal frames are retained. This is sparse mono
evidence, not continuous stereo or performance acceptance. Build, source/cook and
full archive integrity passed; runtime exited0; both launchers select
water-naturalness-1. Original packages and19unrelated files remain exact.
The known home seabed triangles are still present. NEXT-ART.md owns their repair.
Two old source directories were moved into existing D storage to recover space;
every byte and original path remains verified. All native owners are closed.

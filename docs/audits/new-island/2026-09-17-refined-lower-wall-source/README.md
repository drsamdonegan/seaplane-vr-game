# Refined lower limestone — source61

Source61 is a saved, reopened **candidate for Unreal comparison**. Source59 remains the
qualified working base; production is still V35/C26. This is local art progress, not
whole-island AAA acceptance or a new playable package.

## What changed

The close lower wall inherited a conspicuous coarse grid and a shelf where the previous
revision blended in above8m. Study60 subdivides the lower field to0.25m, compresses the
inherited facets, and continues the limestone bedding through that transition. The two
changed sections now contain1,005,188 triangles, compared with801,186 in59 (+25.5%).
The exported meshes use only referenced vertices; historical bookkeeping stays in the source.

A small waterline repair blends back to the screened coarse field inside a1.5m radius.
Its largest additional movement is4.7879cm. This resolves three detected intersections;
it does not alter the geometry checks or the remainder of the finer surface.

## Actual visual review

Twenty-four source clays were rendered and actually inspected: baseline59, unfold,
shear, compressed, fine-alternate and fine-collar, each at context, foot, right and wide.
The last four are the selected61 geometry and normals. Plants are hidden and lighting
is neutral clay; these are supporting source views, **not Unreal acceptance evidence**.
The camera positions/targets are repeatable with a40mm Blender lens. Native FOV was not
independently matched.

| Previous59 | Selected61 candidate |
|---|---|
| ![Lower wall before](baseline59-foot.png) | ![Lower wall candidate](fine-collar-foot.png) |
| ![Context before](baseline59-context.png) | ![Context candidate](fine-collar-context.png) |
| ![Wide before](baseline59-wide.png) | ![Wide candidate](fine-collar-wide.png) |

The candidate continues the lower beds through the previous shelf, and the local repair
shows no spike in these views. The gain is local. Regular triangular/grid facets remain
visible close up; the right neighbour, unworked upper/left panels, vertical cuts, scan
repetition, waterline and beach remain unfinished. The new mesh cost needs native review.
Reference6 remains the target for layered, fractured limestone with natural ledges.

## Rejected studies and useful findings

- Unfold moved Y/Z around separately frozen precision slivers:848crossings and visible
  spikes. Do not repeat that method unchanged.
- Shear and compressed retained valid geometry but exposed coarse0.5m facets; neither
  was selected for a saved candidate.
- Fine subdivision initially made precision slivers. Link-safe collapses remove only
  newly inserted endpoints, preserve original vertices, and retain immediate59 face
  lineage within0.5mm. Trying both directions when both endpoints are new removes the
  residual collapsed triangles without relaxing checks.
- Fine-alternate still had3crossings near one waterline fold. Fine-collar resolves them
  with the explicit small blend described above. Rejected results remain archived.

## Saved-source checks

The source was explicitly saved and reopened. Independent readback checks actual arrays,
UV/material mapping, historical bookkeeping, intended normals, boundaries and topology.
The pair has1,050 identical shared boundary edges, forms a closed consistently wound
surface and has no source/native-centimetre collapsed triangles or detected proper
intersections. External faces have zero deformation and zero lineage reconstruction error.
The maximum current parent reconstruction error is0.498915mm. The finite intersection
screen excludes shared-vertex neighbours and coplanar containment; it is not a global
nonintersection theorem.

All840 object poses and838 other objects remain exact, including all822 plants. All822
root-support controls pass. Intended smooth normals retain the14degree face deviation
limit; all877,504 declared smooth faces pass saved encoding checks. No C++ or Blueprints changed.

`refined61_*` owns the current immediate59 face/barycentric lineage. `conforming57_*` and
`broad59_*` are preserved historical metadata. Do not use the unused same-topology60
helpers (`save-candidate61.py`, `review-saved61.py`) for this refined mesh.

## Next

Compare61 against59 in fresh native27 using actual lit context, foot, wide, right and
detail views. Check exact imported triangles, normals and1,050 real shared edges; run
fresh source contact expectations, root/route/jetty regressions, then judge whether61
merits becoming the working base. Do not copy59's contact-owner exceptions blindly:
any native identity discrepancy needs a fresh triangle/precision proof for61.
Save and restore canonical native state, preserve both old launch selectors, and continue
the broader cliff/shore/water/beach/jetty/light/motion/performance/package work. The user's
requested replacement of589 bulky trees is already complete (233 retained,822 total).

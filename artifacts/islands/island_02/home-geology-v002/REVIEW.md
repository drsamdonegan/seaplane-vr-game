# H199 — rebuilt home coast, held for boundary integration

NI-D15 remains authoritative: beautiful natural environments on both islands;
the smaller island is the visual benchmark. No flight testing was performed.

The new wall replaces the old interior topology with a regular coastal surface.
Its final study uses the same archived `cliff_side` limestone displacement source
and sampling implementation as the smaller island. It has 323,060 vertices and
641,505 triangles. World-height rows remove the jagged skew that appeared when
each row followed the uneven crest. Source clay and three paired Unreal views
(coast, close coast, aerial) were inspected.

The in-engine comparison has finer, more varied limestone relief and reduces the
oversized rounded shelves across the lower wall. It is **not ready to ship**:

- A new thin visible gap follows the waterline. Ray samples at -4.5 cm do not
  reproduce the original irregular boundary, which reaches about -35 cm.
- The upper transition is unresolved. Some large creases already exist in the
  baseline; the candidate does not repair them and its sampled crest is not an
  exact connection to the surrounding terrain. Do not attribute all upper defects
  to the candidate or claim the joins are verified.
- End integration, matched collision and LODs are unfinished. Current relief is
  still soft in places. These are source/native review images, not a delivered build.

The preview used nine hidden original render sectors and one temporary actor.
After review, the original world was restored exactly, the unsaved imported mesh
was deleted, and the map reloaded with the same 674 actors. Editor4328 closed
normally, exit0. Blender15216 was saved/reopened clean and then stopped by its
verified process identity, exit-1. Neither process remains. The temporary script
dispatcher was restored exactly. `native.py` is closed-guarded.

The playable package remains **home-canopy-beauty-1**, including the previously
delivered water, gentler reflected cliff light, beach/coastal details, varied
canopy, clearings, rocks and shrubs. H199 changes no production map or package.

## Useful engineering correction

The FBX now contains explicit centimetre vertices. Native mesh bounds and all
641,505 imported triangles match at actor scale1; this corrects H198's preview-only
scale100 workaround. `export.json` records source and export hashes.

The first source study had continuous bands and skewed strata. Trial2 softened
the base but retained row skew; trial3 corrected row heights. Final trial4 reuses
the smaller island's measured limestone instead of the earlier coastal scan.
Earlier trials remain locally preserved under trial-01..03 and are not accepted.
Large intermediate blends/FBXs/NPZs are local D-backed studies, listed in
`local-source-manifest.json`; they are not new runtime dependencies.

`profile-input.npz` is the exact retained angle/radius/height input from author.py's
first sampling pass. `refine.py` was changed after authoring only to read that
compact, array-identical input instead of the larger trial-01 geometry NPZ.
This does not imply a second rendering or a different saved source hash.

## Next action

Continue with boundary integration, not more changes to the fracture recipe.
`boundary-diagnosis.json` and `original-perimeter.npz` retain the original directed
perimeter: 1,092 edges, each walked once, one dominant 1,042-edge circuit and ten
smaller circuits. Four junctions have two outgoing edges. Inspect touching points,
small circuits and projection overlaps before using them as triangulation polygons.
The first naive degree-two assumption and first directed-walk implementation were
diagnostic failures; the current report makes no manifold/triangulability claim.

Use those actual 3D edges to retain or build conforming shoreline/rim/end collars,
then connect the new wall interior. Do not reuse the ray-sampled top/bottom as an
exact boundary, conceal gaps by broad scene changes, or ship mismatched collision.
After a joined source passes close clay review, repeat the same Unreal cameras,
then finish appropriate LODs and matching static collision before saving.

An additional read-only finding: all 18 home broadleaf groups end at 220,000 cm.
This explains the missing forest beyond 2.2 km. Their existing distant LOD screen
thresholds include disabled levels. A future canopy silhouette pass needs a useful
low-detail representation; blindly extending thousands of detailed trees is not
the intended fix. `foliage-inspection.json` records the native settings.

NI-AAA remains active. No new user visual approval, final AAA quality, packaged
delivery, collision acceptance, or performance result is claimed for this study.

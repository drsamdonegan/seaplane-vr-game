# Explicit geological face cage — authoring prepared, not run

This source-only candidate freezes the preceding coplanar macro cage and graded
bedding layout, then constructs their actual piecewise planar intersections.
It is not a saved island, closed wall, collision pass or visual acceptance.

`build-cage.py` produced 2,663 control vertices, 5,006 triangles and 2,583 intended
geological faces. Partition area error is at most 1.14e-13 square metres; no small
chart area was discarded. Intended face plane error is at most 3.72e-14 metres.
`verify-cage.py` independently compared 55,471 finite samples with the analytic
construction: no missing owners, maximum position error 8.80e-14 metres.
These are finite control-surface checks, not final wall topology or art proof.

`base-cage.npz` and `layer-layout.json` are frozen inputs with hashes in
`cage-build.json`. `evaluator.py` uses a spatial index for the fine cage.
`clip-creases.py` clips the existing wall along exact face boundaries. The prepared
author integrates that clipping, local mesh conditioning, reconstructed shared caps
and explicit geometric normals for altered flat faces. Unchanged normals, source
heights, low shore, external boundaries and all plants retain their existing guards.

At this checkpoint `author.py` has **not run**. No candidate `.blend`, export,
Unreal asset, gameplay result or before/after native comparison exists.
Fresh canonical c26 source inspection passed, then Blender closed cleanly.

Next: launch the official Blender MCP with canonical c26, inspect it, then invoke
`v7-author` through `gates/mcp/aaa03-cliff-cage-source-3/invoke.py`. Preserve any failed
receipt. After successful save/reopen, run join, geometry, roots, planarity, normals
and exterior checks; inspect actual detail/wide clay views before native import.
Only judge improvements from actual views. Preserve canonical V35/c26 unless the
candidate earns retention. GAME-STATE remains the authority for live ownership.

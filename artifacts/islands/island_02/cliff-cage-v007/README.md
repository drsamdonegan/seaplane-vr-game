# Explicit geological face cage — tested foundation, no production rollout

This candidate freezes the preceding coplanar macro cage and graded
bedding layout, then constructs their actual piecewise planar intersections.
The completed wall and native trial are preserved here. The production island
remains unchanged; the trial does not meet the visual target.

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

Author attempt7 saved and reopened `DriftwoodCove_CliffCage.blend`, SHA256
`00100c8e2270803fbc474fac8eba1d20c65766eaa8f504edb5ec985e12926196`.
The two closed positive-volume solids have 289,708 triangles, with 7,584 identical
opposite shared cap faces and 328 matching boundary edges. All 822 plants, 840 poses,
838 other objects, original heights, low shore and external caps remain exact.

Independent saved join, roots/scope, selected face planes and finite geometry checks
pass. The intersection screen found no nonadjacent candidate pairs; it is not a global
intersection proof. All four actual matched detail/wide clay images were inspected.
Jagged spikes are removed, but straight bands, large planar blocks and unfinished
perimeter blends remain. This is a source foundation gain, not finished limestone art.

Two FBXs and 48 first-hit contact rays are exported. Native import matches all
source positions exactly. All 549,549 corrected normal corners match within
0.367992 degrees. All 48 contacts, seven route sweeps, static jetty, 822 plants
and protected home state pass. These checks do not establish dynamic water,
motion, performance or final art quality.

Nine actual native images were inspected. Jagged spikes are removed, but the
replacement reads as large angular panels with long straight bands. Perimeter
blends are unfinished. Preserve this connected geometry/normal foundation for
further shaping; do not roll it out unchanged. See the
[native comparison and next art action](../../../../docs/audits/new-island/2026-09-16-explicit-cage-native/README.md).

Serial MCP restored the full canonical world, archived the six owned trial
packages in `native-packages`, checked external references and removed them
from Content. All 2,778 prior packages remain exact. Blender17944 and Unreal3700
closed normally. Canonical V35/c26 remains the production scene.

See [source repairs and limits](SOURCE-REVIEW.md) before changing the clipping or
conditioning code. Preserve the failed attempts; do not repeat the diagnosed errors.

# Local submerged shoreline transition

The tested limestone/sediment transition removes the long pale straight-edged strip
from the east-flank preview. This is progress within NI-AAA. The repaired shoreline,
matching depth map and four new material packages remain an unbound integration candidate;
the canonical saved scene is still V31/c22 with all 822 approved natural plants.

| View | Previous materials | Shared submerged transition |
|---|---|---|
| Close east flank | [Before](before-flank.png) | [After](after-flank.png) |
| Beach toward entrance | [Before](before-beach.png) | [After](after-beach.png) |
| Whole island | [Before](before-aerial.png) | [After](after-aerial.png) |

The [water-hidden result](hidden-flank.png) confirms that the material interface itself
now blends; the improvement does not rely on hiding it beneath the water surface. The
matching depth map and exact two ShoreCap_V2 meshes are held constant in these comparisons.
The remaining shore banks, broad smooth cliff faces and repeated beds still need art work.
The whole-island difference is subtle because the study affects one short shoreline patch.
Early foliage texture streaming differs in the first close baseline; no pixel-exact dry
image comparison or changed tree model is claimed.

The camera traversal produced only four sparse mono frames, from 3.0 to 25.3 seconds. All four were
reviewed and show the softened underwater join from changing angles. This is limited
camera evidence, not continuous footage, played taxi, stereo or user acceptance.

## Material scope

Two copied parents and two instances in ShoreTransition_V1 add the same world-aligned
gravel/mineral appearance on six slots of sectors 03/04. An irregular, bounded underwater
mask fades between the existing surface and a shared bed; it is zero above the water.
Original graph nodes, material settings, instance parameters and other outputs compare
exact to their source. No geometry, collision, plant, lighting, route or jetty mutation
is part of this material study. Full observed world comparison permits only those six
bindings in the already-qualified cap/depth preview.

Limestone uses world normals; the retained sediment uses tangent normals. The shared
world normal is converted for the sediment copy without changing its original graph or
normal-space setting. The initial inspection correctly rejected an assumption that both
used world normals. That failed inspection and its helper are preserved.

The first compile passed for limestone but failed for sediment with D3D11's 16-sampler
limit. A read-only partial-asset inspection preceded repair. Only the four added texture
samples per candidate were changed to reuse the existing gravel texture sampler states.
Both now compile clean: limestone 11 samplers/2119 reported pixel instructions, sediment
16 samplers/2029. These compiler statistics do not establish VR performance.

The initial depth replay failed its exact 1024px size check while loading the texture.
The helper now finishes existing async texture compilation before the unchanged exact
size check; replay passed. No depth image or saved water asset changed. The initial
failure did not record the returned dimensions, so no particular placeholder size is
asserted. All failures and executed versions are retained in the raw evidence.

## Validation and continuation

The underlying geometry/depth checks pass: exact two meshes and sections, 48 shore
contacts, 822 roots, seven route sweeps, 16 jetty contacts, 529 home actors and 1697
protected home packages. The material preview changes only its six declared slots.
Rendering measurements and final closure are recorded in the companion reports.

Six material bindings were restored first, then WaterV5, then the complete saved map.
Exact full-world/map and822-root restoration passed. Map SHA256 remains
`a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e`.
Unreal1388 closed normally; its close receipt preceded the expected HTTP ReadError.
The exit log and fresh empty editor/process/8000/9876 inventory confirm closure.
There is no pending capture or native mutation, and no candidate map was saved.

Six balanced 240-frame stages per view compare only the six material bindings. Candidate
GPU medians are 9.665–9.725 ms close and 9.805–9.828 ms aerial. Paired changes are
+0.084/+0.169/+0.138 ms close and +0.065/+0.057/-0.035 ms aerial. The first and last five
frames of each stage are omitted from the summary, leaving 230 measured frames per stage.
Both runs restored camera, game view, CVars, editor throttle, exact world and package
hashes with no restoration errors. These are mono D3D11 SM5 editor measurements; both
material sets were resident, so they do not quantify added asset memory or VR cost.

Next integrate the qualified ShoreCap_V2 + ShoreDepth_V1 + ShoreTransition_V1 combination
into a complete versioned terrain/canopy/water checkpoint, after reviewing the measured
cost and final receipts. Preserve unchanged 16 terrain meshes and all plant models/poses,
the explicit corrected cap-normal fans and exact source/native connectivity. Do not
rebuild this boundary or rerun the old depth-only comparison. Finish the remaining shore
geometry and broader reference-matching geology after retaining this local improvement.

The active goal still requires stronger geology, shoreline/beach/jetty/camp finish,
moving gameplay review, final rendering budgets and current packaged/user-reviewed delivery.

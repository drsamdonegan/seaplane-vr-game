# CanopyVolume01

Continues the accepted CrestWaves scene from d7b9ee1e. Ten copied leaf materials add
an instance-local artistic crown shading gradient, evaluated per vertex and interpolated.
The centre is at normalized mesh bounds(0.5,0.5,0.72), radii(0.5,0.5,0.36). Interior
base/subsurface colour is multiplied by0.62, smoothly returning to1 at the crown exterior
and upper tips. This is an approximation to foliage layering, not measured physical AO.

PreSkinnedPosition supplies mesh-local positions; Bounds uses MEILB_INSTANCE_LOCAL.
Both near leaves and source-derived far boughs receive the same smooth field. Six new
nodes per material; all original nodes/settings, leaf mask coverage, normals, specular,
roughness and geometry remain.39leaf bindings on21groups/1,162plants change. Scope proof
reconstructs all593actor observations with only these bindings and one sea material change.

Reflection09 is a fresh offline1024cube of this canopy; the temporary capture actor is
removed. The copied CrestWaves water graph and instance values remain exact, with only
its cached texture pointer changed. Accepted cliffs and beach geometry/materials untouched.
The source remains DriftwoodCove_ReefShelf01.blend with separate CrownLOD01 tree authority.

Inspect saved-manifest.json for exact source/map hashes. JourneyBeforeCanopyVolume.umap.rollback
is the prior map. Prior materials and prior package remain available for rollback.
Native edits are made only through serial official Unreal MCP via native-pilot.py.

Review: matched aerial, canopy and leaf views plus3/22/42of44native motion frames from
both variants show subtly deeper crown interiors. Fine leaf noise is still open. ABAB600frame
GPU medians21.0872/21.43335/21.18945/21.47790ms (A=original,B=candidate),839draws each.
Approx0.32ms/1.5% additional GPU time in this dense mono editor view; not a VR claim.

First preparation stopped on the VertexInterpolator input name: inspected native input
is VS, not Input. The unassigned partial was removed with the official asset API and
rebuilt successfully. Early high-res screenshots were delayed; no editor crash occurred.
The first missing canopy request was replaced by the completed before-canopy-2 capture.
Engine CustomDepthWorldUnits buffer-visualization shader emits a preexisting D3D11 fallback
warning during high-res screenshots; retained leaf materials compile without errors.

NI-AAA remains active. Neither this pass nor camera/CSV checks establish played arrival,
stereo performance, final reference match or user acceptance.

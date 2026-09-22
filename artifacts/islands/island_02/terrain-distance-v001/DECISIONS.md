# AAA135 — distinguish full-resolution geometry from aggregate LOD bounds

The first generation operation failed its aggregate bounding-box equality check.
Keep that failure. The generated asset remains unassigned and was not saved by it.

Fresh inspection measured outward changes of 0.61/0.52/0.34cm at the minimum bounds
and 0.26/0.73/2.06cm at the maximum bounds. All original bounds remain enclosed.
The separate full LOD0 render fingerprint is exactly equal for all five sections:
positions, indices, normals, UV0, tangents and vertex colours. The collision source
is still LOD0, with the same complex-as-simple and double-sided settings. Therefore
the bounds difference is not evidence that the accepted close-up mesh moved.

The original equality check conflated original LOD0 geometry with bounds covering
all newly generated LODs. For unassigned candidate qualification, require exact
LOD0 data and collision settings, original-bounds containment and the exact measured
aggregate bounds from partial-inspection.json. Do not silently relax a numerical
tolerance or claim aggregate bounds are identical. Record this corrected criterion
in the candidate manifest and retain the failed generation receipt.

This only permits saving and visually testing the candidate. It does not establish
acceptable error across the reduced surfaces or certify collision behavior after
integration. Render UVs, silhouettes, depth-atlas agreement, moving transitions and
same-camera performance still require review before any promotion. Reference images
are not to scale; acceptance remains the approved native island's visible shape.

# AAA144 integrated shoreline candidate

The candidate combines H141 source bbca346d, H142 matching bathymetry and392 stone
height adjustments, H143 depth450 materials, and a new versioned three-LOD mesh.
It is ready for the production save/package stage, not delivered or finally accepted.

ShoreDistance_V1Trial/SM_Island02_ShoreGrade01 has3045530/1522764/761382triangles
and the current2.0/1.5/0.85screen thresholds. All five LOD0 sections retain exact
positions, indices, normals, UV0, tangents and vertex colours. Collision remains
complex-as-simple on LOD0 with identical body settings; default materials/build
settings match. Reduced LOD render UVs were read and verified finite/nonconstant.
The mesh-description UV-count API reports0 for generated LODs, as in the prior
accepted distance mesh; actual render UV arrays are present. Aggregate bounds expand
by at most2.062cm and enclose the source; this does not bound every reduced vertex's
error. Shape/transition acceptance is based on native visual review, not bounds alone.

The long native reduction completed in the same owned editor, without a duplicate
job. After exact LOD0 fingerprints and render UV checks the asset was explicitly
saved. The first apply stopped at a source-tag assertion: Unreal's duplicate did
not retain SeaplaneVR.SourceFbxSha256. A read-only partial-apply audit proved all
scene changes were exactly the declared terrain/water/material/stone changes and
the source tag was correct while the candidate tag was empty. The canonical world
was restored, the verified tag written to the candidate and the candidate resaved.
The strict source-tag assertion then passed on a new apply. Keep the failure and
recovery receipts; no geometry check was relaxed.

The complete625actor scope comparison passed: terrain mesh, two sediment material
instances, water atlas instance and392stone Z values only; all other observed fields
are exact.4644berth sweeps clear with2positive controls;10arch/turn/offshore sweeps
clear with2positive controls. These are static editor checks, not played arrival,
boarding, dynamic jetty behaviour or headset acceptance.

Beach-to-water and overhead native screenshots were opened.42moving camera frames
from120m to520m altitude were retained; frames000/014/028/041 were opened. Lagoon
colour, cliff shape and canopy remain coherent in these sampled views. This is
sampled transition review, not proof of continuous smoothness or every LOD switch.

The overhead ABA timing capture has600frames per phase. Median GPUTime is12.9059ms
original,12.96375ms candidate,13.2222ms original. Median frame time is12.95875,
13.0163,13.278ms. Candidate median lies between the two baseline observations;
no meaningful speedup claim. Raw captures contain extreme timing spikes (GPUTime
up to6961.9692ms, frame up to806.6759ms), so they do not establish clean pacing or
VR90Hz. Shader-pass samples show scene rendering, but editor timing and startup/
query effects are not isolated. Use current packaged measurements for delivery.

An initial filesystem stage name collided with historical shore-integration-v001.
Three overwritten tracked helper files were restored byte-for-byte from HEAD,
and24new files moved to this unique shore-delivery-v002 stage. The old stage is
Git-clean. No Unreal call or asset mutation occurred before that recovery. The
new router prefix is SHORE_DELIVERY2; the historical prefix remains intact.

Next: reuse this saved mesh and the eleven existing candidate assets. Do not
regenerate LODs or repeat unchanged source fingerprints. Complete production
save/reopen with an exact625world check and rollback, using source bbca346d and
the new package/material bindings in the production manifest. Cook/package and
inspect the affected beach, overhead, approach/arch and waterline views with
actual moving review and frame measurements before changing both launchers.
Retain canopy-distance-1 as rollback. Final user visual acceptance, genuine played
arrival/berth and stereo performance remain open; NI-AAA stays active.

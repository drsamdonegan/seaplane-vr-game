**AAA104 — finer cliffside shrub candidate reviewed; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA103 checkpointa8699e80 delivered23 smaller ledge trees.
H104=artifacts/islands/island_02/shrub-detail-review-v001. Actual close comparison identified
the coarse automatic shrub as its existing intermediateLOD2:48 large bough cards. Positive
HISM forced model1/2 selectsLOD1/2 directly inUE5.8; regular static-mesh semantics differ.

ShrubSprays01.blend ac04d9f5 saved/reopened through Blender19648. Three variants replace
onlyLOD2foliage with2437 small cards selected from the original2437sprigs, one plane per
sprig, with cyclic plane selection. LOD2 now8285triangles versus3513original and22874near.
Its3402woodtriangles are exact; sourceLOD0/1/3 arrays remain exact. No textures changed.
Three ShrubDetail_V1Trial native duplicates imported onlyLOD2; source/native oriented
triangle bijection passes. NativeLOD0/1/3 buffers, bounds/build/screens/materials exact.
Native17328 reviewed sixmesh assignments across1009plants, preserving exact625actor
world apart from those references. Fresh8680 verifies all saved asset buffers/settings
and the actual close image. All editor/Blender owners and listeners released.

Actual close/inner/aerial views improved fine leaf scale and retain broad composition.
Motion39frames captured;004/020/037 actually inspected, not a full temporal/stereo proof.
ABAB600frames/phase GPUmedians17.6117/17.6727/17.5733/17.68995ms; added+.061/+.11665ms.
Raw maximum FrameTime751.0311ms/GPU719.9428ms occurred in first baseline phase and remains
unresolved; later phase maximaFrameTime21.654/22.394/21.332ms. Same near camera/editormono,
not90Hz, VR, full-scene cost or gameplay acceptance. No hashing overlapped timed capture.

Candidate retained FOR INTEGRATION; production map530337ad/BuiltData148e438f and both
new-island-cliffside-growth-1 launchers remain unchanged. Current playable includes the
delivered moving cliff caustics, beach stones,23 smaller trees,15coastal rocks and short
rickety18.5m jetty. All prior work and unrelated combat files preserved.

Next: integrate candidate.json sixmesh references with rollback, save/reopen production,
review affected close/broad views and package/current runtime before selecting new build.
Reuse saved3assets and source; do not repeat diagnostic forcedLOD or source authoring.
Measure broad runtime cost and retain raw tails. This helper deliberately has no promotion.
Then continue coherent shrub/shore grouping; repeated isolated silhouettes and beach grass
remain unfinished. NI-V56-BED-01 entrancecontrast, initialstreaming, playedarrival/taxi/escape,
stereo budgets and final user review remain open. FullAAA01..08 goal stays ACTIVE.
Read H104/AUTHORING.md and docs/audits/new-island/2026-09-22-shrub-detail/.

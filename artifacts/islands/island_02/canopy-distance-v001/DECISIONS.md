# AAA137 geometry trial decisions

Original LOD1 contains 9,891 triangles; LOD2 has 8,116. Render signatures establish identical distant leaf and twig sections. Copy lower authored wood into held LOD1 while keeping screens [1,.3,0,0], original LOD0 and all materials. This introduces no extra far transition.

The initial vertex-color assertion assumed a color overlay. Official UE5.8 GeometryScript reports false when none exists. Compare absent overlay state explicitly; never manufacture colors or skip a valid color payload.

The first rebuild changed aggregate bounds while preserving explicit positive/negative extensions. Partial receipts retain measurements. Bounds are recalculated by PostEditChangeProperty/CalculateExtendedBounds using cached mesh-description bounds when available. Reset the copied positive extension then restore it to settle this state, then measure any correction and preserve the original bounds to the existing 1e-6cm comparison. Do not relax that comparison or geometry-buffer equality. Candidate-only corrections must stay nonnegative.

The preliminary arbitrary <5cm correction guard was based on the first tree, whose original extension is <4cm. Variant A04 already has an original +Y extension of 5.09288387298584cm, and its transient rebuild discrepancy is 5.042892456cm. Use the actual original/copy extension maximum plus .001cm roundoff as the guard rather than a fixed5cm. This does not relax final bounds or leaf/near geometry equality. Record corrections individually and verify saved copies in a fresh editor before any production adoption.

Failures: aaa137-prepare-1 absent-overlay assertion before mutations; prepare-2 transient bounds, recover-1 used unsettled bounds; prepare-4 A04 guard; prepare-5 attempted while A04 remained dirty and was refused. All were unassigned copies, saved world and production assets unchanged.

Recovery3/4 exposed a Python Unreal struct-wrapper alias: retaining the positive extension object then writing zero changed the retained wrapper too. It was not a numeric value snapshot. Recovery now explicitly copies numeric XYZ from the original asset into a new Vector when resetting candidate bounds, and gates the final correction against original extensions. Production still untouched; partial4/5 receipts retain zero-extension candidate state.

## Timing and counter interpretation

First ABA run GPU medians original12.7064/candidate12.3073/original12.64055ms: candidate -2.889% versus original mean; baseline drift .520%. Candidate GPU p95 14.1506ms is higher than first original13.0938, lower than final original14.5706. FrameTime p95 improves, but this is not stable-tail/90Hz acceptance.

Because RHI/PrimitivesDrawn remains ~12.55M, a fresh editor repeat was required instead of accepting a single median. Editor984 reloaded all18 saved copies and verified all four render buffers and exact metadata/bounds. BAB run also checks complete world/mesh assignments after each4second warmup. Candidate12.4047/original12.8162/candidate12.3228ms: candidate mean -3.530%. Candidate GPU p95 14.3503/12.8543 versus original13.4902; tails variable. No claim of stutter-free/headset performance.

The local official UE5.8 source documents a relevant counter limitation: Runtime/Windows/D3D11RHI/Private/D3D11Commands.cpp line1173 RHIDrawIndexedPrimitiveIndirect calls RHI_DRAW_CALL_INC, unlike the direct indexed draw at1133 calling RHI_DRAW_CALL_STATS. Runtime/RHI/Public/RHIStats.h line137 shows INC increments only draw count, while STATS increments primitives/vertices. Instance culling in Renderer/Private/MeshDrawCommands.cpp builds indirect draw arguments. Therefore RHI/PrimitivesDrawn is incomplete for indirect work and cannot disprove or quantify a foliage triangle saving. This is a source-grounded explanation consistent with the unchanged count, not a per-draw GPU trace proving every tree's actual chosen LOD. Do not claim measured primitive savings from these CSVs.

Fresh native settings confirm foliage/r.ForceLOD=-1, foliage.MinLOD=-1, component forced_lod_model=0 and no platform minimum-LOD overrides. Failed first settings probe requested nonexposed min_lod; read-only, no mutation. Corrected using official GetMinimumLODForPlatforms API.

Qualify only this versioned render-detail trial for later production integration. Do not claim it is already in the playable package or that the whole environment goal is complete. Preserve current originals/launchers until saved world, fresh runtime/package and relevant gameplay verification.

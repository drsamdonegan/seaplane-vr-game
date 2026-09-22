# AAA137 canopy distance trial

Prepared18 versioned WoodLite01 copies covering748 mature trees. The held distance model uses the already authored lighter trunk:9,891 ->8,116 triangles. Original258,427-triangle close model is exact. The leaf and twig render sections, UVs, normals, tangents, material slots, collision settings and final bounds are exact. No extra LOD transition: [1,.3,0,0] retained. No plants, shadows, wind or leaf density removed.

Geometry proof is prepared.json. Original and candidate all-four-LOD render hashes are included, with explicit handling of absent vertex-color overlays. Fresh editor984 reloaded all18 packages and verified package hashes, metadata/bounds and full render buffers (reloaded-984.json). Original production625world remained exact; no map or launcher edits.

## Actual visual review

Opened all three matched before/after1280x900 editor views: whole island, lagoon overhead and cliff-crown transition. Canopy density, irregular edge, near trunks and silhouette remain comparable; no obvious new missing crowns/branches. Also opened fresh original overhead after restart. Existing cliff caustics, water, beach, boulders and jetty visible and retained. These are real native screenshots, not generated examples.

Captured36 actual viewport frames for each original/candidate camera move, close foliage to cliff crown, on the same authored path. Opened frames000,010,020,035 in each. Close leaf detail persists and the endpoints look comparable. Intermediate frame numbers have slightly different positions/timing, so these are not pixel-identical pairs. Some transient dotted foliage/shadow patches occur in both original/candidate samples during existing near transitions; this trial does not claim to fix all dither artifacts. All72 frames indexed; only eight opened. No exhaustive motion or stereo visual acceptance. Capture clients printed HTTP202 session-termination warnings after restored receipts; both finite motions completed and world/camera/settings restored.

## Measured performance and limits

600frames per phase. First editor ABA median GPU12.673475ms original mean versus12.3073ms candidate,2.889% reduction. Fresh editor reversed BAB12.8162ms original versus12.36375ms candidate mean,3.530% reduction. Fresh run checks actual scene/mesh assignments after each warmup. Both restore originals. GPU p95 varies between phases; FrameTime p95 improves, but no headset90Hz or stable-tail pass is claimed.

RHI primitive counts stayed almost identical. Official D3D11 indirect draw implementation increments draws without primitive counts; this counter is not a full foliage triangle measurement. See DECISIONS.md for local primary-source evidence and exact failed/recovered attempts.

## Disposition

QUALIFIED render-detail candidate, not integrated or packaged. Preserve AAA136 terrain-distance-1 as current playable. Next: introduce only18 canopy mesh substitutions, preserve component overrides/instances and full world, save/reopen/fresh editor checks, then verified package and matched packaged canopy/lagoon/approach views and timing. Keep source and prior copies as rollback. Original Blender geometry unchanged because this reuses existing authored LODs.

NI-AAA stays active. Played arrival/berth, headset stereo90Hz and final user quality acceptance remain open.

Storage incident: editor984 could not flush global EditorSettings.ini during shutdown because C: was full. All project assets had already saved/reloaded exactly. Recovered1.51GB by offloading14 unchanged repository Blender files with before/copy/junction SHA256 checks. Original workspace path remains a junction to D. Preference save failure is recorded, not misreported as repaired. Both editors/listeners closed.

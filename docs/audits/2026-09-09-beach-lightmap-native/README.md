# Native beach lightmap pilot

Imported the four Blender-authored beach FBXs through Unreal MCP into the unbound asset `/Game/SeaplaneVR/Environment/LightmapPilot_V1/SM_NAV_Beach`. The pilot has47,441/23,719/11,859/4,743triangles and three UV channels at every LOD. Lightmap channel2 and provisional base resolution2048 are retained; generated UVs and normal/tangent recomputation are disabled, full UV precision enabled. Original material slots and LOD screen sizes are assigned during import. Production beach already had source-preserving build settings at all four LODs; no production correction was needed.

Every source/render triangle matches the verified FBX: zero position error, all UV component errors<=5.961e-8, matching winding. Normals/tangents agree within8-bit quantization(<.004component error), and actual bitangents preserve source handedness and match native N cross T within5.957e-8. No undefined source tangent corners occur. Direct comparison with the production mesh at every LOD is bit-exact for original positions, UV0/UV1 and the complete rendered normal/tangent/bitangent basis.

Full native lightmap UV checks report no overlap, no collapsed faces, unit-square bounds and four-pixel chart padding at effective2048/1024/512/256. Outer borders exceed11.74pixels. Minimum area densities are4.97624/2.47296/1.21458/0.583332; directional minima4.72695/2.36223/1.15109/0.557578. The beach LOD0 minimum exceeds4; lower LOD values are explicitly lower. This does not waive the cliff density gate, approve a >1024 production exception, or prove distance-dependent bake quality. Allocation, bake appearance and PSVR2 memory/performance remain open.

Explicit save adds exactly one7.3MBpilot package. All1,310existing packages and368actors remain unchanged. Fresh editor44116 reads all four source/render payloads byte-identical to editor26312, verifies1,311package hashes and no dirty assets, then closes cleanly. The pilot is not bound to any production actor, so the environment's appearance has not yet changed. Collision/gameplay source assets remain unchanged.

The shared readers/verifiers now accept a specified UV channel count and baseline run, retaining previous cliff defaults; the full beach path exercises both two-channel production and three-channel pilot reads. No C++ or Blueprint changes required editor builds or runtime test repetition.

Next prepare remaining pier/shore/cliff UVs and importance/volumetric-lightmap coverage, starting with the pier meshes whose UVs wrap or collapse. Keep the saved beach and cliff pilots unbound until production allocation and bake prerequisites are resolved. Whole-scene memory and cliff allocation remain unresolved; do not blindly split cliffs or roll out diagnostic P05 sizes. No bake or art cycle was consumed; C-L1 retains one attempt, all parked caps remain. Full AAA beach/cliff visuals, current packaging and actual PSVR2 journey/performance remain open.

## Headset handoff

**GPU ownership — 2026-09-09 00:26 Sydney:** The user requested another headset test in task `01a079f4-9895-73d2-a05f-c2502386fe4c` (Test PSVR2 controls in game). Environment editors26312/44116 are saved and closed; native beach checkpoint78deb169 is verified on remote main. Engine-feel-1 headset test is now live, renderer44764/bootstrap45228 observed, with log `../seaplane-vr-playtest/logs/psvr2-engine-feel/headset-run-20260909-002536/game.log`. Keep Blender, Unreal authoring, packaging and GPU previews closed until explicit test-finished handoff. CPU-only source/audit work may continue. Revalidate the actual processes/task on continuation; this record alone is not proof a wait is still live.

## 1024 allocation preflight — 2026-09-09 16:01 Sydney

The existing authored beach UV2 can be retained at1024/512/256/128: actual native render-data layouts still have zero overlap/collapse, four-pixel chart separation and5.87–5.98px borders. [Native measurements](allocation-1024-layout.json) pin all four rendered payloads. No additional unwrap, mesh partition or scene change was performed.

Minimum area densities become2.4881/1.2365/0.6073/0.2917texels/m. These are explicitly below the earlier2048 pilot's near-view density; the cliff-face4texels/m requirement stays unchanged. This is a lower-memory beach allocation candidate requiring native property/binding, fresh persistence and final bake/distance review, not completed lighting acceptance. At fixed layout/format the texture texel count is one quarter of the2048 candidate; this is not measured process residency.

## Production beach integration

The production beach now uses the saved pilot at1024base, with effectiveLOD allocations1024/512/256/128. Four native source/render readbacks exactly match the previously verified pilot payloads; only lightmap allocation and the one NoCollision renderer binding changed. Matching toe/beach/aerial views preserve surface shape, contacts and material scale. [Allocation review](scene-review.json) records the explicit lower beach density and accepts preparation only, pending baked appearance and memory.

Save and fresh-editor25824 audits pass375actors/1346packages clean. Only the beach mesh and map changed from the freshly verified shore baseline. Current mapSHA77d008ab73ea3e3f42010841cf500a224b3145cd0ea4d6ccf712aa54fac9e057. Evidence: `gates/mcp/beach-lm-scene-{save,fresh-audit}-1`, `gates/lightmap-allocation/beach-scene-fresh-views`. No bake or AAA/headset acceptance. The immutable aircraft package predates this beach/shore integration and is not the current environment package.

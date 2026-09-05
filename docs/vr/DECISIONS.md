# VR decision log

| ID | Date | Decision | Rationale |
|---|---|---|---|
| D-001 | 2026-08-28 | The base `P` island is the only physical runtime world. | T3/T4 branches are camera-comparison variants and cannot define collision or gameplay space. |
| D-002 | 2026-08-28 | Runtime artifacts use deterministic content-derived build IDs. | Repeated identical source/settings builds address the same immutable artifact directory. |
| D-003 | 2026-08-28 | `COLQ_*` owns traversal/query collision and `COLV_*` owns aircraft safety collision. | Separates accurate player/trace surfaces from smooth snag-resistant vehicle contact. |
| D-004 | 2026-08-28 | Candidate engine is UE 5.8.2 until the physical OpenXR gate. | The final engine pin depends on measured PSVR2 controller/runtime behavior. |
| D-005 | 2026-08-28 | Unknown-license aircraft art is local-development-only. | Provenance must be explicit; missing rights cannot be invented. |
| D-006 | 2026-08-28 | UE 5.8.2 is the candidate; UE 5.7.4 is the identified rollback candidate. | 5.8.2 was released 2026-08-25; Epic's latest visible stable 5.7 hotfix is 5.7.4. The target PC must verify Launcher/source availability before G2; rollback is not invoked on the normal passing path. |
| D-007 | 2026-08-28 | Initial renderer candidate is DX12 Forward + 4× MSAA + Instanced Stereo; 2× MSAA is the first quality fallback. | This is the supported production baseline to measure at G3, not a claim that performance already passes. |
| D-008 | 2026-08-28 | World coordinates are Unreal +X/+Y/+Z in centimetres; simulation math is SI metres; island import applies metres→centimetres exactly once. | Prevents scale drift between Blender, OpenXR tracking, Chaos, water, and telemetry. |
| D-009 | 2026-08-29 | D-007's default RHI is superseded by D3D11/SM5 Forward + 4× MSAA + Instanced Stereo on the current Windows host; SM6/D3D12 remains cooked and opt-in after a driver update. | NVIDIA driver 560.94 rejected six UE 5.8 D3D12 pipeline states with `0x80070057`; the same package ran and passed under D3D11 with no RHI errors. SteamVR exposes `XR_KHR_D3D11_enable`, so D3D11 is the qualified baseline for G1 and the next physical PSVR2 check. |
| D-010 | 2026-08-29 | The current immutable island artifact is `island-6a94452fb58f8072`. | The regenerated Blender source passed runtime validation with 22 sectors and 3,437,477 render triangles; G1 evidence is tied to this exact build ID. |
| D-011 | 2026-08-29 | `L_Island` uses the immutable runtime bundle directly: FBX-authored world-space render sectors and props at identity, metres→centimetres plus Blender-Y→Unreal-Y conversion for CSV foliage transforms, and separate hidden `COLQ_*`/`COLV_*` actors using complex-as-simple collision. | Preserves the Blender runtime world's scale and spatial relationships while maintaining the collision-role separation established by D-003. |
| D-012 | 2026-09-05 | The pinned bundle's Interchange FBX **additional import offset is 1**, while manifest/CSV metre positions still multiply by 100. The immutable manifest's old `unreal_import_uniform_scale: 100` is not an additional Interchange offset. | All three persisted FBXs contain centimetre metadata and model scale approximately 100 from Blender's `FBX_SCALE_NONE`. Applying another 100 imported a 500 m footprint as 50 km. Current-task import bounds rejected that attempt before actor spawn. [Binary metadata audit](../audits/2026-09-05-world-fbx-units.json) and the source-bound MCP attempts retain the evidence; D-008's exactly-once conversion remains the contract. |

References: [UE 5.8 VR Template](https://dev.epicgames.com/documentation/unreal-engine/vr-template-in-unreal-engine),
[UE 5.8 OpenXR prerequisites](https://dev.epicgames.com/documentation/en-us/unreal-engine/openxr-prerequisites-in-unreal-engine),
[IOpenXRExtensionPlugin API](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/OpenXRHMD/IOpenXRExtensionPlugin),
and [UE 5.7.4 hotfix announcement index](https://forums.unrealengine.com/t/5-7-4-hotfix-released/).

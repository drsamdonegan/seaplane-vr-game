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

References: [UE 5.8 VR Template](https://dev.epicgames.com/documentation/unreal-engine/vr-template-in-unreal-engine),
[UE 5.8 OpenXR prerequisites](https://dev.epicgames.com/documentation/en-us/unreal-engine/openxr-prerequisites-in-unreal-engine),
[IOpenXRExtensionPlugin API](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/OpenXRHMD/IOpenXRExtensionPlugin),
and [UE 5.7.4 hotfix announcement index](https://forums.unrealengine.com/t/5-7-4-hotfix-released/).

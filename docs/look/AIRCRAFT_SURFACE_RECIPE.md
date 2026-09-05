# Production aircraft surface correction — source preparation

Status: source only; no Unreal operation, rendered improvement, client or PSVR2 acceptance. Use `scripts/game/aircraft_surface_materials.py` inside a fixed root-owned MCP operation. It has no automatic entry point and does not save the world. Its two new materials and ten component overrides are the complete mutation scope.

## Observed cause and remaining uncertainty

The nominal seat image `gates/production-cockpit-seat-viewport-1.png` shows a white windscreen obstructing the outside view and gray exterior surfaces. The saved Windscreen material slot is `M_S21_Glass`. Native `production-glass-native-properties.json` identifies a MaterialInstanceConstant with parent `/InterchangeAssets/Materials/FBXLegacyPhongSurfaceMaterial`, **an enabled Translucent blend override**, opacity `0.3000000119`, diffuse `(0.7,0.85,0.95)`, shininess `84.64`, and no two-sided override. An opaque blend flag is not the demonstrated fault.

Native `production-paint-native-properties.json` also retains red diffuse `(0.72000003,0.05,0.03)`, specular `(0.18,0.0125,0.0075)`, and zero ambient/emissive. The Wing component has no material overrides. A standalone parse using Blender 5.2's installed `parse_fbx.py` confirms the pinned recovered FBX `5f23a659f5fc6727c83fbb3a16496a31d657ae83c444fdc12d2b999d04d04db7` contains those red diffuse and glass opacity values. This rules out missing source red and loss of these import parameters.

The common legacy Phong shader chain, shader completion/fallback and actual viewport context still require native diagnosis. The installed parent package is `Engine/Plugins/Interchange/Assets/Content/Materials/FBXLegacyPhongSurfaceMaterial.uasset`, SHA256 `da1665a519149366c923143d0be276cffa0f098007a56a31b87b5c2550529c52`. Its serialized names include `MF_PhongToMetalRoughness`, opacity, opacity-mask and refraction; that string inventory does **not** prove graph connections or effective values. Do not report a confirmed legacy-shader defect without native graph/compile evidence. The derivative materials below remove that dependency for this one aircraft and provide a controlled visual comparison.

The Windscreen is presently a closed 12-triangle slab with local bounds ±1.5 cm X, ±35 cm Y, ±17.5 cm Z. It is a thick, simple shape, not curved optical glass. Geometry, normals and bounds remain fixed. An alpha blend reduction does not establish physical glass transmission or AAA quality.

## Fixed material and instance scope

Destination: `/Game/SeaplaneVR/Aircraft/SurfaceLook_V1`, exactly two new root Materials:

| Material | Linear base color | Metallic | Roughness | Specular | Opacity |
|---|---|---:|---:|---:|---:|
| `M_S21_RedPaint` | `(0.60,0.006,0.009)` | 0 | 0.26 | 0.5 | opaque |
| `M_S21_ClearGlass` | `(0.02,0.035,0.045)` | 0 | 0.08 | 0.5 | 0.06 |

These are initial art-direction values for review, not recovered source values. Paint is DefaultLit/Opaque. Glass is DefaultLit/Translucent, `TLM_SURFACE_PER_PIXEL_LIGHTING`, `MTP_BEFORE_DOF`, `RM_NONE`, depth testing enabled, single-sided. Single-sided rendering fits the existing closed slab without explicitly drawing both faces of every triangle. No refraction, emissive, WPO, opacity mask, normal-map, pixel-depth or subsurface graph is added. Neither material is assigned a PhysicalMaterial.

Only slot 0 of `AileronL`, `AileronR`, `Elevator`, `Fin`, `Hull`, `Nacelle`, `Rudder`, `Stabiliser`, `Wing` receives RedPaint. Only slot 0 of `Windscreen` receives ClearGlass. Each current slot must be exactly the original `M_S21_Paint` or `M_S21_Glass` role, and the component must be nonphysical. The source profile is pinned to `ac0db1d3bc4160d54ae358e22703049a551b58a1d78227c894b7ee3ad88f8711`.

All 28 canonical tags and actual mesh paths are checked. Hull keeps `SM_S21_JourneyHull`; CockpitWell/Panel/Seat/Stick/Throttle keep their five `CockpitClose_V1` packages. Those five components, metal/wood parts and hidden PropDisc receive no overrides. No mesh package, Blueprint, original material, physical collision, source asset, transform, parenting, control, anchor, gangway, light, exposure or water changes are authorized by this helper.

## Native API grounding

The installed source is UE 5.8.2, CL 56702186. `EngineTypes.h:316–388` describes Surface ForwardShading as surface lighting for glass/water and defines `RM_None`. `Public/Materials/Material.h:142–152,598–602,1188` exposes the pass, lighting and refraction fields used here. These Python enum/property names are preflighted on transient Materials before persistent creation; an absent API fails, with no fallback to another lighting mode.

`Material.cpp:1156` defaults a new Material to volumetric nondirectional translucency; the helper explicitly replaces that for glass. This is not evidence of the existing parent’s current mode. `MaterialEditingLibrary.cpp:2116` implements native shader statistics and waits for compilation. The helper compiles the exact graph, rejects reported errors, checks all connections/defaults, and requires positive completed shader instruction counts. Root must also inspect the owned log for shader fallback/errors and capture actual pixels.

`MeshComponent.cpp:63–139` confirms `SetMaterial` writes the component's override array, invalidates render state and can update physical-material state. Hence all selected components must be nonphysical and the world/physics snapshot must remain equal. The helper calls `component.modify(True)` then native `component.set_material(0, material)`; that setter returns void. It never calls `StaticMesh.set_material` or an actor property setter that could reconstruct SCS.

## Fixed MCP wrapper handoff

Register a fixed operation with only `mode=AUTHOR|APPLY|AUDIT`, safe `run_id`, and predecessor run/hash for AUDIT. No caller asset path, color, component list or arbitrary code. Root already owns the proven complete-world observation/backup/save/reload harness; reuse it rather than add another broad collector.

1. AUTHOR: require the correct clean project and zero packages in SurfaceLook_V1, snapshot protected Content packages, then call `create_materials(unreal)`. It compiles two transient graphs before creating anything persistent, creates/saves exactly two materials and verifies them. Save/reopen and record the two raw package hashes. A partial folder is an explicit inspection/recovery stop; there is no automatic deletion or reuse of partial authoring.
2. APPLY prerequisite: bind the successful retained-cockpit recovery `gates/mcp/cockpit-instance-recovery-1/builder.json`, SHA256 `9a83cfb8f09ddeb6c04d07bf020b3fffd2ab664018d1d87a052f3fbd1fcbe0bd`. Require schema `production-cockpit-crash-recovery-v1`, successful result `RETAINED_CANDIDATE_NATIVE_CONTRACTS_VERIFIED`, and exact current map SHA256 `eb46bbab852fc292587628ba05d1e815b0790acbb77cdfdca7876da8d6cda263`. Validate its actual saved geometry/default/pose/mesh dependencies against current bytes. Preserve the historical execution identity: build 10's current DLL/helper/test hashes belong in a separate new execution snapshot. Do not demand historical broad source-hash equality after unrelated test/helper additions, and do not silently substitute current hashes for historical ones.
3. In the exact clean production map, select the sole native JourneyAircraft tagged `navruntime:aircraft`, rerun current native aircraft/pose/cockpit contracts, and call `scope(unreal, aircraft, ROOT, False)` plus `verify_materials(unreal)`. Record actual effective old materials, override arrays, inherited slot metadata and all protected state before mutation. Back up the exact map bytes.
4. Call `apply_overrides(unreal, aircraft, ROOT)`. It sets exactly ten slot-0 overrides and reads them back. Compare complete world state allowing **only** `materials` and `override_materials` on those ten exact component paths to change. Preserve mesh references, slot metadata, transforms, identity, visibility, shadow/collision/physics flags and every other field. Only the target map may be dirty. Explicitly save and load that same map, rerun scope with `assigned=True`, complete protected-state comparison, native aircraft checks and exact package hashes. Record the new map hash. No implicit gate promotion.
5. AUDIT: require a different editor PID, the exact successful APPLY receipt/map/material packages, and the saved ten overrides. No writes. The five close-cockpit replacements remain valid; future checks must not require an empty override array on these ten exterior parts, while still requiring it on the protected close-cockpit parts.
6. Review matching exterior-quarter and nominal seated views with fixed exposure after shaders complete. Prove exterior red and unobscured cliff/water details through the glass; inspect from both sides, at oblique angle and head offsets. A temporary hide/show windscreen comparison can diagnose occlusion, but is separate reversible diagnostic evidence and never the final fix. Test actual rendered client and stereo transparency ordering/comfort separately. Stop after one bounded visual correction if the simple material remains inadequate; report the real limitation rather than tweak exposure, hide the screen or weaken a runtime gate.

Recommended receipt schema `production-aircraft-surfaces-v1`; statuses `MATERIALS_SAVED_SHADER_VERIFIED`, `SAVED_TEN_OVERRIDES_VERIFIED`, `FRESH_TEN_OVERRIDES_VERIFIED`, always `acceptance_eligible=false`. Include the exact role settings, helper/config identity, source profile, ten component paths, before/after effective materials, two new package hashes, old/new map hashes, shader counters, preservation outcome and separately current execution bindings. These are material-authoring/persistence outcomes, not visual or flight PASS.

# Unreal bridge audit — look-dev → runtime

*Agent audit of `C:\Users\User\Desktop\seaplane-vr-game`, 2026-09-04. Read-only. Cited by
`docs/goals/GAME-PLAN.md`.*

## Executive summary

1. The Unreal shell is genuinely VR-configured (forward + MSAA4 + instanced stereo + Nanite/Lumen/VSM/RT all off), but it is a **shell**: two `.cpp` files of gameplay, one of which is a 6-line GameModeBase.
2. **There is no gameplay, no pawn, no input mapping, no physics, and no flight model anywhere in the repo.** `Source/SeaplaneVR/Public/{Flight,Water,XR,Interaction,Objectives,Recovery}/` are six empty `.gitkeep` directories.
3. The rendered world (`scripts/unity_bridge`) is **not a game level**: `build_level.py:197` calls `new_level()` and destroys everything each run, and the resulting `L_UnityIsland.umap` (3.9 MB) is **untracked in git**.
4. That content is ~1.91 M triangles across 5 LOD-less meshes, 14,359 foliage instances with unverified collision, 116 individual camp actors, and a 22-part seaplane with no cockpit, control surfaces or propeller identified.
5. The materials are look-dev instruments: a 706-node limestone, a translucent two-sided water with a pow-900 glint and a mip-less 2048² R32F depth LUT, emissive faking bounce light, and three named kill switches.
6. **The single largest structural problem is the per-shot sun.** Three shots carry two different suns via `MPC_Sun`; a game has one sun, and the entire grade — bounce, fill, exposure, contrast — was calibrated per-shot on top of it.

---

## 1. The Unreal project

**Engine 5.8**, `unreal/SeaplaneVR/SeaplaneVR.uproject:3`. Three C++ modules: `SeaplaneVROpenXRDiagnostics` (Runtime, PostConfigInit, Win64), `SeaplaneVR` (Runtime), `SeaplaneVRTests` (DeveloperTool). One project plugin, `SeaplaneVRGauntlet`.

**Plugins on**: OpenXR, EnhancedInput, PythonScriptPlugin (Editor), ModelContextProtocol + AllToolsets (Editor), GameFeatures, Niagara, **Water**, **PCG**, SeaplaneVRGauntlet. Explicitly **off**: SteamVR, OculusVR, WindowsMixedReality, OpenXREyeTracker, OpenXRHandTracking. The Water and PCG plugins are enabled but nothing in the bridge uses them — the water is a hand-built translucent material on an imported glTF sheet, not a `WaterBody`.

**Rendering** (`Config/DefaultEngine.ini`):

| setting | value | line |
|---|---|---|
| Forward shading | **True** | `:7` |
| AA / MSAA | mode 3, **MSAACount=4** | `:8-9` |
| Instanced stereo | **True** (and again in `[SystemSettings]`) | `:10`, `:59` |
| Lumen GI / reflections | **off** | `:12-13` |
| Virtual shadow maps | **off** | `:14` |
| Ray tracing | **False** | `:15`, `:66` |
| Nanite | **off** (`r.Nanite=0`) | `:67` |
| Static lighting | allowed | `:11` |
| Auto-exposure / motion blur / DOF / AO | all off | `:17-22`, `:61-65` |
| Near clip | 5.0 uu | `:27` |
| RHI | **DX11 / SM5** — driver workaround | `:30-34` |

**VR/OpenXR**: `bStartInVR=True` (`Config/DefaultGame.ini:9`). Physics substepping on at 180 Hz with 4 max substeps (`DefaultEngine.ini:42-46`) — sized for a flight model that does not exist. `DefaultInput.ini` sets only the EnhancedInput classes; **there are zero InputAction or InputMappingContext assets** in `Content/SeaplaneVR/Input/` (`.gitkeep` only).

**C++ contents**: `Source/SeaplaneVR/Private/Core/SeaplaneVRGameModeBase.cpp:1-6` — a constructor that sets `bStartPlayersAsSpectators = false`. That is the entire game module. `SeaplaneVROpenXRDiagnostics` is a real `IOpenXRExtensionPlugin` that enumerates instance properties and extensions (~200 lines). `SeaplaneVRTests` contains `SeaplaneChaosRegressionProbe` — a `NotBlueprintable, Transient` box + physics-constraint probe explicitly documented as owning *"no production behavior or tuning"* (`SeaplaneChaosRegressionProbe.h:16-19`). It validates the synchronous Chaos substep path "used by the future aircraft."

**Blueprints/gameplay content**: `Content/XRFramework/Blueprints/` is Epic's stock VR template (`BP_XRPawn`, `BP_XRGameMode`, `BP_GrabComponent`, `BP_TeleportVisualizer`, `BP_Pistol`, `WBP_Menu`), plus `Content/Weapons/` and `Content/XRMannequins/`. None of it is seaplane-related. The only project-authored Blueprint is `Content/SeaplaneVR/Environment/Blueprints/BP_VegHISM.uasset`.

**Git**: `git ls-files unreal/ | wc -l` → **455**. `git status --porcelain unreal/` → 6 modified `.uasset`/`.umap` and 5 untracked directories, including `?? unreal/SeaplaneVR/Content/Generated/UnityIsland/` — the entire rendered world. Eight `.umap` files are tracked; seven are 8 KB stubs, `L_VRTemplateBaseline` is 153 KB, `L_Island` is 1.6 MB and dirty. `.gitattributes:5-6` routes `*.uasset`/`*.umap` through LFS.

**No pawn, no input, no physics, no flight model, no aerodynamic or hydrodynamic code of any kind.** `grep` for lift/drag/AoA/thrust/buoyancy across all `.cpp/.h/.cs/.py/.ini` returns nothing.

---

## 2. Material graphs

All are procedurally rebuilt each run. **Pixel-shader instruction stats are all reported as 0** (`materials_result.json`) — the stats API doesn't return under the commandlet, so nobody has ever measured the real shader cost.

### `make_materials.py` (2199 lines)
- **M_Island_Limestone** — cliffs + arch. `MSM_DEFAULT_LIT`, opaque, single-sided. **706 nodes in material**. 5 samplers: karst D + karst N at two world tiles (1.6 m and 77 m), bedding LUT, seabed height. Two-axis pseudo-triplanar (world XZ and YZ blended by `|N.x|` vs `|N.y|`) — not true triplanar, so top faces smear. Plus a 4-octave procedural noise stack and a per-bed hash for hue swing.
- **M_Island_Ground** — seabed + beach. 108 nodes, sand-grain sampler, vertex-R-driven sand/seabed blend.
- **M_Island_Water** — 92 nodes; **dead in the shipped pipeline** (superseded by `make_water_simple.py`).

### `make_water_simple.py` (1613 lines)
`M_Island_WaterSimple`. `BLEND_TRANSLUCENT`, `MSM_DEFAULT_LIT`, **`two_sided=True`**, `TLM_SURFACE_PER_PIXEL_LIGHTING`.
- **3 texture samples**: `T_Island_SeabedHeight` (**2048×2048 R32F, mips explicitly disabled**) sampled by world XY for depth, plus `T_Water_Ripple_N` at two world tiles.
- 2 Noise nodes, 45 Multiply, 29 Saturate, 24 Divide, 17 Add, 13 Lerp, 1 Fresnel, 1 `ReflectionVectorWS`, 1 `CollectionParameter`.
- **Depth ladder**: 5 colour stops keyed in metres through 4 chained lerps.
- **Sun glint**: `saturate(dot(ReflectionVectorWS, sunDir))^900` — a 2.7° lobe.
- **Look-dev hacks**: `cove_reflection_occlusion` and `band_cove_gated` gate terms on distance from a hardcoded cove centre; wake terms bake cove-specific geometry including a distance node to the moored hull; `SUN_DIR` falls back to a baked constant from the aerial's sun.
- Three kill switches read at build time: `water_sky_kill`, `sparkle_force`, `water_depth_debug`.
- **Physical interaction hooks: none.** The sea is a 495,900-triangle glTF sheet with a translucent material. A plane cannot land on it as it stands.

### `add_bounce_and_canopy.py` (1185 lines)
- **The bounce is faked through Emissive**: `ambient += BounceColour * (1 - skyVis) * amount`, driven by baked vertex colour.
- **The pool bounce is a world-position radial field**: distance from a hardcoded cove centre → radial falloff, height falloff, facing term, summed into `MP_EMISSIVE_COLOR`. A hand-tuned glow painted onto the cove walls for one framing.
- Canopy and ledge foliage are deliberately **zero-sampler** — noise-only, two-sided, one masked. These two are the most runtime-ready materials in the project.

### `make_sky.py` (404 lines)
`M_Island_SkyDome`: **`MSM_UNLIT`**, two-sided, one `T_Cloud_Mask` sample, driven by `CameraVectorWS`, on an inverted sphere scaled **30,000×**. Exists because SkyAtmosphere renders black above ~15° in this config. **The sun disc is painted into the dome material**, so it does not track the directional light.

### `fix_plateau_material.py` / `make_two_sided.py`
`M_Island_ForestFloor` is trivial. `make_two_sided` forces water single-sided but runs BEFORE the water script, so the water stays two-sided. Both winding states were rendered and each made a different half of the world vanish; the real fix is owed to the exporter.

---

## 3. Foliage, scatter, seaplane, camp

**`place_foliage.py`** — **14,359 instances**: pine 10,790, palm 3,071, plus ledge pine/mat/pads and coast rocks. Uses `FoliageType_InstancedStaticMesh` + `InstancedFoliageActor.add_instances` (HISM under the hood).
- **No LOD setup, no cull distance, no `max_draw_distance` anywhere.** Source meshes import at `lods: 1`.
- **`cast_shadow = True`, deliberately** — turning it off collapsed cove contrast 6.9:1 → 2.3:1. Per-shot CSM is then forced to 4096.
- **Collision is unverified.** `set_editor_property("collision_enabled", NO_COLLISION)` **fails on every species** (six identical errors in `foliage_result.json`). Whatever the engine default is, it shipped.

**`place_seaplane.py` / `import_seaplane.py`** — source `assets/source/Seaplane_Source.glb`, **77.4 MB**. Imports as **22 static meshes + 22 MaterialInstanceConstants + 66 Texture2Ds**. **20,476 triangles**. Nanite explicitly off (after an incident where Nanite silently replaced 299,095 verts with 663).
- Parts are named `part_0_primitive0` … `part_21_primitive0` — **purely positional, no semantics**. No identified cockpit interior, ailerons/elevator/rudder, propeller, or floats. You cannot animate a control surface you cannot name.
- Assembled bounds 1.0 × 0.7 × 0.3 m at scale 12.0 → ~12 m span. 22 draw calls and 66 textures for a 20 k-tri asset.

**`place_camp.py`** — jetty (81 planks, 14 piles, 6 bollards) + tent = **116 individual StaticMeshActors**, each an engine Cube. Deterministic LCG. Correct discipline, wrong shape for a runtime.

---

## 4. Build/render pipeline

**Does it produce a loadable level? Technically yes, practically no.** `build_level.py:197-200` calls `new_level()` — the level is destroyed and recreated every run. The 3.9 MB `.umap` is **untracked**, and **not in `MapsToCook`** (`DefaultEngine.ini:85-92`).

**Verification** is out-of-band: exit codes untrusted; each script writes `<name>_result.json` with gates; the real gauge is `../Seaplanes/tools/shot_stats.py`. `render_shots.py` uses a post-tick state machine and `HighResShot` through the **editor viewport** because a straight-line script yields black frames — so the graded PNGs come from the editor path, not the game renderer.

**To get a saved, versioned game level**: (a) make the scripts idempotent mutators of a persisted map, or a data layer under a hand-authored persistent level; (b) commit the generated content through LFS or make it a cook-time step; (c) add the map to `MapsToCook`; (d) replace editor-viewport `HighResShot` with `-game` captures / automation; (e) resolve that `render_shots.py:767-850` mutates camera post-process **per shot**, which has no runtime equivalent.

---

## 5. Top 8 VR performance risks at 90 fps stereo

1. **~1.91 M triangles with no LODs and Nanite off** (Cliffs 863,728 tris, Water 495,900, Seabed 485,100). Rendered twice per frame. *Mitigation*: 3–4 LODs per mesh or chunk + HLOD; LODs are mandatory in forward.
2. **Full-screen translucent, two-sided, per-pixel-lit water over a 495 k-tri sheet.** *Mitigation*: opaque water with a depth fake, single-sided, decimated sheet.
3. **A pow-900 glint plus 3 samplers on that water.** *Mitigation*: cap the exponent near 200–400 or pre-filter.
4. **A 2048² R32F depth texture with mips disabled**, sampled per-pixel over a 20 km sheet at grazing angles. Guaranteed texture-cache thrash. *Mitigation*: bake depth to vertex colour or a 16-bit texture with mips.
5. **The 706-node limestone on 871 k tris**, 5 samplers, 4 noise octaves. *Mitigation*: bake procedural noise to textures; target <120 instructions.
6. **Three shadow-casting lights plus 4 cascades at 2.5 km, forced to 4096 CSM** (`Sun`, `BounceFill` second DirectionalLight, `CoveFill` 90,000-intensity PointLight). *Mitigation*: one directional light, 2–3 cascades ≤2048, shadow distance ~30 k uu.
7. **14,359 shadow-casting foliage instances with no cull distance and no LODs.** *Mitigation*: per-species cull distances, 3 LODs + billboard, shadows off beyond ~50 m.
8. **~140 unbatched actors for scenery** (116 camp cubes + 22 seaplane parts). *Mitigation*: merge the jetty; merge the seaplane into ~4 meshes with named propeller and control surfaces.

---

## 6. The one-sun problem

`per_shot_sun`: ue01 200°/52°, ue02 65°/56°, ue03 65°/76°. `render_shots.py:124-181` rotates the `Sun` actor, rotates `BounceFill` to the same bearing, writes the MPC, and **recaptures the skylight** — per shot.

**Implication for a game**: the **62° bearing swing** between the cove and aerial suns is nearly a reversal; pick either and one framing loses its key light. `BounceFill` becomes a permanent second directional light (a forward-shading cost). The **limestone pool-bounce emissive** has no sun input at all — at sunset the cove walls will still glow; it is the single most runtime-hostile term. Per-shot exposure/contrast/saturation/gain are set on the camera; `r.DefaultFeature.AutoExposure=False` is already set, so the game will render with none of the per-shot grading — **the three PNGs are not what the game will look like.** `render_shots.py:950-956` already carries a "PER-SHOT SUN INERT" guard: the game *is* the inert case.

**The concrete migration**: pick one sun as canonical, delete `per_shot_sun`, keep `sun_math.py` and `MPC_Sun` as the runtime sun-vector source (driven from the actual directional light), replace the emissive pool bounce, delete `BounceFill` and `CoveFill`, and expect the reference-frame gates to fail — because they encode a look that a single-sun runtime cannot reproduce. That failure is information, not a regression, and it deserves a `DECISIONS.md` entry before any threshold is touched.

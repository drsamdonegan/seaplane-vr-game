# Dock wood material candidate — 2026-09-05

Source-only preparation in isolated B. No Unreal/Blender/MCP calls, texture import,
native shader compilation, rendered comparison or gameplay/performance acceptance
occurred in this task. Root retains the existing timber material as the scene placeholder.

`scripts/game/import_dock_wood.py` is the fixed MCP recipe, with
`dock_wood_profile.py` as its standard-library source and mapping contract. New destination:
`/Game/SeaplaneVR/Materials/DockWood_V1`. Its five packages are:

- `T_DockWood_BaseColor`: original diffuse, sRGB, Default compression.
- `T_DockWood_Normal`: original DirectX normal, linear, Normalmap/BC5, green flip **false**.
- `T_DockWood_ARM`: linear Masks compression; R→AO, G→Roughness, B→Metallic.
- `M_DockWood_V1`: Default Lit opaque master, `DeckGrainAlongX=1`.
- `MI_DockWood_Gangway`: same master, only `DeckGrainAlongX=0` override.

No actor/component/mesh/Blueprint/map material assignment occurs. All canonical Content
package inventories and bytes outside this new folder are protected. Partial or unexpected
destination contents refuse further mutation; no replacement, automatic recovery or deletion.

## Source scale, orientation and license

The original three 4096×4096, 16-bit RGB PNGs and download manifest remain unchanged in
`artifacts/materials/polyhaven-wood-planks-grey-4k-v1`. Manifest SHA256 is
`1cafafbd08d820dda2c9436c854c7dfbcf5b11f837731df23b42fdbdc6f7729c`.
All three source hashes, byte counts and actual PNG IHDR headers are checked before use.
No PNG resizing, color editing, channel repacking or format conversion is performed.
Unreal GPU compression is a derivative, not a claim that compressed samples preserve16-bit precision.

[Wood Planks Grey](https://polyhaven.com/a/wood_planks_grey) by Rob Tuytel is labeled
1.5m tall; its square image makes the proposed tile 150×150cm. The page lists the packed
AO/Rough/Metal and DirectX normal sources. [Poly Haven's license](https://polyhaven.com/license)
states its assets are CC0. Root inspected the diffuse preview: seven vertical weathered grey
boards. The candidate retains that color; warmth/tint and weathering suitability need native
lighting review against the warmer reference dock.

The navigation source has exactly13 timber boxes: five deck pieces and eight supports.
Final source UV0 is `(source local X,Y)*.01`, so one UV unit spans100m. A1.5m tile would
need a66.6667 multiplier. Each box has eight of its12 triangles with collapsed UV0 on
vertical faces (104 of156 total). The UV1 repair changed only the lightmap atlas. UV0-only
sampling would stretch the sides/posts, so this material does not sample UV0.

The contract pins the final `uv2-normalfix2` navigation profile and the13 persisted NPZs,
then checks their actual vertex/loop/UV formula and degenerate triangle counts. It binds19
input files in total: manifest+threePNG, navigation import/runtime profiles,13dockNPZs.
Native navigation corner correspondence remains separate evidence owned by its importer.

## Attached local projection and normal basis

Camera-relative position excluding shader offsets is immediately transformed from translated
world to **component local** centimetres. A geometric vertex normal is independently transformed
World→Local. The largest absolute local normal component chooses XY, YZ or XZ projection;
the source supports flat box faces and the sloped beach ramp. Signed U makes the projection
basis point outward. UV=`(dot(localPosition,U),dot(localPosition,V))/150`. Texture V follows grain.

| Actual source pieces | Deck/top grain | Material proposed for later assignment |
|---|---|---|
| Neck, BeachRamp, HingeApron | local X, transverse to the main dock's Y walking direction | Master |
| Crossarm, BoardingStep_Proposed | local Y, transverse to their X departure direction | Gangway MI |
| Support_0…3_L/R | side grain local Z; small top caps use the master setting | Master |

All vertical side faces use Z grain. That is suitable for posts; the thin slab edges remain
a coarse visual approximation and need inspection. The hinge apron shares the neck's grain
and ends at the90° direction change. It is not a separate moving or width-inferred shader case.
Two moving meshes are hinge-local; fixed meshes contain baked world positions in local vertices.
Both mappings stay attached under rigid component motion. Tile phase may differ across the hinge
or adjacent boxes; no seamless join is claimed. Only unit-scale rigid components are supported.

The native Normal sampler performs the DX/BC5 decode exactly once. Its vector is then mapped
through an orthonormal local basis derived from the same projection U and the actual geometric
normal. A neutral normal returns the original face normal, including the ramp. The result is
transformed Local→World and normalized; **tangent_space_normal=False**. It never uses a perturbed
PixelNormalWS input to choose its own projection. The frozen source HLSL and graph identity
explicitly bind these signs and spaces. There are three texture fetches, one for each source.
Dominant-axis seams, edge mips, native normal-map appearance and runtime cost remain unverified.

## Fixed execution and verification

Register only this reviewed file with the existing fixed MCP builder mechanism. Environment:

- `SEAPLANE_DOCK_WOOD_MODE=PREFLIGHT|APPLY|AUDIT` (default PREFLIGHT).
- `SEAPLANE_DOCK_WOOD_EVIDENCE=<new absolute JSON receipt path>`.

The loaded project must be this repo's UE5.8 project, stopped and clean. Preflight validates
factory/task properties on transient objects and creates three transient Texture2Ds plus the
exact12-node master graph and MI. It exercises reflected settings, native graph connection/output
readback and material compilation before creating persistent assets. PNG decoding occurs only
during the subsequent explicit import. A missing enum/property/compiler result fails before
persistent mutation; no guessed fallback or error suppression. This source preparation did
not run that native preflight.

The complete installed texture property plan and three native-default-only limits are
listed in [DOCK_WOOD_TEXTURE_API.md](DOCK_WOOD_TEXTURE_API.md). Preflight probes all required
texture property names and retains all failures before applying its supported settings.
`CompressionNone` is protected from Python and is not reported as saved-value verified.

APPLY accepts an empty destination or verifies a complete existing candidate without saving.
Each synchronous TextureFactory import must return exactly its one canonical Texture2D. The
factory retains its native Auto source mode; after import the recipe explicitly writes and reads
each texture's `srgb` flag, then drains texture compilation before verification/save. UE 5.8's
transient `ColorSpaceMode` uses a non-exported enum and cannot be assigned through its Python
name. Installed `EditorFactories.cpp` uses that field only to choose this same `Texture.SRGB`
flag, with no separate decode transform. Actual textures must report
4096×4096, exact source paths, sRGB/compression/addressing/mip settings, no virtual texturing,
no green flip, no tint/color adjustment, and no source-size cap. Streaming and mips remain enabled.
Default per-platform texture-group limits still affect runtime residency; this is not proof of
4k resident mips or GPU-memory acceptance.
Before native size readback the recipe invokes the installed synchronous
`Editor.AsyncTextureCompilationFinishAll` command (`TextureCompiler.cpp:26`,
`AsyncCompilationHelpers.cpp:386`); `GetSizeX` alone may report an async placeholder.
The receipt names that drain; native size/settings readback still determines success.

All graph classes, inputs and selected channels are read back, including ARM channel wiring and
the Custom HLSL bytes. Graph compilation/readback precedes explicit saves in texture→master→MI
order. The receipt records any partial/dirty state on failure. Source and execution-code/DLL
bindings are checked again after work. Stable authored metadata excludes runtime DLL hashes,
so a build alone does not require recreating otherwise unchanged material assets.
An empty `RecompileMaterial` error array alone is insufficient. The recipe also calls native
`GetStatistics`, whose implementation submits missing jobs and fences `FinishCompilation`
(`MaterialEditingLibrary.cpp:2123–2127`), and requires positive vertex/pixel instruction evidence.
Unavailable counters fail the candidate instead of implying shader completion. These counters
are compiler evidence, not a measured frame-time or PSVR2 performance result.

After save, close/reopen in a distinct editor PID and run AUDIT to verify all five saved hashes,
metadata, texture/graph settings and unchanged canonical assets with no dirty packages.
Same-process audit cannot establish reload. Only after that should root assign the candidate to
a derivative scene, inspect dock/side/post close views and moving BOARD→STOW grain/normal stability,
and decide whether it improves the reference look. Existing `MaterialTimber` remains untouched.

Installed source used: `TextureFactory.h` color-space enum and factory flags;
`Texture.h` compression/gamma/settings; `MaterialExpressionTransformPosition.h` translated-world
to local; `MaterialExpressionTransform.h`; `HLSLMaterialTranslator.cpp:11747` geometric vertex
normal in pixel shaders; `MaterialExpressionCustom.h`; `MaterialEditingLibrary.cpp:46–79/1203–1225`
resolves and returns shortened public pin names. `MaterialGraphNode.cpp:602–604` maps native
`Coordinates` to public `UVs`; the recipe reads the actual names before linking and during audit.
`MaterialEditingLibrary.h/.cpp` supplies graph/MI/compiler APIs. Python `PyGenUtil.cpp:1161` confirms
native bool+out-string graph readback becomes string on success/None on failure.

Root's initial native preflight pass is capped after three retained failures, all before
persistent creation. Preflight 3 confirmed the complete texture property plan with no errors,
then exposed the public `UVs` connection-name mismatch. That source correction is prepared
for a later explicitly opened pass; it does not authorize a fourth preflight in the capped pass.
No DockWood_V1 PBR packages have been created and the current timber placeholder remains.

Host controls are invoked with:

```text
python scripts/game/dock_wood_selftest.py --source-root C:/Users/User/Desktop/seaplane-vr-game
```

They cover frozen source/UV evidence, signed projection bases, sloped neutral normals,150cm
tiling, grain axes, rigid gangway/camera covariance, and changed source/shader identities.
They do not emulate native shader/API acceptance or pixel output.

Observed source-only result: **143 controls PASS** and three Python AST parses PASS.
Stable authored profile SHA256:
`607016bca7ae827aff6b42cf315234bcea4aaca6c35880969dad9543d568bcd5`.
An independent asset-source review found no frame/grain mismatch; it confirmed the expected
phase discontinuity between fixed world-baked pieces and hinge-local moving pieces.
That review did not execute or assess Unreal API behavior.

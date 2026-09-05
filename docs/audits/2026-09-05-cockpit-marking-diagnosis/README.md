# Cockpit markings: image and frozen-source diagnosis

The clean Unreal GameView `gates/aircraft-surfaces-after-seat.png` has fragmented small labels/numerals and conspicuous white coaming dots. These observations do **not** establish z-fighting or a bad import. This read-only review compared that image with the retained cycle-3 Blender pilot image, generator, exact export arrays, and installed UE 5.8 source. No assets, scene, renderer settings or runtime code changed.

## Findings

- **Most coaming dots are authored stitches.** `author_cockpit.py:232–239` places short tubes using the shared pale `Markings` material: 3 mm length, 1 mm diameter, approximately 25 mm pitch. Their centres sit 0.25 mm above the saved coaming ridge, so the lower tube portion is intentionally embedded. The same white pattern is visible in the Blender pilot image. It is not evidence of random shader noise; native correspondence is still pending.
- **The saved text faces point toward the pilot.** All 2,653 text-plane triangles have forward-facing geometric normals in the authored panel basis. None faces backward. Font conversion uses Arial, resolution 2, zero extrusion and flat faces. Panel/CockpitWell contain no identical coincident triangles at a 0.000001 cm coordinate quantization, and no corner normal opposes its triangle normal (dot < -0.01). This check does not detect every possible partial intersection.
- **The intended lettering is separated from its backing.** Dial face front is at panel depth 26.5 mm; numerals are at 27.0 mm, dial labels at 27.1 mm. Solid tick fronts are at 26.9 mm. Panel front is 12.5 mm; switch labels are at 13.2 mm and footer at 13.3 mm. Thus the nominal text gaps are 0.5–0.8 mm, rather than coplanar. Thin gaps can still interact with shadows or import changes; neither is proven here.
- **Details are small enough to merit a sampling check.** Authored font sizes are only 4.4–7.0 mm, and minor tick width is 0.45 mm. The image shows the panel roughly 900–1,000 pixels wide for its 650 mm width: nominal font em heights are approximately 6–11 pixels before tilt, glyph cap-height and any internal resolution reduction. Fine strokes can be subpixel. The Blender image is also small-text limited but shows more coherent glyphs under different lighting/rendering.
- **The antialiasing config does not prove MSAA is active.** G `DefaultEngine.ini:17` sets `r.DefaultFeature.AntiAliasing=3`. Installed UE 5.8 `SceneView.cpp:237` registers `r.AntiAliasingMethod`, default 4 (TSR), and describes 3 as MSAA. No old-name registration was found in Engine/Renderer/RenderCore. `SceneTextures.cpp:49` states that `r.MSAACount=4` is used only when MSAA is selected. The actual viewport AA method and resolution were not measured; this is a concrete configuration discrepancy, not an image-cause conclusion.
- **The Unreal material is intentionally simpler.** The import recipe creates opaque, one-sided DefaultLit materials with exactly BaseColor/Metallic/Roughness outputs. Markings is linear RGB `(0.74,0.70,0.57)`, roughness 0.55, metallic 0; it has no normal, WPO, opacity-mask or procedural grain output. The source's procedural bump cannot explain this native marking pattern because it was not ported. Bounds/triangle/section checks passed previously; exact native vertex-corner, winding, normal and role correspondence remains explicitly unverified.

## Smallest useful next probes

1. Read the **current** `r.AntiAliasingMethod`, `r.ScreenPercentage`, `r.DynamicRes.OperationMode`, `r.ForwardShading`, `r.MSAACount` and shadow mode through `SystemLibrary.get_console_variable_int_value` / `get_console_variable_float_value`; record viewport dimensions and any camera/postprocess AA override. Those getters are reflected at `KismetSystemLibrary.h:622/631`. Do not infer effective sampling from the ini alone.
2. Re-read the actual Panel and CockpitWell component transforms, effective named material slots, build flags and `cast_shadow` / `cast_dynamic_shadow`. Verify no second active panel/lining component or duplicate instance occupies the same pose. Existing full-scene preservation proves no unintended changes, not an independently isolated surface rendering test.
3. At the next necessary native build, use a **fixed two-mesh** read-only collector patterned on the existing completed MeshDescription/render-buffer reader. Bind exact `/Game/SeaplaneVR/Aircraft/CockpitClose_V1/Panel.Panel` and `CockpitWell.CockpitWell`, LOD0, to the retained expected NPZs. Compare positions in the documented source-to-Unreal frame, triangle/corner attributes, material-role triangle counts, and the measured text/backing depth separation in both source and render buffers. Existing navigation/foliage collectors reject these paths; do not claim they currently support this probe or weaken their whitelist wholesale.

Only after those readbacks, a fixed-camera transient comparison of native AA/shadows at unchanged geometry could distinguish sampling from shadow artifacts. Such a comparison would be diagnostic, restored afterward, and would not establish VR performance or readable headset text.

## Bounded next Blender source proposal

If native correspondence is intact, preserve the five-part transforms, 28 render identities, controls, anchors and collision. Make a new derivative with only Panel typography changes first: use a thicker font, target 8–10 mm principal labels and a minimum visible stroke near 0.8 mm, then lay out/measure the actual glyph bounds so neighbouring numerals do not overlap. Keep correctly oriented planar faces and explicit backing clearance; there is no evidence supporting a blanket normals flip, mesh recompute, or extrusion fix. Inspect the same native camera before another cycle.

A separate coaming cycle can assign just the stitch faces to the existing Leather role for lower contrast, retaining the track's Markings lettering and all materials/poses. The resulting stitches may be too subtle; that is a reviewable visual choice rather than a purported z-fighting repair. UV/texture or signed-distance typography would require a separate bounded asset plan because these frozen meshes have no UVs. Gauges and switches remain decorative and static.

`source-measurements.json` pins the actual inspected source/image bytes. Reproduce the light, read-only array check with:

```powershell
python docs/audits/2026-09-05-cockpit-marking-diagnosis/inspect_source.py C:/Users/User/Desktop/seaplane-vr-game
```

No Unreal/Blender calls, build, client run, asset mutation or product acceptance occurred in this review.

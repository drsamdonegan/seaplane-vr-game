# Irregular limestone source and tested controls integration

Main merge `bc3097b0` cleanly integrates the completed engine drone/progressive hand-control commits through `2d1f7102`. Its full runtime/test source matches the isolated controls branch. Main editor builds27actions successfully in873.03s, and21focused Journey, Audio, FlightComponent and PromptLifecycle tests pass with audio enabled: zero failures, warnings, skipped or incomplete tests,3.0203s test execution. This establishes main automated regression coverage, not physical headset acceptance or a new combined package. Existing compile warnings remain in the log.

The built-in image-generation tool generated an irregular coastal limestone source, saved at `artifacts/environment/cliff-eroded-source-v2/Limestone_Eroded_Albedo.png`; its exact prompt is `prompt.txt` alongside it. It is a generated material source, not a scene screenshot or measured scan. The1254square original is unmodified. Opposite-edge pixel differences exceed internal adjacent differences, so seamlessness is not claimed.

Blender MCP bakes2048square diffuse and tangent normal textures. Diffuse median values remain within one8-bit level of the original per channel. Normal detail is a luminance-derived bump approximation (strength0.5, distance0.015m on a4m plane), not measured relief; OpenGL green must be flipped on Unreal import.

Source cycle2 applies the eroded texture over the five unchanged cliffs. Two held renders remove masonry-like repetition but lose too much stratified character. Cycle3 blends this eroded detail onto slopes and irregular wall patches, retaining the original two-axis19.0114m bedding on steeper faces. Erosion tile4m; slope blend uses absolute normal Z0.2–0.65; wall coverage varies0.2–0.6. Two held views support taking this blend to native comparison. It is not accepted art; broad regular shelf geometry and scanned patch joins remain serious weaknesses.

The first cycle3 preparation stopped because an unused material from the earlier file had not survived reopening. No candidate file or render existed. Reconstructing that known two-axis node path resolves preparation, and the original failed receipt is retained. No extra cosmetic trial was used.

`CliffSlope.blend` was saved and reopened clean, SHA256 `cdbc0e1345dd72651fdeb6bf6361ce1ac8e87fb972c9ed5934dd7e5de990a398`. Every target vertex-position and polygon-loop-index hash matches the original reviewed source. Blender helper44360 was stopped only after this proof; no Unreal/Blender authoring process remains. Source cap3/3 is reached; no fourth source variation in this study. Native visual cycles remain1/3, with cycle1 rejected/restored and the production material unchanged.

Next: implement a separate native slope candidate using these baked textures, preserved wall colour mapping, slope/patch blending and world-oriented normals; inspect the freshly rebuilt editor before mutation. Perform native cycle2 held comparisons, then cost/save/fresh gates only if clearly improved. Full AAA, native90/stereo, combined packaging and the complete physical PSVR2 journey remain open.

`evidence.zip`/`index.json` retain actual source/bake requests, results and renders, geometry proof, main build and audio-enabled test report/log.

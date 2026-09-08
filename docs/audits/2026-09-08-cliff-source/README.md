# Cliff colour-projection source comparison

Blender MCP opened the checksum-verified production LagoonReshape source and made a separate material-study file on its five main cliff meshes. The original source remains byte-identical; a linked-source comparison verifies every target's vertex positions and polygon-loop indices are unchanged. The derivative was saved and reopened clean.

Four renders compare two-direction mapping and three-direction box projection from two held cameras. Both use the existing generated limestone colour image, a 19.0114 m tile, equal tint/lighting and no normal maps. This isolates colour projection; it is not Unreal shader parity or a full environment render. The wider `beach` view actually exposes ledges more usefully than the tighter view named `ledge`.

Three-direction mapping reduces stretched ledge marks and some blended ghosting. It does not resolve the conspicuous repeated texture, regular shelves, broad smooth wall shape or scanned-patch joins. This is sufficient evidence to compare corrected colour/normal projection in Unreal, not to accept the cliffs as AAA or save a production material yet.

One source cycle used; zero native visual cycles. Existing cladding, scan and heightfield caps remain closed. Next: preserve the current tint/depth chain in a separate native material candidate, use world-aligned colour and correctly oriented world normals, compare held beach/pier views, and measure added rendering cost before deciding whether to retain it.

Both beach renders completed, but their MCP return used a list instead of the required dictionary. The failed return is retained and the existing images were verified; they were not rendered again. The quit operator was disabled by the Blender MCP wrapper and its suggested `bpy.app.quit()` API was absent. After the saved derivative was reopened clean, only the exact owned helper PID40236 was stopped. GPU ownership was handed to the controls task for its requested focused tests; do not reopen Unreal/Blender until that handoff returns.

`evidence.zip` and `index.json` retain the actual helper, requests/results, four images and geometry proof. The source is `artifacts/environment/cliff-projection-v1/CliffProjection.blend`, SHA256 `564670c7eb80b31732e249cfbefa9c768533137032abcf7813b71d5bcdf2d821`.

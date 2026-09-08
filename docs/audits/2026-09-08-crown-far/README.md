# Distant canopy review — 8 September 2026

**The two distant-canopy candidates were rejected. The saved 64-tree grove and its improved distance policy remain in production.** The environment still falls below the requested AAA quality.

The existing broadleaf campaign now uses source cycle 2/3 and native visual cycle 3/3. The final native cycle is closed; no fourth canopy render, shader retune or broad rollout is queued. Source cycle 3 was not used.

Blender MCP produced an 848-triangle asset with five masked projections, colour/AO and object-space normals. Three matched source comparisons show intersecting fins, duplicate trunks and dark centres. This asset was rejected before import.

The installed Unreal ImpostorBaker then generated a 12-by-12 hemisphere atlas with depth, base colour, normals, subsurface, roughness, specular and metallic data. The forward renderer requires capture switches, so three copied materials received those switches; all compiled without errors. The baker operated on a copy of the saved tree. The new last level has eight triangles, and exact native render-buffer comparisons preserve the four original detailed levels, including positions, indices, UVs, normals and tangents. Empty source material sections remain in the appended level; only section 3 contains its eight triangles.

A missing trailing slash in the baker's output folder created five misplaced outputs. Their paths were corrected through MCP. Loading the installed editor utility Blueprints also dirtied plugin editor state; those engine packages were not saved, and all 136 installed plugin file hashes are unchanged.

Fresh editor 47172 loaded the prepared assets. All eight candidate views and three matched distant baselines were reviewed. Close geometry remains detailed, but the grove turns pale at approximately 250 and 500 metres, and washes out to yellow-white overhead. The capture/shading mismatch is unresolved. This fails visual acceptance, so GPU timing and motion acceptance runs were not performed.

![Saved overhead appearance](saved-overhead.png)

![Rejected distant representation](rejected-impostor.png)

Unreal MCP restored the original mesh, all observed world fields and every HISM LOD policy. Nine unassigned generated assets were checked for external package referencers, archived with byte verification, and removed through MCP. All 1,265 production packages are byte-identical to the saved distance-policy checkpoint, including map `fceb7845b4f60204334854f1fa3263f6574b6e10c29bcbcea95b7581a7b4f666`. There are 336 observed actors and no dirty game packages. The six unrelated tracked edits, original Blender source and renderer configuration are preserved. The plugin was enabled only for the two editor launches; the project descriptor was not changed.

The saved distance-policy cost remains the earlier 1.49–1.58 ms contribution at 80 m; it is not a timing result for either rejected candidate. See the [saved policy audit](../2026-09-08-crown-distance/README.md).

Next: improve forest-floor material scale, variation and trunk contacts on existing terrain. Inspect current native bindings and Blender UV/geometry first; preserve terrain, roots, collisions, dock/departure routes and all parked canopy/cliff caps. Use a bounded close-view material/ground-cover study, then matched player/wide review and cost if visibly improved. Broader forest replacement requires a credible distant representation and remains unaccepted. AAA visuals, current combined packaging and the complete PSVR2 journey remain open.

`evidence.zip` and `index.json` retain the source study, native bake assets, failures, metadata, comparisons, restoration and cleanup. The nested native-asset archive is recoverable evidence, not shipping content. The built-in baker's design is documented by [Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/impostor-baker-plugin-in-unreal-engine).

Both Unreal editors exited normally, at 12:19:46 and 12:39:19 Sydney. Blender 46868 was explicitly stopped after its saved-clean receipt. No authoring process remains owned by this pass.

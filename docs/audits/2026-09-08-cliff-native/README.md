# First native cliff projection comparison: restored

Unreal MCP editor17200 verifies the current production baseline, then prepares two isolated assets in CliffProjection_V1. The material copies the existing parent/instance, retains the tint/cavity/depth/roughness/specular chain and current overrides, substitutes WorldAlignedTexture before tint and WorldAlignedNormal at the normal output, with world-space/high-quality normals and a1901.1407cm tile. Compilation passes:6samplers,1371pixel/357vertex instructions. These shader counts are not measured rendering cost.

Four held Game View cameras (beach, pier, aerial, close cliff) are captured before and after. Each retained image follows a held camera, warmup image and second settling interval. The transient preview changes only five cliff material overrides, with no package Modify or map save. Scene, foliage policies and original1,295package hashes remain preserved; only the two prepared material assets are added.

The candidate sharpens rock detail, but projects conspicuous diagonal bedding across sloped ledges. The large repeated masonry-like texture, regular shelves and abrupt scanned-patch joins remain apparent from beach/pier views. The aerial view provides little useful discrimination. This is not a sufficient overall visual improvement: native cycle1 is rejected. No runtime-cost campaign or production save is justified for this candidate.

RESTORE passes: all original bindings, observed world fields and original package hashes match; the production map remains byte-identical and assets clean. CLOSE passes and the editor exits normally. Two unbound candidate materials remain saved for inspection, not used by the production world. Source/native cycles are1/3 each; earlier cliff/cladding/heightfield caps stay closed.

Next source work must address material content and slope-dependent ledge patterning, rather than repeat this unchanged mapping or merely adjust normal strength. Full AAA appearance, stereo/native90Hz, combined packaging and actual PSVR2 shore-to-flight acceptance remain open. The controls task has separately completed audio/control commits73eaac39/2d1f7102; integrate those at a coordinated code checkpoint and rerun focused build/tests before new main headset acceptance.

`evidence.zip` and `index.json` preserve all native receipts, executed helpers,8retained images and warmup metadata, launch/exit log and package/world proofs. The two PNGs here show the matched beach comparison.

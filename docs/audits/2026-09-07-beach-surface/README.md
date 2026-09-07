# Beach surface — 2026-09-07

Saved progress toward the environment target; **AAA acceptance remains open**.

The production beach now uses a 4K scanned sand surface, a darker wet margin and irregular ground litter around the three coastal trees. Blender MCP prepared the source maps; Unreal MCP imported, compiled and assigned the material. The three preview cycles are exhausted; retain this result rather than tuning it again unchanged.

## Visual review

1. Calibrated sand at brightness 1.0 was too pale; root and wet transitions did not read. Texture streaming did not resolve the pale result.
2. Brightness 0.48 revealed grain and some ground cover. The beach remained too bright.
3. Brightness 0.28, bounded root coverage and stronger wet darkening produce visible grain and a shoreline transition. Saved after matched beach, pier, aerial and exterior review.

![Saved beach after reopening](final/beach.png)

The third cycle improves the previously flat beach. Root integration remains subtle, the wet transition is broad, and broad terrain terraces, coarse canopy, pier, aircraft and lighting still need work. Far-cliff holes appeared in editor 43048 captures; they disappear in fresh editor 38120 with the same saved asset bytes. Initial fresh captures also show unloaded texture detail. Final images were captured after streaming settled. These observations do not establish the underlying cause or runtime reliability.

## Assets and verification

- Source: [Poly Haven Coast Sand 04](https://polyhaven.com/a/coast_sand_04), [CC0](https://polyhaven.com/license), Dario Barresi and Rob Tuytel; measured tile 3.9 m. Acquisition provenance retains URLs, upstream MD5 and local SHA256.
- Three 4096-square maps: sRGB albedo, DirectX normal and linear AO/roughness/metallic. The first Blender colour roundtrip failed; explicit sRGB encoding repaired it, with maximum albedo roundtrip error 0.0000164. Failed output is retained in raw.zip.
- New native folder `/Game/SeaplaneVR/Environment/BeachSurface_V1`: three textures, one compiled parent and one material instance. The single beach component override changes; four other underwater sand components retain their material.
- Native save and fresh audit pass. All 313 observed actors and saved shader fields match after removing only Color/LinearColor allocation addresses from comparisons. First host comparison rejected those transient shader addresses; actual RGBA values match.
- Content: 1,114 packages, five new and one changed map; all 1,108 other packages unchanged. Six unrelated tracked edits remain unchanged. No geometry, collision, input or flight changes.
- UE 5.8 scalar parameter setter writes but returns false; native readback verifies assignments. No shader compile errors. No C++ change, so no unchanged native test suite or build was rerun.
- Owned Blender 41976 and Unreal editors 43048/38120 are closed. Blender source and native assets saved explicitly.

`raw.zip` retains MCP requests/results, the failed source attempt, three visual cycles, fresh captures, logs and process receipts. `content-delta.json` and `persistence.json` are compact checks. Current source is `artifacts/environment/beach-surface-v2`; recipes/profile are in `scripts/game/`.

No current package, PSVR2 visual approval, moving stereo performance or full Sense journey acceptance is claimed. Next: pier construction/detail and shoreline dressing, then remaining broad environment defects. Preserve earlier parked experiments and the existing physical route.

# Complete pine source inspection — 2026-09-07

Blender MCP inspected the CC0 [Poly Haven Pine Tree 01](https://polyhaven.com/a/pine_tree_01)
by Rico Cilliers and Rob Tuytel. The [license](https://polyhaven.com/license), exact
download URLs, provider MD5 values and local SHA256 hashes accompany 19 source files
(627,146,266 bytes) in `artifacts/environment/polyhaven-source/pine_tree_01`.
The original Blender file opened with script execution disabled and stayed clean.

Three complete trees have heights 20.40, 14.88 and 17.55 m. Their lowest supplied
LODs contain 416,451 / 267,343 / 347,991 triangles, too costly for direct mass
replacement. Variant B has 209,250 twig, 39,387 trunk, 14,046 bark/branch and
4,660 dead-branch triangles. Twig geometry has 6,665 connected pieces (median
8 triangles, maximum 231); the large branch pieces offer a simplification target.
The twig shader reads UVMap with an identity mapping and a separate opacity mask.

Next: prepare one bounded derivative with efficient twig surfaces and distant LODs,
then compare actual Unreal close and route views before any forest rollout. This
uses a complete source model; the parked procedural twig-authoring pilot remains
3/3 and must not be rerun. No new geometry authoring or visual cycle was used here.

The first metadata request returned HTTP403 without a project User-Agent; the
identified project request succeeded. One read-only detail probe tried unsupported
modifier IDProperties and failed; the revised observation records them unavailable.
Both failures are retained in `raw.zip`. No source or production asset was changed.
Owned Blender 35788 exited after a clean observation. EF9 remains the saved game
baseline; AAA, current packaging and actual PSVR2 acceptance remain open.

# Tree shape diagnosis — 2026-09-06

The coarse canopy needs asset work. Blender MCP finds flat shading in every source leaf
polygon; a temporary full-detail Unreal LOD control leaves the faceted near leaves visible.
No geometry, material, map or runtime settings were saved by this diagnosis.

Blender6676 opened the exact accepted source, SHA-256
`9b33bc0b83a61b5175c6877dbc5e07290c837d75446ef65377de7ae6446dfafc`.
The 21 prototypes contain 106,906 leaf polygons, all with smooth shading disabled.
Their 320,718 effective leaf corner normals lie within 0.041 degrees of the face normals;
100% are within 0.1 degrees. Thus custom-normal data does not supply smooth leaf shading.
All prototypes have no modifiers and unit scale. Source geometry/shading reads leave the
file clean and byte-identical. The dedicated Blender process then exits.

Unreal38256 verifies the complete saved palette scene and all 1,058 Content files.
BEGIN1 refuses before mutation because it counts 49 disabled historical foliage groups
alongside the 21 visible production groups. The corrected BEGIN2 explicitly verifies those
49 groups/8,086 instances have actor-hidden, component-invisible and hidden-in-game flags.
It requires exactly 21 visible production groups/18,367 instances, four LODs, automatic
component LOD policy and the saved 0/220000 cm culls. The failed source and receipt remain.

One temporary `foliage.ForceLOD 0` control passes native string/integer readbacks. The
baseline/full-detail/restored close images were inspected. Faceted leaf shapes remain in
the foreground. This is a controlled visual observation, not a per-draw GPU LOD/normal
buffer capture, and it does not prove LOD quality is solved everywhere. The installed HISM
renderer uses the global CVar as a zero-based LOD index; its per-component positive index
path should not be assumed to have ordinary StaticMeshComponent indexing semantics.

RESTORE/FINISH pass: global CVar returns to -1, Game View/camera restore, whole scene and
all saved Content remain unchanged. The clean editor exits. Current map remains
`f6daa6761ddc67e897869f8a08a45298db6a9fcddcd6839409c822c00218841e`.
No permanent forced LOD, package, native runtime suite or device acceptance follows.

Next: a bounded Blender derivative for source crown shading and leaf detail, retaining
the accepted originals. Inspect connected closed lobes versus flat leaf cards before
changing normals; the source contains both custom normals and disconnected patches.
Carry the actual normals through export/import and all LODs, compare the same close/wide
views, and preserve the palette/distance overlays. Changed bounds or instance scale need
fresh ground and route-clearance checks. Sparse coverage, repetitive trunks, streaked
ground, water, aircraft, moving stereo, full journey and AAA acceptance remain open.

[Manifest](manifest.json): 57 exact raw/source payloads, 10,313,282 bytes.

Full-detail diagnostic:

![Full-detail foliage control](control/full.png)

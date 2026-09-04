import unreal, json
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\probe_vc_result.json"
r = {"set_attempts": {}, "read": {}}

p = unreal.InterchangeGenericAssetsPipeline()
targets = {
    "mesh_pipeline": p.get_editor_property("mesh_pipeline"),
    "common_meshes_properties": p.get_editor_property("common_meshes_properties"),
}
cands = ["vertex_color_import_option", "vertex_color_import", "recompute_normals",
         "global_scale", "import_uniform_scale", "vertex_override_color"]
for tname, tobj in targets.items():
    for c in cands:
        try:
            v = tobj.get_editor_property(c)
            r["set_attempts"]["%s.%s" % (tname, c)] = "EXISTS -> %s" % str(v)[:80]
        except Exception as e:
            r["set_attempts"]["%s.%s" % (tname, c)] = "no (%s)" % str(e)[:90]

# The real test: read colours back off the imported mesh.
path = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes/Cliffs"
sm = unreal.EditorAssetLibrary.load_asset(path)
r["read"]["mesh_loaded"] = sm is not None
if sm:
    try:
        dm = unreal.DynamicMesh()
        dm, _ = unreal.GeometryScript_StaticMesh.copy_mesh_from_static_mesh(
            sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(),
            unreal.GeometryScriptMeshReadLOD())
        r["read"]["tri_count"] = unreal.GeometryScript_MeshQueries.get_triangle_count(dm)
        r["read"]["vert_count"] = unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
        has = unreal.GeometryScript_MeshQueries.get_has_vertex_colors(dm) if hasattr(
            unreal.GeometryScript_MeshQueries, "get_has_vertex_colors") else None
        r["read"]["has_vertex_colors_dynmesh"] = has
        info = unreal.GeometryScript_MeshQueries.get_mesh_info_string(dm)
        r["read"]["info"] = str(info)[:600]
    except Exception as e:
        r["read"]["error"] = str(e)[:400]
open(OUT, "w").write(json.dumps(r, indent=2, default=str))

import unreal, json
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\probe_vc2_result.json"
r = {}
r["gs_classes"] = [c for c in dir(unreal) if 'GeometryScript' in c and ('Mesh' in c or 'Static' in c)][:40]
path = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes/Cliffs"
sm = unreal.EditorAssetLibrary.load_asset(path)
r["note"]="StaticMesh has no has_vertex_colors property"
try:
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    fn = unreal.GeometryScriptLibrary_StaticMeshFunctions
    dm, ok = fn.copy_mesh_from_static_mesh(sm, dm, opts, lod)
    q = unreal.GeometryScriptLibrary_MeshQueryFunctions
    r["verts"] = q.get_num_vertex_ids(dm)
    r["tris"] = q.get_num_triangle_ids(dm)
    r["has_colors"] = q.get_has_vertex_colors(dm)
    # sample actual colours
    samples = []
    n = q.get_num_vertex_ids(dm)
    for i in range(0, n, max(1, n // 12)):
        c, valid = q.get_vertex_color(dm, i)
        samples.append([round(c.r,4), round(c.g,4), round(c.b,4), round(c.a,4), bool(valid)])
        if len(samples) >= 12: break
    r["color_samples"] = samples
    alphas = [s[3] for s in samples]
    r["alpha_min"] = min(alphas) if alphas else None
    r["alpha_max"] = max(alphas) if alphas else None
except Exception as e:
    import traceback; r["error"] = traceback.format_exc()[:900]
open(OUT, "w").write(json.dumps(r, indent=2, default=str))

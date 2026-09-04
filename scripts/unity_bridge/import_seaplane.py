"""
Import the flying boat's meshes.

WHY THIS EXISTS
    `place_seaplane.py` found 45 assets under /Game/Generated/Island/Hero and matched none of
    them: 22 of those are materials (MAT_Seaplane_part_N) and 22 are normal-map TEXTURES
    (SEAPLANE_part_N_primitive0_normal). The static meshes were never imported. The name looked
    like a mesh, which is why it took a type check to notice.

    So the aircraft comes in here from source, using the same Interchange path that already
    works for the island, with the same discipline: every pipeline property set on its own and
    its outcome recorded, because a single try/except around the block is exactly how the
    island first imported with DEFAULT settings while reporting success.
"""
import unreal, os, json, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "assets", "source", "Seaplane_Source.glb")
DEST = "/Game/Generated/UnityIsland/Seaplane"
RESULT = os.path.join(HERE, "import_seaplane_result.json")

res = {"errors": [], "applied": {}}


def setp(obj, name, value):
    try:
        obj.set_editor_property(name, value)
        res["applied"][name] = "ok"
        return True
    except Exception as e:
        res["applied"][name] = "FAILED: %s" % str(e)[:120]
        return False


try:
    if not os.path.isfile(SRC):
        raise RuntimeError("no source glb at " + SRC)
    res["source"] = SRC
    res["source_mb"] = round(os.path.getsize(SRC) / 1048576.0, 1)

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", SRC)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)

    pipeline = unreal.InterchangeGenericAssetsPipeline()
    common = pipeline.get_editor_property("common_meshes_properties")
    setp(common, "recompute_normals", False)

    mesh_pipe = pipeline.get_editor_property("mesh_pipeline")
    # Nanite OFF. This project's renderer is forward-shaded for PSVR2 and Nanite is disabled
    # engine-wide; an import that quietly enables it produced 663 vertices standing in for
    # 299,095 on the island, and reported a clean import while doing it.
    setp(mesh_pipe, "build_nanite", False)
    setp(mesh_pipe, "combine_static_meshes", False)

    task.set_editor_property("options", pipeline)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    imported = list(task.get_editor_property("imported_object_paths") or [])
    res["imported_count"] = len(imported)

    # Count what actually arrived as a StaticMesh, by TYPE and not by name. The whole reason
    # this file exists is that 22 things named SEAPLANE_part_* turned out to be textures.
    eas = unreal.EditorAssetLibrary
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        ar.scan_paths_synchronous([DEST], True)
    except Exception as e:
        res["errors"].append("registry scan: %s" % str(e)[:120])

    meshes, others = [], {}
    for p in (eas.list_assets(DEST, recursive=True) or []):
        a = eas.load_asset(p)
        cls = a.get_class().get_name() if a else "None"
        if isinstance(a, unreal.StaticMesh):
            meshes.append({"name": p.split("/")[-1].split(".")[0],
                           "verts": a.get_num_vertices(0),
                           "tris": a.get_num_triangles(0)})
        else:
            others[cls] = others.get(cls, 0) + 1

    res["static_meshes"] = len(meshes)
    res["other_asset_types"] = others
    res["mesh_sample"] = sorted(meshes, key=lambda m: -m["tris"])[:8]
    res["total_tris"] = sum(m["tris"] for m in meshes)
    res["ok"] = len(meshes) > 0 and res["total_tris"] > 100
    if not res["ok"]:
        res["errors"].append(
            "import produced %d static meshes / %d triangles" % (len(meshes), res["total_tris"]))
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1200])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[seaplane-import] wrote " + RESULT)

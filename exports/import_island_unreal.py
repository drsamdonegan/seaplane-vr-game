"""Unreal Engine import script for the Blender island package.

Run inside Unreal:  Tools > Execute Python Script, or
    py "<path>/exports/import_island_unreal.py"

Imports exports/fbx/Island_Sectors.fbx into /Game/Island, preserving world
transforms and vertex colours, wiring the supplied COL_ meshes as complex
collision, and enabling Nanite on the sectors flagged in exports/manifest.json.
"""
import unreal, json, os

PKG_ROOT = "/Game/Island"
HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.join(HERE, "fbx", "Island_Sectors.fbx")
MANIFEST = json.load(open(os.path.join(HERE, "manifest.json")))

FOLDERS = ["Geometry", "Collision", "Materials", "Textures", "Foliage", "Maps"]


def ensure_folders():
    for f in FOLDERS:
        p = f"{PKG_ROOT}/{f}"
        if not unreal.EditorAssetLibrary.does_directory_exist(p):
            unreal.EditorAssetLibrary.make_directory(p)


def build_import_task():
    opts = unreal.FbxImportUI()
    opts.set_editor_property("import_mesh", True)
    opts.set_editor_property("import_textures", False)
    opts.set_editor_property("import_materials", False)
    opts.set_editor_property("import_as_skeletal", False)
    opts.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = opts.static_mesh_import_data
    # The FBX is authored in metres with Z up and world-space transforms baked in.
    sm.set_editor_property("import_uniform_scale", 100.0)      # metres -> Unreal cm
    sm.set_editor_property("convert_scene", True)
    sm.set_editor_property("force_front_x_axis", False)
    sm.set_editor_property("convert_scene_unit", False)
    sm.set_editor_property("combine_meshes", False)            # keep sectors separate
    sm.set_editor_property("generate_lightmap_u_vs", True)
    sm.set_editor_property("auto_generate_collision", False)   # we supply our own
    sm.set_editor_property("remove_degenerates", True)
    sm.set_editor_property("build_reversed_index_buffer", False)
    sm.set_editor_property("vertex_color_import_option",
                           unreal.VertexColorImportOption.REPLACE)
    sm.set_editor_property("normal_import_method",
                           unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS_AND_TANGENTS)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", FBX)
    task.set_editor_property("destination_path", f"{PKG_ROOT}/Geometry")
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("options", opts)
    return task


def enable_nanite(asset_path, enabled):
    a = unreal.EditorAssetLibrary.load_asset(asset_path)
    if not isinstance(a, unreal.StaticMesh):
        return False
    ns = a.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", enabled)
    a.set_editor_property("nanite_settings", ns)
    unreal.EditorAssetLibrary.save_asset(asset_path)
    return True


def wire_complex_collision(sector, col_name):
    sp = f"{PKG_ROOT}/Geometry/{sector}"
    cp = f"{PKG_ROOT}/Geometry/{col_name}"
    if not (unreal.EditorAssetLibrary.does_asset_exist(sp)
            and unreal.EditorAssetLibrary.does_asset_exist(cp)):
        return False
    mesh = unreal.EditorAssetLibrary.load_asset(sp)
    col = unreal.EditorAssetLibrary.load_asset(cp)
    bs = mesh.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag",
                               unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    mesh.set_editor_property("complex_collision_mesh", col)
    unreal.EditorAssetLibrary.save_asset(sp)
    # collision proxies must never render
    cbs = col.get_editor_property("body_setup")
    if cbs:
        cbs.set_editor_property("collision_trace_flag",
                                unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    unreal.EditorAssetLibrary.save_asset(cp)
    return True


def place_sectors():
    """Sectors are authored in world space with identity transforms, so every actor
    goes to the origin and the geometry lands where it was built."""
    placed = []
    for name in MANIFEST["sectors"]:
        p = f"{PKG_ROOT}/Geometry/{name}"
        if not unreal.EditorAssetLibrary.does_asset_exist(p):
            unreal.log_warning(f"missing {p}")
            continue
        mesh = unreal.EditorAssetLibrary.load_asset(p)
        actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
            mesh, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        if actor:
            actor.set_actor_label(name)
            actor.set_folder_path("Island/Geometry")
            placed.append(name)
    return placed


def main():
    ensure_folders()
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([build_import_task()])
    n_nanite = 0
    for name, info in MANIFEST["sectors"].items():
        if enable_nanite(f"{PKG_ROOT}/Geometry/{name}", bool(info.get("nanite"))):
            n_nanite += int(bool(info.get("nanite")))
        col = info.get("collision", {}).get("object", "")
        if col.startswith("COL_"):
            wire_complex_collision(name, col)
    placed = place_sectors()
    unreal.log(f"[Island] imported {len(MANIFEST['sectors'])} sectors, "
               f"Nanite on {n_nanite}, placed {len(placed)} actors")
    unreal.log("[Island] NEXT: reconstruct materials (triplanar limestone / sand), "
               "add water, then run scripts/foliage from exports/foliage/*.csv")


if __name__ == "__main__":
    main()

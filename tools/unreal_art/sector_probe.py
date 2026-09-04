"""Do the Island_Sectors_* meshes hold the high-detail geometry, and why don't they render?"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
out = {"meshes": {}, "actors": {}}

ar = unreal.AssetRegistryHelpers.get_asset_registry()
total = 0
for a in ar.get_assets_by_path("/Game/Generated/Island/Geometry", recursive=True):
    if str(a.asset_class_path.asset_name) != "StaticMesh":
        continue
    name = str(a.asset_name)
    sm = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
    if not sm:
        continue
    try:
        t = sm.get_num_triangles(0)
        v = sm.get_num_vertices(0)
    except Exception as e:
        t = v = "ERR"
    d = {"tris": t, "verts": v, "lods": sm.get_num_lods()}
    try:
        d["nanite"] = str(sm.get_editor_property("nanite_settings").enabled)
    except Exception:
        pass
    out["meshes"][name] = d
    if isinstance(t, int) and name.startswith("Island_Sectors_SM_"):
        total += t
out["sector_SM_total_tris"] = total

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for act in eas.get_all_level_actors():
    lbl = act.get_actor_label()
    if not lbl.startswith("A_Island_Sectors_SM_"):
        continue
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    if not c:
        continue
    d = {"actor_hidden": bool(act.get_editor_property("hidden")),
         "comp_visible": bool(c.get_editor_property("visible")),
         "comp_hidden_in_game": bool(c.get_editor_property("hidden_in_game")),
         "mesh": c.static_mesh.get_name() if c.static_mesh else None,
         "mats": [m.get_name() if m else None for m in c.get_materials()],
         "scale": str(act.get_actor_scale3d())}
    b = act.get_actor_bounds(False)
    d["extent_m"] = [round(b[1].x / 100, 1), round(b[1].y / 100, 1), round(b[1].z / 100, 1)]
    out["actors"][lbl] = d

open(os.path.join(SP, "out", "sector_probe.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()

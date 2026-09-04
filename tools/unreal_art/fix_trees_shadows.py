"""Re-import the umbrella pines in place and restore the rim-shadow rule.

apply_scatter.py sets cast_shadow=True on every component it creates, which silently
undoes the rim fix: trees on the bowl edge overhang the lagoon and throw large dark
blobs across the water and the far wall. Rule: plateau canopy casts, rim canopy does not.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment"
info = {}

task = unreal.AssetImportTask()
task.filename = os.environ["SEAPLANE_PINES"]
task.destination_path = PKG + "/Trees"
task.automated = True
task.replace_existing = True
task.save = True
opts = unreal.FbxImportUI()
opts.set_editor_property("import_mesh", True)
opts.set_editor_property("import_textures", False)
opts.set_editor_property("import_materials", False)
opts.set_editor_property("import_as_skeletal", False)
opts.static_mesh_import_data.set_editor_property("combine_meshes", False)
opts.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", True)
opts.static_mesh_import_data.set_editor_property("import_uniform_scale", 1.0)
task.options = opts
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

info["pines"] = {}
for n in ("A", "B", "C", "D"):
    m = unreal.EditorAssetLibrary.load_asset(PKG + "/Trees/SM_Pine_" + n)
    if m:
        b = m.get_bounds().box_extent
        info["pines"]["SM_Pine_" + n] = {
            "tris": m.get_num_triangles(0),
            "half_w_m": round(max(b.x, b.y) / 100.0, 2),
            "half_h_m": round(b.z / 100.0, 2),
            "width_over_height": round(max(b.x, b.y) / b.z, 2)}

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

casts, quiet = [], []
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if not lbl.startswith("VegHISM_"):
        continue
    # only the plateau canopy casts; rim trees overhang the lagoon
    on = lbl.startswith("VegHISM_canopy_")
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        c.set_editor_property("cast_shadow", on)
        try:
            c.set_editor_property("cast_dynamic_shadow", on)
        except Exception:
            pass
    (casts if on else quiet).append(lbl)

info["shadow_casters"] = casts
info["shadow_off_count"] = len(quiet)
info["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "fix_trees_shadows.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

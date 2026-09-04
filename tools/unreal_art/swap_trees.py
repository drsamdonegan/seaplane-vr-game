"""Import the generated pines and swap them onto the existing canopy actors.

The reference canopy is pine, not the blob crowns the build ships. Transforms are kept;
only the mesh, material and a calibrated scale change.
"""
import unreal, os, json, random

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.environ["SEAPLANE_TREES"])) if os.environ.get("SEAPLANE_TREES") else {}
PKG = "/Game/SeaplaneVR/Environment"
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
random.seed(CFG.get("seed", 5))
info = {}

# ---------------- import ----------------
task = unreal.AssetImportTask()
task.filename = CFG.get("fbx", os.path.join(os.path.dirname(SP), "..", "exports", "fbx", "SM_Pines.fbx"))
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
tools.import_asset_tasks([task])

ar = unreal.AssetRegistryHelpers.get_asset_registry()
pines = []
for a in ar.get_assets_by_path(PKG + "/Trees", recursive=True):
    if str(a.asset_class_path.asset_name) == "StaticMesh":
        m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        if m:
            pines.append(m)
info["pines_imported"] = [p.get_name() for p in pines]
if not pines:
    open(os.path.join(SP, "out", "swap_trees.json"), "w").write(json.dumps(info, indent=1))
    unreal.SystemLibrary.quit_editor()
    raise SystemExit

# ---------------- bark material ----------------
bp = PKG + "/Materials/M_Bark_Island"
if not unreal.EditorAssetLibrary.does_asset_exist(bp):
    bm = tools.create_asset("M_Bark_Island", PKG + "/Materials", unreal.Material,
                            unreal.MaterialFactoryNew())
    c = MEL.create_material_expression(bm, unreal.MaterialExpressionVectorParameter, -400, 0)
    c.set_editor_property("parameter_name", "BarkColor")
    c.set_editor_property("default_value", unreal.LinearColor(0.045, 0.030, 0.020, 1.0))
    MEL.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = MEL.create_material_expression(bm, unreal.MaterialExpressionScalarParameter, -400, 160)
    r.set_editor_property("parameter_name", "BarkRough")
    r.set_editor_property("default_value", 0.92)
    MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(bm)
    unreal.EditorAssetLibrary.save_asset(bp)
bark = unreal.EditorAssetLibrary.load_asset(bp)
leaf = unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/" + CFG.get("leaf_mi", "MI_Leaves_Mid"))

for p in pines:
    sms = p.get_editor_property("static_materials")
    for i in range(len(sms)):
        p.set_material(i, bark if i == 0 else leaf)
    unreal.EditorAssetLibrary.save_asset(p.get_path_name().split(".")[0])

# ---------------- swap ----------------
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

before_h = []
swapped = 0
skipped_hidden = 0
scale_mul = CFG.get("scale_mul", 1.0)
for act in eas.get_all_level_actors():
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh:
        continue
    if "TropicalTree" not in c.static_mesh.get_name():
        continue
    if act.get_editor_property("hidden"):
        skipped_hidden += 1
        continue
    if len(before_h) < 5:
        b = act.get_actor_bounds(False)
        before_h.append(round(b[1].z * 2 / 100.0, 1))
    p = random.choice(pines)
    c.set_static_mesh(p)
    for i in range(c.get_num_materials()):
        c.set_material(i, bark if i == 0 else leaf)
    # absolute scale from a target height, so re-runs do not compound
    mh = p.get_bounds().box_extent.z * 2.0
    target = random.uniform(*CFG.get("height_range_m", [5.0, 12.0])) * 100.0
    s = (target / mh) * scale_mul if mh > 1e-3 else scale_mul
    act.set_actor_scale3d(unreal.Vector(s, s, s))
    act.set_actor_rotation(unreal.Rotator(0, 0, random.uniform(0, 360)), False)
    swapped += 1

info["swapped"] = swapped
info["skipped_hidden"] = skipped_hidden
info["sample_height_before_m"] = before_h
after_h = []
for act in eas.get_all_level_actors():
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    if c and c.static_mesh and "Pine" in c.static_mesh.get_name() and len(after_h) < 5:
        b = act.get_actor_bounds(False)
        after_h.append(round(b[1].z * 2 / 100.0, 1))
info["sample_height_after_m"] = after_h
info["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "swap_trees.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

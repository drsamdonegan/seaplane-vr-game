"""Rebuild the sky material using the sphere's own UV0 (robust, no world-pos math)."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment"
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
info = {}

task = unreal.AssetImportTask()
task.filename = os.path.join(SP, "T_Sky_Island.png")
task.destination_path = PKG + "/Textures"
task.destination_name = "T_Sky_Island"
task.automated = True
task.replace_existing = True
task.save = True
tools.import_asset_tasks([task])
tex = unreal.EditorAssetLibrary.load_asset(PKG + "/Textures/T_Sky_Island")
if tex:
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("never_stream", True)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_SKYBOX)
    unreal.EditorAssetLibrary.save_asset(PKG + "/Textures/T_Sky_Island")
info["tex"] = [tex.blueprint_get_size_x(), tex.blueprint_get_size_y()] if tex else None

mpath = PKG + "/Materials/M_Sky_Island"
if unreal.EditorAssetLibrary.does_asset_exist(mpath):
    unreal.EditorAssetLibrary.delete_asset(mpath)
mat = tools.create_asset("M_Sky_Island", PKG + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
mat.set_editor_property("two_sided", True)


def X(cls, x, y):
    return MEL.create_material_expression(mat, cls, x, y)


uv = X(unreal.MaterialExpressionTextureCoordinate, -900, 0)

# UV transform so the texture can be flipped/rotated to match sphere unwrap
scale = X(unreal.MaterialExpressionVectorParameter, -900, 180)
scale.set_editor_property("parameter_name", "UVScale")
scale.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 0.0, 0.0))
offs = X(unreal.MaterialExpressionVectorParameter, -900, 340)
offs.set_editor_property("parameter_name", "UVOffset")
offs.set_editor_property("default_value", unreal.LinearColor(0.0, 0.0, 0.0, 0.0))
sm = X(unreal.MaterialExpressionComponentMask, -700, 180)
sm.set_editor_property("r", True); sm.set_editor_property("g", True)
sm.set_editor_property("b", False); sm.set_editor_property("a", False)
MEL.connect_material_expressions(scale, "", sm, "")
om = X(unreal.MaterialExpressionComponentMask, -700, 340)
om.set_editor_property("r", True); om.set_editor_property("g", True)
om.set_editor_property("b", False); om.set_editor_property("a", False)
MEL.connect_material_expressions(offs, "", om, "")

mul = X(unreal.MaterialExpressionMultiply, -500, 60)
MEL.connect_material_expressions(uv, "", mul, "A")
MEL.connect_material_expressions(sm, "", mul, "B")
add = X(unreal.MaterialExpressionAdd, -330, 120)
MEL.connect_material_expressions(mul, "", add, "A")
MEL.connect_material_expressions(om, "", add, "B")

samp = X(unreal.MaterialExpressionTextureSampleParameter2D, -150, 60)
samp.set_editor_property("parameter_name", "SkyTex")
samp.set_editor_property("texture", tex)
MEL.connect_material_expressions(add, "", samp, "UVs")

bright = X(unreal.MaterialExpressionScalarParameter, -150, 320)
bright.set_editor_property("parameter_name", "SkyBrightness")
bright.set_editor_property("default_value", 1.0)
out = X(unreal.MaterialExpressionMultiply, 60, 120)
MEL.connect_material_expressions(samp, "RGB", out, "A")
MEL.connect_material_expressions(bright, "", out, "B")
info["emissive_connected"] = bool(
    MEL.connect_material_property(out, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR))
MEL.recompile_material(mat)
unreal.EditorAssetLibrary.save_asset(mpath)

mipath = PKG + "/Materials/MI_Sky_Island"
if unreal.EditorAssetLibrary.does_asset_exist(mipath):
    unreal.EditorAssetLibrary.delete_asset(mipath)
mi = tools.create_asset("MI_Sky_Island", PKG + "/Materials",
                        unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, mat)
unreal.EditorAssetLibrary.save_asset(mipath)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
sky = A.get("ENV_SkySphere")
if sky:
    sky.static_mesh_component.set_material(0, mi)
    info["assigned"] = True
les.save_current_level()
open(os.path.join(SP, "sky_mat_uv.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

"""Masked material for the pine needle cards.

Cards need an opacity mask, two-sided shading and -- the trap this project has hit
before -- bUsedWithInstancedStaticMeshes, or every HISM silently falls back to the
default grey. Per-instance random drives a slight hue/brightness shift so a forest of
identical cards does not read as a repeated stamp.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment"
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
info = {}

# import the card texture
t = unreal.AssetImportTask()
t.filename = os.path.join(SP, "T_Needle_Card.png")
t.destination_path = PKG + "/Textures"
t.destination_name = "T_Needle_Card"
t.automated = True; t.replace_existing = True; t.save = True
tools.import_asset_tasks([t])
tex = unreal.EditorAssetLibrary.load_asset(PKG + "/Textures/T_Needle_Card")
if tex:
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("compression_settings",
                            unreal.TextureCompressionSettings.TC_DEFAULT)
    unreal.EditorAssetLibrary.save_asset(PKG + "/Textures/T_Needle_Card")
info["texture"] = bool(tex)

path = PKG + "/Materials/M_Needle_Card"
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)
m = tools.create_asset("M_Needle_Card", PKG + "/Materials", unreal.Material,
                       unreal.MaterialFactoryNew())
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
m.set_editor_property("two_sided", True)
m.set_editor_property("opacity_mask_clip_value", 0.33)
m.set_editor_property("used_with_instanced_static_meshes", True)
m.set_editor_property("used_with_static_lighting", True)


def X(c, x, y):
    return MEL.create_material_expression(m, c, x, y)


def S(n, v, x, y):
    e = X(unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", n)
    e.set_editor_property("default_value", v)
    return e


def V(n, c, x, y):
    e = X(unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", n)
    e.set_editor_property("default_value", unreal.LinearColor(*c))
    return e


smp = X(unreal.MaterialExpressionTextureSampleParameter2D, -1100, 0)
smp.set_editor_property("parameter_name", "NeedleTex")
smp.set_editor_property("texture", tex)

# per-instance variation: darker/lighter trees in the same stand
pir = X(unreal.MaterialExpressionPerInstanceRandom, -1100, 420)
varamt = S("NeedleVar", 0.42, -1100, 500)
vmul = X(unreal.MaterialExpressionMultiply, -930, 450)
MEL.connect_material_expressions(pir, "", vmul, "A")
MEL.connect_material_expressions(varamt, "", vmul, "B")
one = S("NeedleOne", 1.0, -1100, 580)
vsum = X(unreal.MaterialExpressionAdd, -780, 470)
MEL.connect_material_expressions(one, "", vsum, "A")
MEL.connect_material_expressions(vmul, "", vsum, "B")

tint = V("NeedleTint", (0.62, 0.80, 0.42, 1.0), -1100, 200)
c1 = X(unreal.MaterialExpressionMultiply, -700, 60)
MEL.connect_material_expressions(smp, "RGB", c1, "A")
MEL.connect_material_expressions(tint, "", c1, "B")
c2 = X(unreal.MaterialExpressionMultiply, -520, 60)
MEL.connect_material_expressions(c1, "", c2, "A")
MEL.connect_material_expressions(vsum, "", c2, "B")
c3 = X(unreal.MaterialExpressionMultiply, -340, 60)
MEL.connect_material_expressions(c2, "", c3, "A")
MEL.connect_material_expressions(S("NeedleBrightness", 0.62, -520, 200), "", c3, "B")

MEL.connect_material_property(c3, "", unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(smp, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
MEL.connect_material_property(S("NeedleRough", 0.72, -340, 320), "",
                              unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(S("NeedleSpec", 0.16, -340, 400), "",
                              unreal.MaterialProperty.MP_SPECULAR)

MEL.recompile_material(m)
unreal.EditorAssetLibrary.save_asset(path)
info["material"] = path

mi_path = PKG + "/Materials/MI_Needle_Card"
if not unreal.EditorAssetLibrary.does_asset_exist(mi_path):
    mi = tools.create_asset("MI_Needle_Card", PKG + "/Materials",
                            unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, m)
    unreal.EditorAssetLibrary.save_asset(mi_path)
info["instance"] = mi_path
open(os.path.join(SP, "out", "build_needle_mat.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

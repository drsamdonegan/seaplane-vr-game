"""Water surface with world-space ripple tiling (the ocean plane is 6 km across,
so UV-space tiling has to be very high to give metre-scale waves and sparkle)."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment"
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
info = {}

wn = unreal.EditorAssetLibrary.load_asset(PKG + "/Textures/T_Water_Normal")
p = PKG + "/Materials/M_Water_Island"
if unreal.EditorAssetLibrary.does_asset_exist(p):
    unreal.EditorAssetLibrary.delete_asset(p)
m = tools.create_asset("M_Water_Island", PKG + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
m.set_editor_property("two_sided", True)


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


MEL.connect_material_property(V("WaterColor", (0.010, 0.055, 0.062, 1.0), -900, 0), "",
                              unreal.MaterialProperty.MP_BASE_COLOR)

fres = X(unreal.MaterialExpressionFresnel, -900, 240)
fres.set_editor_property("exponent", 4.0)
fres.set_editor_property("base_reflect_fraction", 0.04)
ol = X(unreal.MaterialExpressionLinearInterpolate, -560, 280)
MEL.connect_material_expressions(S("OpacityFlat", 0.38, -900, 400), "", ol, "A")
MEL.connect_material_expressions(S("OpacityEdge", 0.85, -900, 490), "", ol, "B")
MEL.connect_material_expressions(fres, "", ol, "Alpha")
MEL.connect_material_property(ol, "", unreal.MaterialProperty.MP_OPACITY)

time = X(unreal.MaterialExpressionTime, -2000, 760)


def layer(pname, tiling, sx, sy, y):
    uv = X(unreal.MaterialExpressionTextureCoordinate, -1850, y)
    t = S(pname + "Tiling", tiling, -1850, y + 110)
    tu = X(unreal.MaterialExpressionMultiply, -1650, y + 40)
    MEL.connect_material_expressions(uv, "", tu, "A")
    MEL.connect_material_expressions(t, "", tu, "B")
    pan = X(unreal.MaterialExpressionPanner, -1450, y + 40)
    pan.set_editor_property("speed_x", sx)
    pan.set_editor_property("speed_y", sy)
    MEL.connect_material_expressions(tu, "", pan, "Coordinate")
    MEL.connect_material_expressions(time, "", pan, "Time")
    s = X(unreal.MaterialExpressionTextureSampleParameter2D, -1240, y + 40)
    s.set_editor_property("parameter_name", pname)
    s.set_editor_property("texture", wn)
    s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    MEL.connect_material_expressions(pan, "", s, "UVs")
    return s


# 6 km plane: tiling 3000 -> ~2 m waves, 9000 -> ~0.7 m chop, 26000 -> sparkle
a = layer("WaveA", 3000.0, 0.010, 0.006, 620)
b = layer("WaveB", 9000.0, -0.017, 0.012, 860)
c = layer("WaveC", 26000.0, 0.030, -0.022, 1100)
s1 = X(unreal.MaterialExpressionAdd, -1000, 720)
MEL.connect_material_expressions(a, "RGB", s1, "A")
MEL.connect_material_expressions(b, "RGB", s1, "B")
cw = X(unreal.MaterialExpressionMultiply, -1000, 1100)
MEL.connect_material_expressions(c, "RGB", cw, "A")
MEL.connect_material_expressions(S("SparkleAmount", 0.55, -1200, 1220), "", cw, "B")
s2 = X(unreal.MaterialExpressionAdd, -820, 820)
MEL.connect_material_expressions(s1, "", s2, "A")
MEL.connect_material_expressions(cw, "", s2, "B")
ns = X(unreal.MaterialExpressionMultiply, -640, 820)
MEL.connect_material_expressions(s2, "", ns, "A")
MEL.connect_material_expressions(S("WaveStrength", 0.55, -820, 960), "", ns, "B")
MEL.connect_material_property(ns, "", unreal.MaterialProperty.MP_NORMAL)

MEL.connect_material_property(S("WaterRough", 0.045, -560, 600), "",
                              unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(S("WaterSpec", 0.30, -560, 680), "",
                              unreal.MaterialProperty.MP_SPECULAR)
MEL.recompile_material(m)
unreal.EditorAssetLibrary.save_asset(p)

ip = PKG + "/Materials/MI_Water_Island"
if unreal.EditorAssetLibrary.does_asset_exist(ip):
    unreal.EditorAssetLibrary.delete_asset(ip)
mi = tools.create_asset("MI_Water_Island", PKG + "/Materials", unreal.MaterialInstanceConstant,
                        unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, m)
unreal.EditorAssetLibrary.save_asset(ip)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for act in eas.get_all_level_actors():
    cc = act.get_component_by_class(unreal.StaticMeshComponent)
    if not cc:
        continue
    for i, mm in enumerate(cc.get_materials()):
        if mm and mm.get_name() in ("M_Island_Water", "MI_Water_Island"):
            cc.set_material(i, mi); n += 1
info["water_assigned"] = n
les.save_current_level()
open(os.path.join(SP, "build_water2.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

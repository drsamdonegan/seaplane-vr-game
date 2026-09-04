"""Rock/sand rebuilt on the new tileable limestone, with a live tiling control."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment"
GEN = "/Game/Generated/Island/Materials/Textures/"
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
info = {}


def imp(png, name, srgb, normal=False):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SP, png)
    t.destination_path = PKG + "/Textures"
    t.destination_name = name
    t.automated = True; t.replace_existing = True; t.save = True
    tools.import_asset_tasks([t])
    a = unreal.EditorAssetLibrary.load_asset(PKG + "/Textures/" + name)
    if a:
        a.set_editor_property("srgb", srgb)
        if normal:
            a.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            a.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
        unreal.EditorAssetLibrary.save_asset(PKG + "/Textures/" + name)
    return a


rb = imp("T_Rock_Base.png", "T_Rock_Base", True)
rn = imp("T_Rock_Normal.png", "T_Rock_Normal", False, normal=True)
rr = imp("T_Rock_Rough.png", "T_Rock_Rough", False)
info["textures"] = [bool(rb), bool(rn), bool(rr)]


def build(name, prefix, base_tex, norm_tex, rough_tex, d):
    p = PKG + "/Materials/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        unreal.EditorAssetLibrary.delete_asset(p)
    m = tools.create_asset(name, PKG + "/Materials", unreal.Material, unreal.MaterialFactoryNew())

    def X(c, x, y):
        return MEL.create_material_expression(m, c, x, y)

    def S(n, v, x, y):
        e = X(unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property("parameter_name", n); e.set_editor_property("default_value", v)
        return e

    def V(n, c, x, y):
        e = X(unreal.MaterialExpressionVectorParameter, x, y)
        e.set_editor_property("parameter_name", n)
        e.set_editor_property("default_value", unreal.LinearColor(*c))
        return e

    # shared tiled UVs
    uv = X(unreal.MaterialExpressionTextureCoordinate, -2400, 0)
    til = S(prefix + "Tiling", d["tiling"], -2400, 140)
    tuv = X(unreal.MaterialExpressionMultiply, -2200, 40)
    MEL.connect_material_expressions(uv, "", tuv, "A")
    MEL.connect_material_expressions(til, "", tuv, "B")

    def samp(t, n, x, y, sampler=None):
        s = X(unreal.MaterialExpressionTextureSampleParameter2D, x, y)
        s.set_editor_property("parameter_name", n); s.set_editor_property("texture", t)
        if sampler:
            s.set_editor_property("sampler_type", sampler)
        MEL.connect_material_expressions(tuv, "", s, "UVs")
        return s

    def depth(pname, dv, x, y):
        wp = X(unreal.MaterialExpressionWorldPosition, x, y)
        mz = X(unreal.MaterialExpressionComponentMask, x + 170, y)
        mz.set_editor_property("r", False); mz.set_editor_property("g", False)
        mz.set_editor_property("b", True); mz.set_editor_property("a", False)
        MEL.connect_material_expressions(wp, "", mz, "")
        ng = X(unreal.MaterialExpressionMultiply, x + 330, y)
        MEL.connect_material_expressions(mz, "", ng, "A")
        MEL.connect_material_expressions(S(prefix + "ZS" + pname, -1.0, x + 170, y + 100), "", ng, "B")
        dv2 = X(unreal.MaterialExpressionDivide, x + 490, y)
        MEL.connect_material_expressions(ng, "", dv2, "A")
        MEL.connect_material_expressions(S(pname, dv, x + 330, y + 100), "", dv2, "B")
        st = X(unreal.MaterialExpressionSaturate, x + 640, y)
        MEL.connect_material_expressions(dv2, "", st, "")
        return st

    bc = samp(base_tex, prefix + "Base", -1950, 0)
    tint = V(prefix + "Tint", d["tint"], -1950, -230)
    t1 = X(unreal.MaterialExpressionMultiply, -1600, -80)
    MEL.connect_material_expressions(bc, "RGB", t1, "A")
    MEL.connect_material_expressions(tint, "", t1, "B")
    t2 = X(unreal.MaterialExpressionMultiply, -1430, -80)
    MEL.connect_material_expressions(t1, "", t2, "A")
    MEL.connect_material_expressions(S(prefix + "Brightness", d["bright"], -1600, 60), "", t2, "B")

    da = depth(prefix + "AbsorbDepth", d["absorb_depth"], -2400, 700)
    wht = X(unreal.MaterialExpressionConstant3Vector, -1500, 640)
    wht.set_editor_property("constant", unreal.LinearColor(1, 1, 1, 1))
    ab = V(prefix + "AbsorbColor", d["absorb"], -1500, 780)
    am = X(unreal.MaterialExpressionLinearInterpolate, -1250, 700)
    MEL.connect_material_expressions(wht, "", am, "A")
    MEL.connect_material_expressions(ab, "", am, "B")
    MEL.connect_material_expressions(da, "", am, "Alpha")
    sh = X(unreal.MaterialExpressionMultiply, -1000, 200)
    MEL.connect_material_expressions(t2, "", sh, "A")
    MEL.connect_material_expressions(am, "", sh, "B")

    dd = depth(prefix + "DeepDepth", d["deep_depth"], -2400, 1100)
    dp = X(unreal.MaterialExpressionPower, -1500, 1100)
    MEL.connect_material_expressions(dd, "", dp, "Base")
    MEL.connect_material_expressions(S(prefix + "DeepCurve", d["deep_curve"], -1700, 1200), "", dp, "Exp")
    dc = V(prefix + "DeepColor", d["deep"], -1250, 1180)
    fin = X(unreal.MaterialExpressionLinearInterpolate, -700, 300)
    MEL.connect_material_expressions(sh, "", fin, "A")
    MEL.connect_material_expressions(dc, "", fin, "B")
    MEL.connect_material_expressions(dp, "", fin, "Alpha")
    MEL.connect_material_property(fin, "", unreal.MaterialProperty.MP_BASE_COLOR)

    nm = samp(norm_tex, prefix + "Normal", -1950, 300, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    ns = X(unreal.MaterialExpressionMultiply, -1600, 300)
    MEL.connect_material_expressions(nm, "RGB", ns, "A")
    MEL.connect_material_expressions(S(prefix + "NormalStrength", d.get("nstr", 1.0), -1600, 420), "", ns, "B")
    MEL.connect_material_property(ns, "", unreal.MaterialProperty.MP_NORMAL)

    if rough_tex is not None:
        rg = samp(rough_tex, prefix + "Rough", -1950, 500)
        rm = X(unreal.MaterialExpressionMultiply, -1600, 500)
        MEL.connect_material_expressions(rg, "R", rm, "A")
        MEL.connect_material_expressions(S(prefix + "RoughScale", 1.0, -1600, 600), "", rm, "B")
        MEL.connect_material_property(rm, "", unreal.MaterialProperty.MP_ROUGHNESS)
    else:
        MEL.connect_material_property(S(prefix + "Rough", 0.85, -700, 520), "",
                                      unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(S(prefix + "Specular", 0.30, -700, 620), "",
                                  unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(p)


build("M_Rock_Island", "Rock", rb, rn, rr,
      dict(tiling=24.0, tint=(1.02, 1.00, 0.94, 1.0), bright=0.95, nstr=1.0,
           absorb_depth=500.0, absorb=(0.42, 0.88, 0.86, 1.0),
           deep_depth=2600.0, deep_curve=1.6, deep=(0.010, 0.055, 0.062, 1.0)))
build("M_Sand_Island", "Sand",
      unreal.EditorAssetLibrary.load_asset(GEN + "T_SandSeabed_BaseColor"),
      unreal.EditorAssetLibrary.load_asset(GEN + "T_SandSeabed_Normal"), None,
      dict(tiling=18.0, tint=(1.10, 1.04, 0.90, 1.0), bright=0.95,
           absorb_depth=450.0, absorb=(0.42, 0.88, 0.86, 1.0),
           deep_depth=2400.0, deep_curve=1.7, deep=(0.010, 0.055, 0.062, 1.0)))

inst = {}
for base, iname in (("M_Rock_Island", "MI_Rock_Island"), ("M_Sand_Island", "MI_Sand_Island")):
    ip = PKG + "/Materials/" + iname
    if unreal.EditorAssetLibrary.does_asset_exist(ip):
        unreal.EditorAssetLibrary.delete_asset(ip)
    mi = tools.create_asset(iname, PKG + "/Materials", unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, unreal.EditorAssetLibrary.load_asset(PKG + "/Materials/" + base))
    unreal.EditorAssetLibrary.save_asset(ip)
    inst[iname] = mi

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ROCK = {"M_Island_Limestone", "M_Island_Limestone_T3", "MI_Rock_Island"}
SAND = {"M_Island_Sand", "M_Island_PebbleBeach", "MI_Sand_Island"}
n = {"rock": 0, "sand": 0}
for a in eas.get_all_level_actors():
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    if not c:
        continue
    for i, mm in enumerate(c.get_materials()):
        if mm and mm.get_name() in ROCK:
            c.set_material(i, inst["MI_Rock_Island"]); n["rock"] += 1
        elif mm and mm.get_name() in SAND:
            c.set_material(i, inst["MI_Sand_Island"]); n["sand"] += 1
info["assigned"] = n
les.save_current_level()
open(os.path.join(SP, "build_rock.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

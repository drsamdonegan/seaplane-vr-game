"""Rock + sand with world-space projection.

The sector meshes' UVs run vertically, which smeared the horizontal bedding into streaks.
Projecting from world position instead keeps strata horizontal on every face regardless of
UV layout.

Cost note (VR budget): rock uses a 2-plane blend (XZ / YZ) rather than full triplanar --
4 texture samples instead of 6. Plateau tops stretch, but they are under canopy.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment"
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
info = {}

T = lambda n: unreal.EditorAssetLibrary.load_asset(PKG + "/Textures/" + n)
rb, rn, rr = T("T_Rock_Base"), T("T_Rock_Normal"), T("T_Rock_Rough")
sb = unreal.EditorAssetLibrary.load_asset(
    "/Game/Generated/Island/Materials/Textures/T_SandSeabed_BaseColor")
sn = unreal.EditorAssetLibrary.load_asset(
    "/Game/Generated/Island/Materials/Textures/T_SandSeabed_Normal")


def mk(name, blend=None):
    p = PKG + "/Materials/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        unreal.EditorAssetLibrary.delete_asset(p)
    m = tools.create_asset(name, PKG + "/Materials", unreal.Material, unreal.MaterialFactoryNew())
    return m, p


def build(name, prefix, base_tex, norm_tex, rough_tex, d, two_plane):
    m, path = mk(name)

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

    def mask(src, r, g, b, x, y):
        e = X(unreal.MaterialExpressionComponentMask, x, y)
        e.set_editor_property("r", r); e.set_editor_property("g", g)
        e.set_editor_property("b", b); e.set_editor_property("a", False)
        MEL.connect_material_expressions(src, "", e, "")
        return e

    wp = X(unreal.MaterialExpressionWorldPosition, -2600, 0)
    scale = S(prefix + "WorldScale", d["world_scale"], -2600, 150)
    swp = X(unreal.MaterialExpressionMultiply, -2400, 40)
    MEL.connect_material_expressions(wp, "", swp, "A")
    MEL.connect_material_expressions(scale, "", swp, "B")

    uv_xz = mask(swp, True, False, True, -2200, -60)     # for Y-facing walls
    uv_yz = mask(swp, False, True, True, -2200, 60)      # for X-facing walls
    uv_xy = mask(swp, True, True, False, -2200, 180)     # flat surfaces

    def samp(tex, pname, uv, x, y, sampler=None):
        s = X(unreal.MaterialExpressionTextureSampleParameter2D, x, y)
        s.set_editor_property("parameter_name", pname)
        s.set_editor_property("texture", tex)
        if sampler:
            s.set_editor_property("sampler_type", sampler)
        MEL.connect_material_expressions(uv, "", s, "UVs")
        return s

    if two_plane:
        # blend the two vertical projections by how much the normal faces X vs Y
        vn = X(unreal.MaterialExpressionVertexNormalWS, -2200, 380)
        anx = X(unreal.MaterialExpressionAbs, -2020, 340)
        MEL.connect_material_expressions(mask(vn, True, False, False, -2120, 340), "", anx, "")
        any_ = X(unreal.MaterialExpressionAbs, -2020, 440)
        MEL.connect_material_expressions(mask(vn, False, True, False, -2120, 440), "", any_, "")
        den = X(unreal.MaterialExpressionAdd, -1860, 390)
        MEL.connect_material_expressions(anx, "", den, "A")
        MEL.connect_material_expressions(any_, "", den, "B")
        den2 = X(unreal.MaterialExpressionAdd, -1700, 390)
        MEL.connect_material_expressions(den, "", den2, "A")
        MEL.connect_material_expressions(S(prefix + "Eps", 0.001, -1860, 500), "", den2, "B")
        wx = X(unreal.MaterialExpressionDivide, -1540, 390)
        MEL.connect_material_expressions(anx, "", wx, "A")
        MEL.connect_material_expressions(den2, "", wx, "B")

        bA = samp(base_tex, prefix + "BaseA", uv_xz, -1900, -120)
        bB = samp(base_tex, prefix + "BaseB", uv_yz, -1900, 60)
        base = X(unreal.MaterialExpressionLinearInterpolate, -1500, -40)
        MEL.connect_material_expressions(bA, "RGB", base, "A")
        MEL.connect_material_expressions(bB, "RGB", base, "B")
        MEL.connect_material_expressions(wx, "", base, "Alpha")

        nA = samp(norm_tex, prefix + "NrmA", uv_xz, -1900, 620,
                  unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        nB = samp(norm_tex, prefix + "NrmB", uv_yz, -1900, 800,
                  unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        nrm = X(unreal.MaterialExpressionLinearInterpolate, -1500, 700)
        MEL.connect_material_expressions(nA, "RGB", nrm, "A")
        MEL.connect_material_expressions(nB, "RGB", nrm, "B")
        MEL.connect_material_expressions(wx, "", nrm, "Alpha")
        rough_src = bA
    else:
        base_s = samp(base_tex, prefix + "Base", uv_xy, -1900, -60)
        base = X(unreal.MaterialExpressionMultiply, -1500, -60)
        MEL.connect_material_expressions(base_s, "RGB", base, "A")
        MEL.connect_material_expressions(S(prefix + "One", 1.0, -1700, 60), "", base, "B")
        nrm = samp(norm_tex, prefix + "Nrm", uv_xy, -1900, 700,
                   unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        rough_src = base_s

    tint = V(prefix + "Tint", d["tint"], -1500, -260)
    t1 = X(unreal.MaterialExpressionMultiply, -1280, -140)
    MEL.connect_material_expressions(base, "", t1, "A")
    MEL.connect_material_expressions(tint, "", t1, "B")
    t2 = X(unreal.MaterialExpressionMultiply, -1120, -140)
    MEL.connect_material_expressions(t1, "", t2, "A")
    MEL.connect_material_expressions(S(prefix + "Brightness", d["bright"], -1280, -20), "", t2, "B")

    def depth(pname, dv, x, y):
        mz = mask(wp, False, False, True, x, y)
        ng = X(unreal.MaterialExpressionMultiply, x + 160, y)
        MEL.connect_material_expressions(mz, "", ng, "A")
        MEL.connect_material_expressions(S(prefix + "ZS" + pname, -1.0, x, y + 100), "", ng, "B")
        dvn = X(unreal.MaterialExpressionDivide, x + 320, y)
        MEL.connect_material_expressions(ng, "", dvn, "A")
        MEL.connect_material_expressions(S(pname, dv, x + 160, y + 100), "", dvn, "B")
        st = X(unreal.MaterialExpressionSaturate, x + 470, y)
        MEL.connect_material_expressions(dvn, "", st, "")
        return st

    # cavity / crevice AO baked per-vertex in the island NPZ, packed into vertex ALPHA.
    # Meshes without vertex colours read 1.0, so this is a no-op for them. This is the
    # cheapest available stand-in for the GI contact shadowing forward shading omits.
    vc = X(unreal.MaterialExpressionVertexColor, -1500, 420)
    one = X(unreal.MaterialExpressionConstant, -1500, 560)
    one.set_editor_property("r", 1.0)
    cav = X(unreal.MaterialExpressionLinearInterpolate, -1280, 470)
    MEL.connect_material_expressions(one, "", cav, "A")
    MEL.connect_material_expressions(vc, "A", cav, "B")
    MEL.connect_material_expressions(S(prefix + "CavityAmount", d.get("cavity", 0.85), -1500, 660), "", cav, "Alpha")
    cavpow = X(unreal.MaterialExpressionPower, -1120, 470)
    MEL.connect_material_expressions(cav, "", cavpow, "Base")
    MEL.connect_material_expressions(S(prefix + "CavityCurve", d.get("cavity_curve", 1.6), -1280, 600), "", cavpow, "Exp")
    t2c = X(unreal.MaterialExpressionMultiply, -1000, 60)
    MEL.connect_material_expressions(t2, "", t2c, "A")
    MEL.connect_material_expressions(cavpow, "", t2c, "B")
    t2 = t2c

    da = depth(prefix + "AbsorbDepth", d["absorb_depth"], -2600, 1000)
    wht = X(unreal.MaterialExpressionConstant3Vector, -1500, 980)
    wht.set_editor_property("constant", unreal.LinearColor(1, 1, 1, 1))
    ab = V(prefix + "AbsorbColor", d["absorb"], -1500, 1100)
    am = X(unreal.MaterialExpressionLinearInterpolate, -1280, 1020)
    MEL.connect_material_expressions(wht, "", am, "A")
    MEL.connect_material_expressions(ab, "", am, "B")
    MEL.connect_material_expressions(da, "", am, "Alpha")
    sh = X(unreal.MaterialExpressionMultiply, -960, 200)
    MEL.connect_material_expressions(t2, "", sh, "A")
    MEL.connect_material_expressions(am, "", sh, "B")

    dd = depth(prefix + "DeepDepth", d["deep_depth"], -2600, 1350)
    dp = X(unreal.MaterialExpressionPower, -1500, 1350)
    MEL.connect_material_expressions(dd, "", dp, "Base")
    MEL.connect_material_expressions(S(prefix + "DeepCurve", d["deep_curve"], -1700, 1450), "", dp, "Exp")
    dc = V(prefix + "DeepColor", d["deep"], -1280, 1400)
    fin = X(unreal.MaterialExpressionLinearInterpolate, -700, 300)
    MEL.connect_material_expressions(sh, "", fin, "A")
    MEL.connect_material_expressions(dc, "", fin, "B")
    MEL.connect_material_expressions(dp, "", fin, "Alpha")
    MEL.connect_material_property(fin, "", unreal.MaterialProperty.MP_BASE_COLOR)

    ns = X(unreal.MaterialExpressionMultiply, -1120, 700)
    MEL.connect_material_expressions(nrm, "" if two_plane else "RGB", ns, "A")
    MEL.connect_material_expressions(S(prefix + "NormalStrength", d.get("nstr", 1.0), -1280, 820), "", ns, "B")
    MEL.connect_material_property(ns, "", unreal.MaterialProperty.MP_NORMAL)

    rm = X(unreal.MaterialExpressionMultiply, -1120, 900)
    MEL.connect_material_expressions(rough_src, "R", rm, "A")
    MEL.connect_material_expressions(S(prefix + "RoughScale", d.get("rough", 1.0), -1280, 960), "", rm, "B")
    MEL.connect_material_property(rm, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(S(prefix + "Specular", 0.30, -700, 620), "",
                                  unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)


build("M_Rock_Island", "Rock", rb, rn, rr,
      dict(world_scale=1.0 / 1300.0, tint=(1.03, 1.00, 0.93, 1.0), bright=0.95, nstr=1.2,
           absorb_depth=800.0, absorb=(0.32, 0.92, 0.90, 1.0),
           deep_depth=3000.0, deep_curve=2.0, deep=(0.011, 0.052, 0.058, 1.0)), True)
build("M_Sand_Island", "Sand", sb, sn, None,
      dict(world_scale=1.0 / 900.0, tint=(1.08, 1.03, 0.92, 1.0), bright=0.92, nstr=1.4,
           rough=0.9, absorb_depth=700.0, absorb=(0.30, 0.92, 0.90, 1.0),
           deep_depth=2800.0, deep_curve=1.9, deep=(0.011, 0.052, 0.058, 1.0)), False)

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
info["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "build_rock_ws.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

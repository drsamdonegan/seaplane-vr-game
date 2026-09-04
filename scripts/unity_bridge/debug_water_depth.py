"""
Show the water's depth term on its own.

The water material has now rendered black, invisible and bare-seabed across three attempts,
and each time the colours were retuned on the assumption that the DEPTH feeding them was
right. That assumption has never been checked. This paints depth straight into emissive on an
unlit material: black at the shoreline through to white offshore. Anything else -- flat, or
inverted, or all-white -- says the sampling is wrong and no amount of colour work will help.

Mode comes from a file, never argv: a commandlet does not pass extra tokens through, and a
debug shader left switched on is indistinguishable from a broken one.
"""
import unreal, os, json, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
PKG = "/Game/Generated/UnityIsland"
MAT, TEX = PKG + "/Materials", PKG + "/Textures"
GEO = PKG + "/Geometry/island/StaticMeshes"
RESULT = os.path.join(HERE, "water_depth_result.json")
MODEFILE = os.path.join(HERE, "water_debug_mode.txt")

res = {"conns": {}, "errors": []}
mel = unreal.MaterialEditingLibrary

mode = "on"
try:
    with open(MODEFILE) as fh:
        t = fh.read().strip().lower()
    if t in ("on", "off"):
        mode = t
except Exception:
    pass
res["mode"] = mode


def n(m, cls, x, y):
    return mel.create_material_expression(m, cls, x, y)


def wire(a, ao, b, bi, tag):
    ok = bool(mel.connect_material_expressions(a, ao, b, bi))
    res["conns"][tag] = ok
    return ok


try:
    if mode == "off":
        real = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Water")
        sm = unreal.EditorAssetLibrary.load_asset(GEO + "/Water")
        sm.set_material(0, real)
        unreal.EditorAssetLibrary.save_asset(GEO + "/Water")
        res["assigned"] = sm.get_material(0).get_name()
        res["ok"] = True
    else:
        sc = {}
        p = os.path.join(EXPORT, "seabed_height.json")
        if os.path.isfile(p):
            with open(p) as fh:
                sc = json.load(fh)
        half = float(sc.get("worldMaxX", 400.0))
        span_uu = half * 2.0 * 100.0
        min_uu = float(sc.get("worldMinX", -400.0)) * 100.0
        res["box"] = {"half_m": half, "span_uu": span_uu, "min_uu": min_uu}

        path = MAT + "/M_Debug_WaterDepth"
        m = unreal.EditorAssetLibrary.load_asset(path)
        if m is None:
            m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                "M_Debug_WaterDepth", MAT, unreal.Material, unreal.MaterialFactoryNew())
        else:
            mel.delete_all_material_expressions(m)
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)

        wp = n(m, unreal.MaterialExpressionWorldPosition, -1700, 0)
        xy = n(m, unreal.MaterialExpressionComponentMask, -1500, 0)
        for c, v in (("r", True), ("g", True), ("b", False), ("a", False)):
            try: xy.set_editor_property(c, v)
            except Exception: pass
        wire(wp, "", xy, "", "worldpos->mask")

        off = n(m, unreal.MaterialExpressionAdd, -1300, 0)
        offc = n(m, unreal.MaterialExpressionConstant, -1500, 130)
        offc.set_editor_property("r", -min_uu)
        wire(xy, "", off, "A", "mask->add.A")
        wire(offc, "", off, "B", "offset->add.B")

        div = n(m, unreal.MaterialExpressionDivide, -1100, 0)
        divc = n(m, unreal.MaterialExpressionConstant, -1300, 140)
        divc.set_editor_property("r", span_uu)
        wire(off, "", div, "A", "add->div.A")
        wire(divc, "", div, "B", "span->div.B")

        tex = unreal.EditorAssetLibrary.load_asset(TEX + "/T_Island_SeabedHeight")
        res["texture_found"] = tex is not None
        samp = n(m, unreal.MaterialExpressionTextureSample, -880, 0)
        samp.set_editor_property("texture", tex)
        try:
            samp.set_editor_property("sampler_type",
                                     unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        except Exception as e:
            res["errors"].append("sampler: %s" % str(e)[:120])
        wire(div, "", samp, "UVs", "uv->sample")

        # R is already metres of depth, >= 0. No negation.
        dep = n(m, unreal.MaterialExpressionDivide, -450, 0)
        depc = n(m, unreal.MaterialExpressionConstant, -650, 200)
        depc.set_editor_property("r", 14.0)
        wire(samp, "R", dep, "A", "depth->scale.A")
        wire(depc, "", dep, "B", "scale->depth.B")

        sat = n(m, unreal.MaterialExpressionSaturate, -250, 0)
        wire(dep, "", sat, "", "depth->saturate")
        res["emissive"] = bool(mel.connect_material_property(
            sat, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR))

        mel.recompile_material(m)
        unreal.EditorAssetLibrary.save_asset(path)

        sm = unreal.EditorAssetLibrary.load_asset(GEO + "/Water")
        sm.set_material(0, m)
        unreal.EditorAssetLibrary.save_asset(GEO + "/Water")
        res["assigned"] = sm.get_material(0).get_name()
        res["all_wired"] = all(res["conns"].values())
        res["ok"] = res["all_wired"] and res.get("emissive")
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:900])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)

"""
Null test: make the water FLAT and OPAQUE, then look.

Four explanations for the hard teal/white patches in the cove pool have each been implemented,
rendered and measured, and every one left them exactly as they were: the roughness noise (whose
4.5 m wavelength matched their size), the depth texture's mip chain, foliage shadows, and the
seabed's sand/rock albedo step seen through clear water.

Guessing a fifth is not the move. This removes the whole depth chain at once -- one flat colour,
opacity 1.0, nothing beneath it visible. If the patches survive that, they are neither in the
water nor under it, and half the search space is gone in a single render.
"""
import unreal, os, json, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "diag_flat_water_result.json")
MAT = "/Game/Generated/UnityIsland/Materials/M_Island_WaterSimple"

res = {"errors": []}
mel = unreal.MaterialEditingLibrary
try:
    m = unreal.EditorAssetLibrary.load_asset(MAT)
    if m is None:
        raise RuntimeError("no water material at " + MAT)
    mel.delete_all_material_expressions(m)

    for prop, val in (("blend_mode", unreal.BlendMode.BLEND_OPAQUE),
                      ("two_sided", True)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:
            res["errors"].append("%s: %s" % (prop, str(e)[:100]))

    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.05, 0.22, 0.34, 1.0))
    res["basecolor"] = bool(mel.connect_material_property(
        c, "", unreal.MaterialProperty.MP_BASE_COLOR))
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 160)
    r.set_editor_property("r", 0.35)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)

    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(MAT)
    res["ok"] = True
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:800])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[diag] wrote " + RESULT)

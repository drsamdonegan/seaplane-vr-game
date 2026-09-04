"""Paint the water sheet flat unlit magenta. If it does not appear, it is culled, not mis-shaded."""
import unreal, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes"
MAT = "/Game/Generated/UnityIsland/Materials"
MODEFILE = os.path.join(HERE, "water_debug_mode.txt")
mode = "on"
try:
    mode = open(MODEFILE).read().strip().lower()
except Exception:
    pass
r = {"mode": mode}
try:
    mel = unreal.MaterialEditingLibrary
    if mode == "off":
        target = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Water")
    else:
        path = MAT + "/M_Debug_FlatWater"
        m = unreal.EditorAssetLibrary.load_asset(path)
        if m is None:
            m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                "M_Debug_FlatWater", MAT, unreal.Material, unreal.MaterialFactoryNew())
        else:
            mel.delete_all_material_expressions(m)
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
        m.set_editor_property("two_sided", True)
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
        c.set_editor_property("constant", unreal.LinearColor(1.0, 0.1, 0.85, 1.0))
        mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
        unreal.EditorAssetLibrary.save_asset(path)
        target = m
    sm = unreal.EditorAssetLibrary.load_asset(GEO + "/Water")
    sm.set_material(0, target)
    unreal.EditorAssetLibrary.save_asset(GEO + "/Water")
    r["assigned"] = sm.get_material(0).get_name()
    r["ok"] = True
except Exception:
    import traceback; r["ok"] = False; r["err"] = traceback.format_exc()[:600]
open(os.path.join(HERE, "which_is_water_result.json"), "w").write(json.dumps(r, indent=2))

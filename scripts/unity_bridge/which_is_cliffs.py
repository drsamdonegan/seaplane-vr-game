"""Paint the Cliffs mesh flat white so it can be told apart from everything else in frame."""
import unreal, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes"
MAT = "/Game/Generated/UnityIsland/Materials"
r = {}
try:
    mel = unreal.MaterialEditingLibrary
    path = MAT + "/M_Debug_Flat"
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Debug_Flat", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    c.set_editor_property("constant", unreal.LinearColor(1.0, 0.15, 0.9, 1.0))   # magenta
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)

    lime = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Limestone")
    sm = unreal.EditorAssetLibrary.load_asset(GEO + "/Cliffs")
    sm.set_material(0, lime)
    unreal.EditorAssetLibrary.save_asset(GEO + "/Cliffs")
    r["cliffs_material"] = sm.get_material(0).get_name()
    r["ok"] = True
except Exception:
    import traceback; r["ok"] = False; r["err"] = traceback.format_exc()[:600]
open(os.path.join(HERE, "which_is_cliffs_result.json"), "w").write(json.dumps(r, indent=2))

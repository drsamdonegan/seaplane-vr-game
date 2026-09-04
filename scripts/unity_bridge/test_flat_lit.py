"""Flat mid-grey LIT material on the cliffs.

Separates two possibilities that look identical: the limestone material producing a near-black
albedo (e.g. the bedding LUT chain returning zero), versus the cliffs simply receiving very
little light. Grey albedo under the same lights answers it in one render.
"""
import unreal, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
GEO = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes"
MAT = "/Game/Generated/UnityIsland/Materials"
r = {}
try:
    mel = unreal.MaterialEditingLibrary
    path = MAT + "/M_Debug_LitGrey"
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_Debug_LitGrey", MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    # TWO-SIDED on purpose. If the cliffs appear now, their triangles are inside-out: this
    # writer re-winds for glTF's handedness AND Unreal's importer applies its own flip, so the
    # shell ends up facing inward and is backface-culled -- invisible, while still reporting
    # correct bounds, vertex counts and materials.
    m.set_editor_property("two_sided", True)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.72, 0.68, 0.58, 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    rg = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 160)
    rg.set_editor_property("r", 0.85)
    mel.connect_material_property(rg, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)

    for n in ("Cliffs", "Arch"):
        sm = unreal.EditorAssetLibrary.load_asset(GEO + "/" + n)
        sm.set_material(0, m)
        unreal.EditorAssetLibrary.save_asset(GEO + "/" + n)
        r[n] = sm.get_material(0).get_name()
    r["ok"] = True
except Exception:
    import traceback; r["ok"] = False; r["err"] = traceback.format_exc()[:600]
open(os.path.join(HERE, "flatlit_result.json"), "w").write(json.dumps(r, indent=2))

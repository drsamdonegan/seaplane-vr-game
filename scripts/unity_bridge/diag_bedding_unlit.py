"""NULL TEST: is the cove wall's missing bedding an ALBEDO failure or a LIGHTING failure?

The cove wall renders as two flat tonal zones -- 380 px of wall carrying a 14-luma range and
exactly one step above 2 luma -- while the SAME mesh and SAME material show 66-172 luma range
with 23-51 steps on the aerial's outer cliffs. Geometry is ruled out: an all-mesh raster through
the cove camera puts the limestone at 74-79 m spanning 0-43 m of height, near-vertical, so the
bedding LUT sweeps ~370 of its 2048 texels across the frame.

Two candidates remain and I have already guessed wrong twice, so this removes the variable
instead of arguing about it: force M_Island_Limestone UNLIT, with its base colour wired to
emissive. That renders raw albedo with no light, no shadow, no ambient.

  bedding visible   -> albedo is fine, the LIGHTING is flattening it
  still flat        -> the albedo really is constant there, and the LUT lookup is the bug

Restoring is `make_materials.py`, which rebuilds this material from scratch.
"""
import json
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "diag_bedding_unlit_result.json")
MAT = "/Game/Generated/UnityIsland/Materials/M_Island_Limestone"

res = {"errors": []}
try:
    mel = unreal.MaterialEditingLibrary
    m = unreal.EditorAssetLibrary.load_asset(MAT)
    if m is None:
        raise RuntimeError("no material at " + MAT)

    res["expressions_before"] = mel.get_num_material_expressions(m)
    base = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
    res["base_colour_node"] = str(base)
    if base is None:
        raise RuntimeError("base colour input is empty -- nothing to reroute")

    # Emissive = whatever base colour was, then unlit so nothing else can contribute.
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(MAT)
    res["shading_model_after"] = str(m.get_editor_property("shading_model"))
    res["ok"] = True
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1200])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[diag-bedding-unlit] wrote " + RESULT)

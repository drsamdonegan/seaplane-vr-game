"""Read the water material's actual constants back out of the asset."""
import unreal, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
MAT = "/Game/Generated/UnityIsland/Materials"
GEO = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes"
r = {}
try:
    m = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Water")
    r["material_exists"] = m is not None
    consts, vecs = [], []
    try:
        exprs = unreal.MaterialEditingLibrary.get_material_expressions(m)
    except Exception:
        exprs = m.get_editor_property("expressions") if m else []
    for e in exprs or []:
        cn = e.get_class().get_name()
        if cn == "MaterialExpressionConstant":
            consts.append(round(float(e.get_editor_property("r")), 3))
        elif cn == "MaterialExpressionConstant3Vector":
            c = e.get_editor_property("constant")
            vecs.append([round(c.r, 3), round(c.g, 3), round(c.b, 3)])
    r["constants"] = sorted(consts)
    r["colours"] = vecs
    r["expr_count"] = len(exprs or [])
    sm = unreal.EditorAssetLibrary.load_asset(GEO + "/Water")
    r["mesh_material"] = sm.get_material(0).get_name() if sm and sm.get_material(0) else None
    r["ok"] = True
except Exception:
    import traceback; r["ok"] = False; r["err"] = traceback.format_exc()[:700]
open(os.path.join(HERE, "verify_water_result.json"), "w").write(json.dumps(r, indent=2))

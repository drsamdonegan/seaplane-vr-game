"""
The plateau is forest floor, not beach.

Unity gives the plateau a ForestFloor material and the seabed a Ground material; both were
assigned to M_Island_Ground here, whose sand/seabed blend is driven by vertex R. The
plateau's vertex R is 1.0, so it chose SAND everywhere and the whole tabletop rendered as a
blown white blob -- which reads as an exposure fault and is not one.
"""
import unreal, json, traceback
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\plateau_fix_result.json"
PKG = "/Game/Generated/UnityIsland"
MAT = PKG + "/Materials"
GEO = PKG + "/Geometry/island/StaticMeshes"
r = {"steps": [], "errors": []}

def mk(name):
    path = "%s/%s" % (MAT, name)
    m = unreal.EditorAssetLibrary.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, MAT, unreal.Material, unreal.MaterialFactoryNew())
    else:
        unreal.MaterialEditingLibrary.delete_all_material_expressions(m)
    return m, path

try:
    mel = unreal.MaterialEditingLibrary
    m, path = mk("M_Island_ForestFloor")

    # Unity's ForestFloor is (0.168, 0.196, 0.129): dark, desaturated, olive. Under canopy it
    # is barely seen; where it shows through it must not read as sand.
    base = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
    base.set_editor_property("constant", unreal.LinearColor(0.168, 0.196, 0.129, 1.0))

    # Broad mottle so the tabletop is not one flat colour from the air.
    noise = mel.create_material_expression(m, unreal.MaterialExpressionNoise, -900, 220)
    for p_, v_ in (("scale", 0.35), ("levels", 3), ("output_min", 0.72), ("output_max", 1.18)):
        try: noise.set_editor_property(p_, v_)
        except Exception as e: r["errors"].append("noise %s: %s" % (p_, e))
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1150, 220)
    mel.connect_material_expressions(wp, "", noise, "Position")

    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, 60)
    mel.connect_material_expressions(base, "", mul, "A")
    mel.connect_material_expressions(noise, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)

    # Sky visibility -> ambient occlusion, same as the limestone.
    vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 380)
    pw = mel.create_material_expression(m, unreal.MaterialExpressionPower, -350, 380)
    ex = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 470)
    ex.set_editor_property("r", 0.5)
    mel.connect_material_expressions(vc, "A", pw, "Base")
    mel.connect_material_expressions(ex, "", pw, "Exp")
    mel.connect_material_property(pw, "", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

    rough = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 560)
    rough.set_editor_property("r", 0.92)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)

    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)
    r["created"] = path
    r["nodes"] = len(mel.get_material_expressions(m)) if hasattr(mel, "get_material_expressions") else None

    mesh = unreal.EditorAssetLibrary.load_asset(GEO + "/Plateau")
    mesh.set_material(0, m)
    unreal.EditorAssetLibrary.save_asset(GEO + "/Plateau")
    back = mesh.get_material(0)
    r["plateau_material"] = back.get_name() if back else None
    r["ok"] = (r["plateau_material"] == "M_Island_ForestFloor")
except Exception:
    r["ok"] = False
    r["errors"].append(traceback.format_exc()[:1200])

open(OUT, "w").write(json.dumps(r, indent=2, default=str))

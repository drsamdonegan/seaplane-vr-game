"""
Make the island materials two-sided.

WHY
    Unity's generators wind the cliff SWEEP and the radial SHEETS (seabed, water) in opposite
    senses. Inside Unity that is invisible, because each mesh's normals are recalculated from
    its own winding and both end up facing the way they should. Through glTF into Unreal it is
    not invisible at all: whichever global winding choice the exporter makes, one group of
    meshes ends up facing away and is silently culled.

    Both states were rendered. With the indices re-wound the cliffs disappeared -- reporting
    correct vertex counts, bounds, materials and "visible: True" the whole time, and costing a
    long chase through the lighting before a flat magenta material on the cliffs rendered 0%
    magenta. With the re-wind removed the sea and seabed disappeared instead.

    Two-sided is the honest fix at this level: it makes the render independent of a convention
    the two engines disagree about. Normalising the winding inside Unity's mesh builders is the
    better long-term answer and belongs on the Unity side, where the inconsistency actually is.
"""
import unreal, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
MAT = "/Game/Generated/UnityIsland/Materials"
# Only the canopy stays two-sided -- foliage genuinely wants it. The landform and the water
# are now wound correctly per mesh by the exporter, so two-sided there costs fill rate and,
# for the translucent water, actively renders its underside as black.
NAMES = ["M_Island_Canopy"]
SINGLE = ["M_Island_Limestone", "M_Island_Ground", "M_Island_ForestFloor", "M_Island_Water"]
r = {"set": {}, "errors": []}
try:
    for n in NAMES:
        p = MAT + "/" + n
        m = unreal.EditorAssetLibrary.load_asset(p)
        if m is None:
            r["errors"].append("missing " + p)
            continue
        try:
            m.set_editor_property("two_sided", True)
            unreal.MaterialEditingLibrary.recompile_material(m)
            unreal.EditorAssetLibrary.save_asset(p)
            r["set"][n] = bool(m.get_editor_property("two_sided"))
        except Exception as e:
            r["errors"].append("%s: %s" % (n, str(e)[:150]))
    for n in SINGLE:
        p_ = MAT + "/" + n
        mm = unreal.EditorAssetLibrary.load_asset(p_)
        if mm is None:
            continue
        try:
            mm.set_editor_property("two_sided", False)
            unreal.MaterialEditingLibrary.recompile_material(mm)
            unreal.EditorAssetLibrary.save_asset(p_)
            r["set"][n] = False
        except Exception as e:
            r["errors"].append("%s: %s" % (n, str(e)[:150]))
    r["ok"] = len(r["set"]) >= 5
except Exception:
    import traceback; r["ok"] = False; r["errors"].append(traceback.format_exc()[:600])
open(os.path.join(HERE, "twosided_result.json"), "w").write(json.dumps(r, indent=2))

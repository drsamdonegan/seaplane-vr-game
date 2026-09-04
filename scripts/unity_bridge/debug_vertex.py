"""Swap the cliffs to the vertex-alpha debug material so the baked sky visibility can be SEEN."""
import unreal, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "debug_vertex_result.json")
GEO = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes"
MAT = "/Game/Generated/UnityIsland/Materials"
# Mode comes from a FILE, not from sys.argv. A commandlet's argv does not carry extra tokens
# through to the script, so `-Extra off` silently did nothing: the cliffs stayed on the debug
# material for four render cycles while their black wall was blamed on the bounce term.
MODEFILE = os.path.join(HERE, "debug_vertex_mode.txt")
mode = "on"
try:
    with open(MODEFILE) as fh:
        t = fh.read().strip().lower()
    if t in ("on", "off"):
        mode = t
except Exception:
    pass
r = {"mode": mode}
try:
    dbg = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Debug_VertexAlpha")
    lime = unreal.EditorAssetLibrary.load_asset(MAT + "/M_Island_Limestone")
    target = dbg if mode == "on" else lime
    for n in ("Cliffs", "Arch"):
        m = unreal.EditorAssetLibrary.load_asset(GEO + "/" + n)
        m.set_material(0, target)
        unreal.EditorAssetLibrary.save_asset(GEO + "/" + n)
        r[n] = m.get_material(0).get_name()
    r["ok"] = True
except Exception:
    import traceback; r["ok"] = False; r["err"] = traceback.format_exc()[:600]
open(OUT, "w").write(json.dumps(r, indent=2))

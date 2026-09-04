"""Inventory the level: every actor, its bounds, and the material in every slot.

The cove render shows a smooth tan surface where the overhanging limestone wall should be.
Line traces returned nothing (the imported meshes carry no collision), so this enumerates the
level instead. What matters is which MATERIAL is bound to the mesh section that occupies the
cove interior -- the outer sea cliffs clearly show bedding in the aerial, so if the inner wall
is a different slot with a different material, that is the whole defect.
"""
import json
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
RESULT = os.path.join(HERE, "diag_actors_result.json")
LEVEL = "/Game/Generated/UnityIsland/Maps/L_UnityIsland"

res = {"errors": [], "actors": []}
try:
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    res["actor_count"] = len(actors)
    for a in actors:
        rec = {"label": a.get_actor_label(), "class": a.get_class().get_name()}
        try:
            org, ext = a.get_actor_bounds(False)
            rec["origin_m"] = [round(org.x / 100, 1), round(org.y / 100, 1), round(org.z / 100, 1)]
            rec["extent_m"] = [round(ext.x / 100, 1), round(ext.y / 100, 1), round(ext.z / 100, 1)]
        except Exception:
            pass
        comps = []
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            d = {"comp": c.get_name()}
            try:
                sm = c.get_editor_property("static_mesh")
                d["mesh"] = sm.get_name() if sm else None
                if sm is not None:
                    d["sections"] = sm.get_num_sections(0)
            except Exception:
                pass
            try:
                d["materials"] = [(c.get_material(i).get_name() if c.get_material(i) else None)
                                  for i in range(c.get_num_materials())]
            except Exception as e:
                d["materials"] = ["ERR " + str(e)[:40]]
            comps.append(d)
        if comps:
            rec["mesh_components"] = comps
        res["actors"].append(rec)
    res["ok"] = True
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc()[:1500])

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
unreal.log("[diag-actors] wrote " + RESULT)

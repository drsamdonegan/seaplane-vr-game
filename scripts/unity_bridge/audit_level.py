import unreal, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
r = {"actors": []}
try:
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    els.load_level("/Game/Generated/UnityIsland/Maps/L_UnityIsland")
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        try:
            smc = a.get_component_by_class(unreal.StaticMeshComponent)
            if smc is None: continue
            mesh = smc.get_editor_property("static_mesh")
            asset_mat = mesh.get_material(0).get_name() if (mesh and mesh.get_material(0)) else None
            comp_mat = smc.get_material(0).get_name() if smc.get_material(0) else None
            ovr = list(smc.get_editor_property("override_materials") or [])
            b = a.get_actor_bounds(False)
            r["actors"].append({
                "label": a.get_actor_label(),
                "mesh": mesh.get_name() if mesh else None,
                "asset_mat": asset_mat, "comp_mat": comp_mat,
                "n_overrides": len(ovr),
                "visible": bool(smc.get_editor_property("visible")),
                "hidden_in_game": bool(smc.get_editor_property("hidden_in_game")),
                "extent_m": [round(b[1].x/100,1), round(b[1].y/100,1), round(b[1].z/100,1)],
            })
        except Exception as e:
            r["actors"].append({"err": str(e)[:150]})
    r["ok"] = True
except Exception:
    import traceback; r["ok"]=False; r["err"]=traceback.format_exc()[:800]
open(os.path.join(HERE,"audit_result.json"),"w").write(json.dumps(r,indent=2))

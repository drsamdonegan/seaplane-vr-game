import unreal, json, os
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\inspect_result.json"
r={}
try:
    els = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    els.load_level("/Game/Generated/UnityIsland/Maps/L_UnityIsland")
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = eas.get_all_level_actors()
    r["actor_count"]=len(actors)
    rows=[]
    for a in actors:
        try:
            cls=a.get_class().get_name()
            loc=a.get_actor_location()
            e={"class":cls,"label":a.get_actor_label(),"loc_m":[round(loc.x/100,1),round(loc.y/100,1),round(loc.z/100,1)]}
            smc=a.get_component_by_class(unreal.StaticMeshComponent)
            if smc:
                m=smc.get_editor_property("static_mesh")
                e["mesh"]=m.get_name() if m else None
                mm=smc.get_material(0)
                e["mat"]=mm.get_name() if mm else None
                e["visible"]=bool(smc.get_editor_property("visible"))
            dl=a.get_component_by_class(unreal.DirectionalLightComponent)
            if dl:
                e["intensity"]=dl.get_editor_property("intensity")
                e["mobility"]=str(a.root_component.get_editor_property("mobility"))
            rows.append(e)
        except Exception as ex:
            rows.append({"err":str(ex)[:120]})
    r["actors"]=rows
    r["ok"]=True
except Exception:
    import traceback; r["ok"]=False; r["error"]=traceback.format_exc()[:1500]
open(OUT,'w').write(json.dumps(r,indent=2,default=str))

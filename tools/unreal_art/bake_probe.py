"""Can this scene take a Lightmass bake at all? Check mobility and lightmap UVs."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={"lights":[], "mobility":{}, "lightmap_uv":{}, "counts":{}}
mob={}; lmuv={"has":0,"missing":0}
n_mesh=0
for a in eas.get_all_level_actors():
    cls=a.get_class().get_name()
    if cls in ("DirectionalLight","SkyLight","PointLight","SpotLight"):
        comp=(a.get_component_by_class(unreal.DirectionalLightComponent) or
              a.get_component_by_class(unreal.SkyLightComponent))
        d={"label":a.get_actor_label(),"class":cls}
        if comp:
            try: d["mobility"]=str(comp.get_editor_property("mobility"))
            except Exception: d["mobility"]="?"
        out["lights"].append(d)
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    n_mesh+=1
    try: m=str(c.get_editor_property("mobility"))
    except Exception: m="?"
    mob[m]=mob.get(m,0)+1
    sm=c.static_mesh
    try:
        idx=sm.get_editor_property("light_map_coordinate_index")
        nuv=sm.get_num_uv_channels(0) if hasattr(sm,"get_num_uv_channels") else -1
        if nuv > idx >= 0: lmuv["has"]+=1
        else: lmuv["missing"]+=1
    except Exception:
        lmuv["missing"]+=1
out["mobility"]=mob; out["lightmap_uv"]=lmuv; out["counts"]={"mesh_actors":n_mesh}
try:
    out["cvars"]={k:unreal.SystemLibrary.get_console_variable_string_value(k)
                  for k in ("r.AllowStaticLighting","r.ForwardShading")}
except Exception: pass
open(os.path.join(SP,"out","bake_probe.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()

"""Second bake attempt. The first failed on a 15k-triangle island with auto UVs; the
island is now 892k triangles, so lightmap texel density is 60x better."""
import unreal, os, json, time
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
log={}
def dump(): open(os.path.join(SP,"out","bake2.json"),"w").write(json.dumps(log,indent=1))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
KEEP=("T3_Hi","PebbleBeach","LagoonJetty","Pier_")
n_static=0
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    nm=c.static_mesh.get_name()
    if any(k in nm for k in KEEP):
        c.set_editor_property("mobility",unreal.ComponentMobility.STATIC)
        try: c.set_editor_property("overridden_light_map_res", 1024)
        except Exception: pass
        try:
            sms.set_generate_lightmap_uv(c.static_mesh, True)
            unreal.EditorAssetLibrary.save_loaded_asset(c.static_mesh, False)
        except Exception as e: log.setdefault("uv_err",str(e)[:70])
        n_static+=1
    else:
        try: c.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
        except Exception: pass
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="L_Sun":
        a.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property(
            "mobility",unreal.ComponentMobility.STATIONARY)
    elif a.get_actor_label()=="L_Sky":
        a.get_component_by_class(unreal.SkyLightComponent).set_editor_property(
            "mobility",unreal.ComponentMobility.STATIONARY)
log["static_components"]=n_static; dump()
t0=time.time()
try:
    les.build_light_maps(unreal.LightingBuildQuality.QUALITY_MEDIUM, True)
    log["bake_ok"]=True
except Exception as e: log["bake_error"]=str(e)[:200]
log["bake_seconds"]=round(time.time()-t0,1)
log["saved"]=str(les.save_current_level()); dump()
unreal.SystemLibrary.quit_editor()

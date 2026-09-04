"""Enable lightmap UVs on the island shell and run a Preview-quality Lightmass bake."""
import unreal, os, json, time
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
log={}
def dump():
    open(os.path.join(SP,"out","do_bake.json"),"w").write(json.dumps(log,indent=1))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

KEYS=("T3_Reference","Island_Ocean","T3_Seabed","PebbleBeach","LagoonJetty","Pier_")
done=[]; errs=[]
seen=set()
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    sm=c.static_mesh; nm=sm.get_name()
    if nm in seen or not any(k in nm for k in KEYS): continue
    seen.add(nm)
    try:
        sms.set_generate_lightmap_uv(sm, True)
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
        done.append(nm)
    except Exception as e:
        errs.append("%s: %s"%(nm,str(e)[:70]))
log["lightmap_uv_enabled"]=len(done); log["uv_errors"]=errs[:5]
dump()

t0=time.time()
log["bake_started"]=True; dump()
try:
    les.build_light_maps(unreal.LightingBuildQuality.QUALITY_PREVIEW, True)
    log["bake_ok"]=True
except Exception as e:
    log["bake_error"]=str(e)[:200]
log["bake_seconds"]=round(time.time()-t0,1)
log["saved"]=str(les.save_current_level())
dump()
unreal.SystemLibrary.quit_editor()

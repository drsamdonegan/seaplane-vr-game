import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# lagoon footprint in metres
X0,X1,Y0,Y1 = -33.0, 27.0, -44.0, 18.0
out={"over_lagoon":{}, "total":0}
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if not lbl.startswith("VegHISM_"): continue
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        n=c.get_instance_count(); out["total"]+=n
        hits=0; zs=[]
        for i in range(n):
            xf = c.get_instance_transform(i, True)
            L=xf.translation
            x,y,z = L.x/100.0, L.y/100.0, L.z/100.0
            if X0<x<X1 and Y0<y<Y1 and z>2.0:
                hits+=1
                if len(zs)<5: zs.append(round(z,1))
        if hits:
            out["over_lagoon"][lbl]={"count":hits,"sample_z_m":zs}
open(os.path.join(SP,"out","floaters.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()

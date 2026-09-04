import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
MEL=unreal.MaterialEditingLibrary; out={}
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if lbl not in ("T3_Reference_Seabed","A_Island_T3_Reference_UV","A_Island_Ocean"): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        out[lbl]=[ (c.get_material(i).get_name() if c.get_material(i) else None)
                   for i in range(c.get_num_materials())]
mi=unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Materials/MI_Sand_Island")
if mi:
    v={}
    for s in MEL.get_scalar_parameter_names(mi):
        try: v[str(s)]=round(float(MEL.get_material_instance_scalar_parameter_value(mi,str(s))),5)
        except Exception: pass
    for s in MEL.get_vector_parameter_names(mi):
        try:
            c=MEL.get_material_instance_vector_parameter_value(mi,str(s)); v[str(s)]=[round(c.r,4),round(c.g,4),round(c.b,4)]
        except Exception: pass
    out["MI_Sand_Island"]=v
open(os.path.join(SP,"out","probe_seabed_mat.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()

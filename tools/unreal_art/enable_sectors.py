"""The sector meshes were imported with bRenderInMainPass=False, which is why they never
drew despite valid geometry, materials and visibility flags. Turn the main pass on and
retire the 15k-tri T3 proxy in favour of the 3.4M-tri sector geometry."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
ON=os.environ.get("SEAPLANE_SECTORS","on")=="on"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
log={"mode":"sectors" if ON else "proxy"}; n=0
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label(); c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c: continue
    if lbl.startswith("A_Island_Sectors_SM_Island_"):
        a.set_editor_property("hidden", not ON)
        c.set_editor_property("visible", ON)
        c.set_editor_property("hidden_in_game", not ON)
        c.set_editor_property("render_in_main_pass", ON)
        c.set_editor_property("render_in_depth_pass", ON)
        c.set_editor_property("cast_shadow", ON)
        n+=1
    elif lbl=="A_Island_T3_Reference_UV":
        a.set_editor_property("hidden", ON)
        c.set_editor_property("visible", not ON)
        c.set_editor_property("hidden_in_game", ON)
        c.set_editor_property("render_in_main_pass", not ON)
log["sectors_enabled"]=n
log["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","enable_sectors.json"),"w").write(json.dumps(log,indent=1))
unreal.SystemLibrary.quit_editor()

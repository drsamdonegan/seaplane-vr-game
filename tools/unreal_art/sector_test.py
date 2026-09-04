"""Decisive test with saves KNOWN good: hide the T3 proxy, show the sector meshes.
Earlier attempts at this all ran while an orphaned commandlet was blocking level saves."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
ON=os.environ.get("SEAPLANE_SECTORS","on")=="on"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
log={"mode":"sectors" if ON else "proxy"}
ns=0
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label(); c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c: continue
    if lbl.startswith("A_Island_Sectors_SM_Island_"):
        a.set_editor_property("hidden", not ON)
        c.set_editor_property("visible", ON)
        c.set_editor_property("hidden_in_game", not ON)
        c.set_editor_property("cast_shadow", ON)
        ns+=1
    elif lbl=="A_Island_T3_Reference_UV":
        a.set_editor_property("hidden", ON)
        c.set_editor_property("visible", not ON)
        c.set_editor_property("hidden_in_game", ON)
log["sectors_touched"]=ns
log["saved"]=str(les.save_current_level())
# read back from a fresh load to be certain
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
chk=[]
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if lbl in ("A_Island_T3_Reference_UV","A_Island_Sectors_SM_Island_OuterCliff_Rear_R",
               "A_Island_Sectors_SM_Island_Plateau_R"):
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        chk.append({"label":lbl,"hidden":bool(a.get_editor_property("hidden")),
                    "visible":bool(c.get_editor_property("visible")),
                    "hig":bool(c.get_editor_property("hidden_in_game"))})
log["readback"]=chk
open(os.path.join(SP,"out","sector_test.json"),"w").write(json.dumps(log,indent=1))
unreal.SystemLibrary.quit_editor()

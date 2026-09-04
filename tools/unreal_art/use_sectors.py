"""Switch the island from the 15k-tri Nanite proxy to the 3.4M-tri sector meshes.

SEAPLANE_SECTORS=on   -> sectors visible, T3 proxy hidden
SEAPLANE_SECTORS=off  -> revert
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
ON = os.environ.get("SEAPLANE_SECTORS", "on") == "on"
log = []

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

n_sec = 0
for act in eas.get_all_level_actors():
    lbl = act.get_actor_label()
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    if not c:
        continue
    # the render sectors (SM_), not the COLQ/COLV collision copies
    if lbl.startswith("A_Island_Sectors_SM_Island_"):
        act.set_editor_property("hidden", not ON)
        c.set_editor_property("visible", ON)
        c.set_editor_property("hidden_in_game", not ON)
        c.set_editor_property("cast_shadow", ON)
        n_sec += 1
    elif lbl in ("A_Island_T3_Reference_UV", "T3_Reference_Island", "T3_Reference_Seabed"):
        act.set_editor_property("hidden", ON)

log.append("sector render actors set visible=%s : %d" % (ON, n_sec))
les.save_current_level()
open(os.path.join(SP, "out", "use_sectors.json"), "w").write(json.dumps(log, indent=1))
unreal.SystemLibrary.quit_editor()

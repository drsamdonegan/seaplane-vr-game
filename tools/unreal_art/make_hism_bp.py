"""Create a Blueprint carrying a HierarchicalInstancedStaticMeshComponent.

UE 5.8 Python cannot add a component to a spawned actor (no add_component_by_class), which
is why every plant so far is its own StaticMeshActor (~11.5k of them, far too many for
90 Hz stereo). It CAN add components to a Blueprint via SubobjectDataSubsystem, so one
BP with an HISM gives us instancing.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG = "/Game/SeaplaneVR/Environment/Blueprints"
NAME = "BP_VegHISM"
tools = unreal.AssetToolsHelpers.get_asset_tools()
info = {}

path = PKG + "/" + NAME
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)

fac = unreal.BlueprintFactory()
fac.set_editor_property("parent_class", unreal.Actor)
bp = tools.create_asset(NAME, PKG, None, fac)
info["created"] = bool(bp)

sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = sub.k2_gather_subobject_data_for_blueprint(bp)
info["handles"] = len(handles)
root = handles[0]

params = unreal.AddNewSubobjectParams(
    parent_handle=root,
    new_class=unreal.HierarchicalInstancedStaticMeshComponent,
    blueprint_context=bp)
try:
    new_handle, fail = sub.add_new_subobject(params)
    info["add_fail"] = str(fail)
    sub.rename_subobject(new_handle, unreal.Text("HISM"))
    info["component_added"] = True
except Exception as e:
    info["component_error"] = str(e)[:200]

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset(path)

# verify by spawning one and looking for the component
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cls = unreal.EditorAssetLibrary.load_blueprint_class(path)
test = eas.spawn_actor_from_class(cls, unreal.Vector(0, 0, 0))
test.set_actor_label("ZZZ_HISM_Probe")
comps = test.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
info["spawned_has_hism"] = len(comps)
if comps:
    c = comps[0]
    m = unreal.EditorAssetLibrary.load_asset(
        "/Game/Generated/Island/Foliage/Foliage_Sources_SM_Veg_shrub_00")
    c.set_static_mesh(m)
    for i in range(3):
        c.add_instance(unreal.Transform(unreal.Vector(i * 200, 0, 3000),
                                        unreal.Rotator(0, 0, 0),
                                        unreal.Vector(1, 1, 1)), True)
    info["instances_added"] = c.get_instance_count()
les.save_current_level()
open(os.path.join(SP, "out", "make_hism_bp.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

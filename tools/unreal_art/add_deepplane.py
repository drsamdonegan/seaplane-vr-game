"""Close the seam at the edge of the seabed mesh.

The ocean plane spans 12 km but the seabed only ~1 km, so beyond that boundary the
translucent water has nothing behind it and renders a different blue -- a hard
rectangular seam in every aerial, and the reason the island reads as a hill on a
landmass instead of an island in open sea. A single flat plane at abyssal depth,
using the same sand material, gives the water the same dark backing everywhere.
"""
import unreal, os, json
SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
info = {}

for a in list(eas.get_all_level_actors()):
    if a.get_actor_label() == "A_Island_DeepPlane":
        eas.destroy_actor(a)

mesh = unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Meshes/SM_Island_Ocean")
if not mesh:
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == "A_Island_Ocean":
            c = a.get_component_by_class(unreal.StaticMeshComponent)
            mesh = c.get_editor_property("static_mesh")
info["mesh"] = mesh.get_name() if mesh else None

# MI_Sand_Island's depth tint does not darken this plane the way it darkens the seabed
# mesh, so the sea past the seabed boundary rendered as a pale flat slab and the horizon
# broke again. Give the plane its own near-black instance and let the translucent ocean
# above it supply the colour.
MATS = "/Game/SeaplaneVR/Environment/Materials"
MEL = unreal.MaterialEditingLibrary
dp = MATS + "/MI_DeepOcean"
if not unreal.EditorAssetLibrary.does_asset_exist(dp):
    parent = unreal.EditorAssetLibrary.load_asset(MATS + "/M_Sand_Island")
    f = unreal.MaterialInstanceConstantFactoryNew()
    sand = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MI_DeepOcean", MATS, unreal.MaterialInstanceConstant, f)
    MEL.set_material_instance_parent(sand, parent)
else:
    sand = unreal.EditorAssetLibrary.load_asset(dp)
MEL.set_material_instance_scalar_parameter_value(sand, "SandBrightness", 0.045)
MEL.set_material_instance_vector_parameter_value(sand, "SandTint", unreal.LinearColor(0.30, 0.42, 0.60, 1.0))
MEL.set_material_instance_scalar_parameter_value(sand, "SandNormalStrength", 0.0)
unreal.EditorAssetLibrary.save_asset(dp)
info["deep_material"] = dp
act = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -4500))
act.set_actor_label("A_Island_DeepPlane")
act.set_actor_scale3d(unreal.Vector(12000.0, 12000.0, 1.0))
c = act.static_mesh_component
c.set_static_mesh(mesh)
c.set_material(0, sand)
c.set_editor_property("cast_shadow", False)
try:
    c.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)
except Exception:
    pass
info["spawned"] = act.get_actor_label()
info["z_m"] = act.get_actor_location().z / 100.0
info["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "add_deepplane.json"), "w").write(json.dumps(info, indent=1))
unreal.SystemLibrary.quit_editor()

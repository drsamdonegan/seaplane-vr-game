"""Give the pines a bark instance and lighten it.

The trunks render as solid black bars along the rim -- the single worst artifact in
the lagoon shot. M_Bark_Island is a base Material assigned straight to the HISM slots,
so there is nothing to override; make an instance, tint it, and swap slot 0.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
MATS = "/Game/SeaplaneVR/Environment/Materials/"
MEL = unreal.MaterialEditingLibrary
out = {}

base = unreal.EditorAssetLibrary.load_asset(MATS + "M_Bark_Island")
leaf = unreal.EditorAssetLibrary.load_asset(MATS + "MI_Leaves_Mid")

# what are the leaves currently doing?
cur = {}
for n in ("LeafBrightness", "VarMix", "LeafRough", "LeafSpec"):
    try: cur[n] = round(float(MEL.get_material_instance_scalar_parameter_value(leaf, n)), 4)
    except Exception: cur[n] = "?"
for n in ("LeafDark", "LeafLight", "LeafSubsurface"):
    try:
        c = MEL.get_material_instance_vector_parameter_value(leaf, n)
        cur[n] = [round(c.r, 4), round(c.g, 4), round(c.b, 4)]
    except Exception: cur[n] = "?"
out["leaves_before"] = cur

path = MATS + "MI_Bark_Island"
if not unreal.EditorAssetLibrary.does_asset_exist(path):
    f = unreal.MaterialInstanceConstantFactoryNew()
    mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        "MI_Bark_Island", MATS.rstrip("/"), unreal.MaterialInstanceConstant, f)
    MEL.set_material_instance_parent(mi, base)
else:
    mi = unreal.EditorAssetLibrary.load_asset(path)

# sunlit Mediterranean pine bark seen at distance: pale warm grey, not near-black
MEL.set_material_instance_vector_parameter_value(mi, "BarkColor", unreal.LinearColor(0.30, 0.235, 0.175, 1.0))
MEL.set_material_instance_scalar_parameter_value(mi, "BarkRough", 0.88)
unreal.EditorAssetLibrary.save_asset(path)
out["bark_instance"] = path

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in eas.get_all_level_actors():
    if not a.get_actor_label().startswith("VegHISM_"):
        continue
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if m and "Pine" in m.get_name():
            c.set_material(0, mi)      # slot 0 is bark, slot 1 needles
            n += 1
out["pine_components_retinted"] = n
out["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "fix_bark.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()

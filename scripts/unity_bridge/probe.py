import unreal, os, json, traceback
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\probe_result.json"
r = {}
try:
    r["engine"] = str(unreal.SystemLibrary.get_engine_version())
    root = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
    r["glb_exists"] = os.path.isfile(os.path.join(root, "island.glb"))
    r["has_interchange_pipeline"] = hasattr(unreal, "InterchangeGenericAssetsPipeline")
    r["has_interchange_manager"] = hasattr(unreal, "InterchangeManager")
    r["has_asset_import_task"] = hasattr(unreal, "AssetImportTask")
    r["gltf_factories"] = [c for c in dir(unreal) if "GLTF" in c.upper()][:20]
    r["interchange"] = [c for c in dir(unreal) if "Interchange" in c][:25]
    r["has_mrq"] = hasattr(unreal, "MoviePipelineQueueSubsystem")
    r["texture_factory"] = hasattr(unreal, "TextureFactory")
    # can we see the existing content?
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    r["island_map_exists"] = unreal.EditorAssetLibrary.does_asset_exist("/Game/SeaplaneVR/Maps/L_Island")
    r["ok"] = True
except Exception as e:
    r["ok"] = False; r["error"] = traceback.format_exc()
open(OUT, "w").write(json.dumps(r, indent=2))

import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
out={}
sms=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
out["subsystem_methods"]=[m for m in dir(sms) if not m.startswith("_") and
                          ("lod" in m.lower() or "lightmap" in m.lower() or "build" in m.lower() or "uv" in m.lower())]
sm=unreal.EditorAssetLibrary.load_asset("/Game/Generated/Island/Geometry/Reference/SM_Island_T3_Reference_Nanite_UV")
if sm:
    try:
        bs=sms.get_lod_build_settings(sm,0)
        out["build_settings_type"]=str(type(bs))
        out["build_props"]=[p for p in dir(bs) if not p.startswith("_")][:40]
        out["gen_lightmap_now"]=str(bs.get_editor_property("generate_lightmap_uvs"))
        out["dst_index"]=str(bs.get_editor_property("dst_lightmap_index"))
    except Exception as e:
        out["get_lod_build_settings"]="ERR "+str(e)[:100]
    out["mesh_uv_channels"]=sm.get_num_uv_channels(0) if hasattr(sm,"get_num_uv_channels") else "?"
    out["lm_coord_index"]=str(sm.get_editor_property("light_map_coordinate_index"))
open(os.path.join(SP,"out","uv_api.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()

import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
out={}
for nm in ("Island_Sectors_SM_Island_OuterCliff_Rear_R","Island_Sectors_SM_Island_Plateau_R",
           "Island_Sectors_SM_Island_InteriorCliff_01"):
    sm=unreal.EditorAssetLibrary.load_asset("/Game/Generated/Island/Geometry/"+nm)
    if not sm: out[nm]="MISSING"; continue
    d={}
    for p in ("min_lod","lod_group","light_map_resolution","light_map_coordinate_index",
              "extended_bounds","positive_bounds_extension","negative_bounds_extension",
              "static_materials","never_stream","support_ray_tracing"):
        try:
            v=sm.get_editor_property(p)
            d[p]=("[%d mats]"%len(v)) if p=="static_materials" else str(v)[:110]
        except Exception as e: d[p]="ERR "+str(e)[:50]
    try:
        b=sm.get_bounds(); d["bounds_extent"]=str(b.box_extent); d["bounds_origin"]=str(b.origin)
    except Exception as e: d["bounds"]="ERR"
    try:
        d["num_lods"]=sm.get_num_lods(); d["tris0"]=sm.get_num_triangles(0)
        d["sections0"]=sm.get_num_sections(0)
    except Exception as e: d["lodinfo"]="ERR "+str(e)[:50]
    try:
        v,t,n,uv,tn=unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm,0,0)
        d["section_read"]={"verts":len(v),"tris":len(t)//3}
    except Exception as e: d["section_read"]="ERR "+str(e)[:60]
    out[nm]=d
open(os.path.join(SP,"out","why_no_render.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()

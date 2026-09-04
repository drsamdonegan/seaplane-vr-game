import unreal, json, os
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\discover_result.json"
r={}
def props(o, label):
    try:
        cls = o.get_class()
        out=[]
        for p in unreal.get_type_from_class(cls).__dict__ if False else []:
            pass
        # editor properties via introspection of the class default object
        names=set()
        for n in dir(o):
            if n.startswith('_'): continue
            names.add(n)
        r[label+"_dir"]=sorted([n for n in names if not callable(getattr(o,n,None))])[:80]
    except Exception as e:
        r[label+"_err"]=str(e)

p = unreal.InterchangeGenericAssetsPipeline()
mp = p.get_editor_property("mesh_pipeline")
cm = p.get_editor_property("common_meshes_properties")
props(mp,"mesh_pipeline"); props(cm,"common_meshes")
# what enum values exist
r["vertex_color_enum"] = [n for n in dir(unreal) if 'VertexColor' in n]
try:
    r["vc_options"]=[x for x in dir(unreal.InterchangeVertexColorImportOption) if not x.startswith('_')]
except Exception as e: r["vc_options_err"]=str(e)
r["combine_enum"]=[n for n in dir(unreal) if 'Combine' in n]
# nanite on an imported mesh
m = unreal.EditorAssetLibrary.load_asset("/Game/Generated/UnityIsland/Geometry/island/StaticMeshes/Cliffs")
if m:
    try: r["cliffs_nanite"]=bool(m.get_editor_property("nanite_settings").get_editor_property("enabled"))
    except Exception as e: r["cliffs_nanite_err"]=str(e)
    try: r["cliffs_lod0_verts"]=m.get_num_vertices(0)
    except Exception as e: pass
    try:
        d=m.get_editor_property("static_mesh_description") if False else None
    except Exception: pass
    try: r["cliffs_source_tris"]=m.get_num_triangles(0)
    except Exception: pass
open(OUT,'w').write(json.dumps(r,indent=2,default=str))

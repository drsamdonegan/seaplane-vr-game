"""Blender MCP: export only the new far cards, in explicit native centimetres."""
from pathlib import Path
import bpy,json,hashlib,os
import numpy as np
H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    assert os.getpid()==19768 and not bpy.data.is_dirty
    rows=[]
    for i in range(18):
        out=H/('crown-%02d-v002'%i);source=out/'HomeCrown.blend';proof=json.loads((out/'source.json').read_text());assert sha(source)==proof['source_sha256']
        bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
        proxy=bpy.data.objects['SM_HomeFarCrown_%02d'%i]
        for o in bpy.data.objects:o.select_set(False)
        proxy.hide_set(False);proxy.hide_viewport=False;proxy.hide_render=False;proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
        expected=np.array([v.co[:] for v in proxy.data.vertices])*100;proxy.data.vertices.foreach_set('co',expected.ravel());proxy.data.update()
        bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
        path=out/(proxy.name+'.fbx');assert not path.exists()
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        from io_scene_fbx import parse_fbx
        tree,_=parse_fbx.parse(str(path));obj=next(x for x in tree.elems if x.id==b'Objects');geom=next(x for x in obj.elems if x.id==b'Geometry');v=np.array(next(x for x in geom.elems if x.id==b'Vertices').props[0]).reshape(-1,3)
        assert np.max(np.abs(v-expected))<.001
        rows.append(dict(index=i,file=str(path),sha256=sha(path),source_sha256=sha(source),vertices=len(v),triangles=len(proxy.data.polygons),bounds_cm=[v.min(0).tolist(),v.max(0).tolist()],atlas=str(out/'CrownAtlas.png'),atlas_sha256=sha(out/'CrownAtlas.png')))
        (out/'export.json').write_text(json.dumps(rows[-1],indent=2))
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
    (H/'exports.json').write_text(json.dumps(rows,indent=2))
    return dict(result='18_DISTANT_CROWNS_EXPORTED',meshes=len(rows),triangles=sum(x['triangles'] for x in rows),clean_source=bpy.data.filepath)

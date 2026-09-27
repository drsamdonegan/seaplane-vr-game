"""Blender MCP: compensated native export; reopen unchanged authoring source."""
from pathlib import Path
import bpy,json,numpy as np,hashlib,os
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 proof=read(H/'source-manifest.json');source=Path(proof['source']);assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==proof['sha256'];out=H/'HomeWoodedRelief02.fbx';assert not out.exists();o=bpy.data.objects[proof['mesh']];d=np.load(H/'geometry02.npz');v=d['vertices'].astype(float);f=d['triangles'];rows=[r for r in read(H/'terrain-bindings.json') if 'Clean_upper17.' in r['mesh']];assert len(rows)==3 and all(r['transform']==rows[0]['transform'] for r in rows);tr=np.array(rows[0]['transform']);local=v*100;local[:,1]*=-1;local=(local-tr[:3])/tr[7:];local[:,1]*=-1;o.data.vertices.foreach_set('co',local.ravel());o.data.update();normals=d['normals']*tr[7:];normals/=np.linalg.norm(normals,axis=1)[:,None];o.data.normals_split_custom_set_from_vertices(normals.tolist());bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
 for other in bpy.context.selected_objects:other.select_set(False)
 o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
 assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
 from io_scene_fbx import parse_fbx
 root,_=parse_fbx.parse(str(out));objects=next(e for e in root.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);idx=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (idx<0).sum()==len(f) and abs(fv-local).max()<.006
 layer=next(e for e in g.elems if e.id==b'LayerElementNormal');fn=np.array(next(e for e in layer.elems if e.id==b'Normals').props[0]).reshape(-1,3);fn=fn[np.array(next(e for e in layer.elems if e.id==b'NormalsIndex').props[0])];vid=np.where(idx<0,-idx-1,idx);err=np.linalg.norm(fn-normals[vid],axis=1);assert err.max()<.015,float(err.max())
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and sha(source)==proof['sha256'];r=dict(result='WOODED_RELIEF_FBX_VERIFIED',source_sha256=proof['sha256'],fbx=str(out),fbx_sha256=sha(out),mesh=proof['mesh'],triangles=len(f),vertices=len(v),normal_export_max_error=float(err.max()),transform=tr.tolist(),root_fit_pending=True);(H/'export-manifest.json').write_text(json.dumps(r,indent=2));return r

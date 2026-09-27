"""Blender MCP authoring and exact export of the connected coastal study."""
from pathlib import Path
import bpy,json,hashlib,os,numpy as np
H=Path(__file__).parent;P=H.with_name('home-wooded-relief-v001');SOURCE=P/'HomeWoodedRelief03.blend';OUT=H/'HomeCoastConnected03.blend'
NAMES={'coast':('HomeRimJoin_Coast_02','SM_HomeCoastConnected03'),'upper':('SM_HomeWoodedRelief02','SM_HomeUpperConnected03')}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def owned():assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
def fingerprint(o):
 r=dict(type=o.type,matrix=[list(row) for row in o.matrix_world])
 if o.type=='MESH':
  m=o.data;r['mesh']=hashlib.sha256(arr(m.vertices,'co',3).tobytes()+arr(m.loops,'vertex_index',dtype=np.int32).tobytes()+arr(m.polygons,'material_index',dtype=np.int32).tobytes()).hexdigest()
 return r
def inspect():
 owned();assert sha(SOURCE)==read(H/'connected-proposal.json')['source_sha256'];bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);rows=[]
 for key,(old,new) in NAMES.items():
  o=bpy.data.objects[old];d=np.load(H/('connected-'+key+'.npz'));assert np.array_equal(arr(o.data.vertices,'co',3),d['previous_vertices']);assert np.array_equal(arr(o.data.loops,'vertex_index',dtype=np.int32).reshape(-1,3),d['triangles']);assert np.array_equal(np.array(o.matrix_world),np.eye(4));rows.append(dict(key=key,name=old,materials=[m.name for m in o.data.materials],vertices=len(o.data.vertices)))
 r=dict(result='H227_CONNECTED_SURFACES_INSPECTED',source=str(SOURCE),sha256=sha(SOURCE),rows=rows);(H/'connected-source-inspection.json').write_text(json.dumps(r,indent=2));return r
def author():
 owned();assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not OUT.exists();proof=read(H/'connected-proposal.json');others={o.name:fingerprint(o) for o in bpy.data.objects if o.name not in [r[0] for r in NAMES.values()]};rows=[]
 for key,(old,new) in NAMES.items():
  row=next(q for q in proof['meshes'] if q['key']==key);path=H/row['geometry_file'];assert sha(path)==row['sha256'];d=np.load(path);o=bpy.data.objects[old];m=o.data;uvs={l.name:arr(l.data,'uv',2) for l in m.uv_layers};assert np.array_equal(arr(m.vertices,'co',3),d['previous_vertices']);o.name=new;m.name=new;m.vertices.foreach_set('co',d['vertices'].ravel());m.update();m.normals_split_custom_set_from_vertices(d['normals'].tolist());m.update();assert all(np.array_equal(arr(m.uv_layers[k].data,'uv',2),v) for k,v in uvs.items());rows.append(dict(row,mesh=new))
 bpy.context.scene['H228_connected_scope']=read(H/'connected-design.json')['scope'];bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True);digest=sha(OUT);bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False)
 assert not bpy.data.is_dirty and {k:fingerprint(bpy.data.objects[k]) for k in others}==others
 for key,(_,name) in NAMES.items():assert np.array_equal(arr(bpy.data.objects[name].data.vertices,'co',3),np.load(H/('connected-'+key+'.npz'))['vertices'])
 r=dict(result='CONNECTED_CLIFF_SOURCE_SAVED_REOPENED',source=str(OUT),sha256=digest,parent_sha256=sha(SOURCE),meshes=rows,other_source_objects_exact=len(others),all_soil_and_dressing_unchanged=True,art_accepted=False);(H/'connected-source-manifest.json').write_text(json.dumps(r,indent=2));return r
def export():
 owned();proof=read(H/'connected-source-manifest.json');assert Path(bpy.data.filepath).resolve()==OUT.resolve() and sha(OUT)==proof['sha256'];rows=[]
 for row in proof['meshes']:
  key=row['key'];name=row['mesh'];out=H/(name+'.fbx');assert not out.exists();o=bpy.data.objects[name];d=np.load(H/row['geometry_file']);v=d['vertices'].astype(float);bindings=[q for q in read(H/'connected-bindings.json') if q['key']==key];assert len(bindings)==3 and all(q['transform']==bindings[0]['transform'] for q in bindings);tr=np.array(bindings[0]['transform']);local=v*100;local[:,1]*=-1;local=(local-tr[:3])/tr[7:];local[:,1]*=-1;o.data.vertices.foreach_set('co',local.ravel());o.data.update();normals=d['normals']*tr[7:];normals/=np.linalg.norm(normals,axis=1)[:,None];o.data.normals_split_custom_set_from_vertices(normals.tolist());bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
  for other in bpy.context.selected_objects:other.select_set(False)
  o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
  assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  from io_scene_fbx import parse_fbx
  root,_=parse_fbx.parse(str(out));objects=next(e for e in root.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);idx=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (idx<0).sum()==len(d['triangles']) and abs(fv-local).max()<.006
  rows.append(dict(key=key,mesh=name,fbx=str(out),sha256=sha(out),triangles=len(d['triangles']),transform=tr.tolist()))
  bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False)
 assert not bpy.data.is_dirty and sha(OUT)==proof['sha256'];r=dict(result='CONNECTED_CLIFF_FBX_EXPORTED',source_sha256=proof['sha256'],meshes=rows);(H/'connected-export-manifest.json').write_text(json.dumps(r,indent=2));return r
def close():
 owned();proof=read(H/'connected-source-manifest.json');assert Path(bpy.data.filepath).resolve()==OUT.resolve() and sha(OUT)==proof['sha256'];r=dict(pid=os.getpid(),source=str(OUT),sha256=proof['sha256'],dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(r,indent=2));return r
def expectations():
 owned()
 from io_scene_fbx import parse_fbx
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 import math
 proofs=[];trees=[]
 for e in read(H/'connected-export-manifest.json')['meshes']:
  assert sha(Path(e['fbx']))==e['sha256'];root,_=parse_fbx.parse(e['fbx']);objects=next(x for x in root.elems if x.id==b'Objects');g=next(x for x in objects.elems if x.id==b'Geometry');v=np.array(next(x for x in g.elems if x.id==b'Vertices').props[0],np.float32).reshape(-1,3);ix=np.array(next(x for x in g.elems if x.id==b'PolygonVertexIndex').props[0]);f=np.where(ix<0,-ix-1,ix).reshape(-1,3);nl=next(x for x in g.elems if x.id==b'LayerElementNormal');n=np.array(next(x for x in nl.elems if x.id==b'Normals').props[0],np.float32).reshape(-1,3);ni=next((x for x in nl.elems if x.id==b'NormalsIndex'),None);n=(n[np.array(ni.props[0])] if ni else n).reshape(-1,3,3);ul=next((x for x in g.elems if x.id==b'LayerElementUV'),None)
  if ul:
   uv=np.array(next(x for x in ul.elems if x.id==b'UV').props[0],np.float32).reshape(-1,2);ui=next((x for x in ul.elems if x.id==b'UVIndex'),None);uv=(uv[np.array(ui.props[0])] if ui else uv).reshape(-1,3,2)
  else:uv=np.zeros((len(f),3,2),np.float32)
  d=np.load(H/('connected-'+e['key']+'.npz'));v[:,1]*=-1;n[:,:,1]*=-1;out=H/('connected-expectations-'+e['key']+'.npz');np.savez_compressed(out,vertices_cm=v,triangles=f,normals=n,corner_uv=uv,material_indices=d['material_indices']);proofs.append(dict(key=e['key'],file=out.name,sha256=sha(out),triangles=len(f),has_uv=ul is not None));wv=d['vertices'].copy();wv[:,1]*=-1;trees.append((e['key'],BVHTree.FromPolygons(wv.tolist(),d['triangles'].tolist(),all_triangles=True)))
 rays=[]
 for angle in [10,16,19,25,33,37,43,51,59,66,71,78]:
  a=math.radians(angle);direction=Vector((math.cos(a),-math.sin(a),0))
  for z in [2,8,14,20,26,32]:
   start=Vector((0,-195.25,z))+direction*400;hits=[]
   for key,tree in trees:
    p,n,ix,dist=tree.ray_cast(start,-direction,350)
    if p is not None:hits.append(dict(key=key,expected_cm=[x*100 for x in p],distance=dist))
   if hits:rays.append(dict(angle=angle,height_m=z,direction=list(direction),**min(hits,key=lambda x:x['distance'])))
 (H/'connected-expectations-proof.json').write_text(json.dumps(proofs,indent=2));(H/'connected-contact-rays.json').write_text(json.dumps(rays,indent=2));return dict(result='CONNECTED_EXPECTATIONS_AND_CONTACTS_READY',triangles=sum(p['triangles'] for p in proofs),rays=len(rays))

"""Blender MCP authoring of the inspected terrain proposal. Requires owned native slot."""
from pathlib import Path
import bpy,json,hashlib,os,numpy as np
H=Path(__file__).parent;T=H.with_name('home-rim-geology-v001');SOURCE=T/'HomeCoastEnvironment18.blend';OUT=H/'HomeWoodedRelief02.blend';NAME='SM_HomeWoodedRelief02'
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
 owned();initial=dict(file=bpy.data.filepath,objects=len(bpy.data.objects));cfg=read(H/'relief02.json');assert sha(SOURCE)==cfg['parent_sha256'];bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);o=bpy.data.objects['HomeUpperLimestone17'];d=np.load(T/'upper-geometry17.npz')
 assert np.max(abs(arr(o.data.vertices,'co',3)-d['vertices']))<.0001 and np.array_equal(arr(o.data.loops,'vertex_index',dtype=np.int32).reshape(-1,3),d['triangles'])
 assert np.array_equal(np.array(o.matrix_world),np.eye(4))
 r=dict(result='ACCEPTED_GROUND_SOURCE_INSPECTED',initial=initial,pid=os.getpid(),source=str(SOURCE),sha256=sha(SOURCE),vertices=len(o.data.vertices),triangles=len(o.data.polygons),objects=len(bpy.data.objects),uvs=[l.name for l in o.data.uv_layers],custom_normals=o.data.has_custom_normals,object_transform_identity=True)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def author():
 owned();assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not OUT.exists();assert sha(SOURCE)==read(H/'source-inspection.json')['sha256'];proof=read(H/'proposal02.json');assert proof['proposal_sha256']==sha(H/'proposal02.npz') and proof['boundary_exact'] and proof['crest_terrain_exact'];d=np.load(H/'proposal02.npz');o=bpy.data.objects['HomeUpperLimestone17'];m=o.data;others={x.name:fingerprint(x) for x in bpy.data.objects if x!=o}
 assert np.max(abs(arr(m.vertices,'co',3)-d['previous_vertices']))<.0001;f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);assert np.array_equal(f,d['triangles']) and np.array_equal(mat,d['material_indices']);uvs={l.name:arr(l.data,'uv',2) for l in m.uv_layers}
 o.name=NAME;m.name=NAME;m.vertices.foreach_set('co',d['vertices'].astype(np.float32).ravel());m.update();m.normals_split_custom_set_from_vertices(d['normals'].tolist());m.update();assert all(np.array_equal(arr(m.uv_layers[k].data,'uv',2),v) for k,v in uvs.items())
 # World XY mapping remains exact. The changed surface is inland ground; accepted
 # cliff/crest surfaces and their UVs remain untouched.
 dressing=read(H/'dressing-proposal.json');text=bpy.data.texts.new('H227_WoodedRelief_Transport.json');text.write(json.dumps(dressing,sort_keys=True));bpy.context.scene['H227_scope']=read(H/'relief02.json')['scope'];bpy.context.scene['H227_dressing_status']='Source transport proposal. Root skirts and static rock footprint fitting pending; native visual acceptance pending.';bpy.context.scene['H227_world_baseline_sha256']=sha(H/'world-baseline.json.gz')
 np.savez_compressed(H/'geometry02.npz',vertices=arr(m.vertices,'co',3),triangles=f,normals=d['normals'],material_indices=mat,singular_vertex=d['singular_vertex'],uv0=arr(m.uv_layers[0].data,'uv',2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True);digest=sha(OUT);bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and {k:fingerprint(bpy.data.objects[k]) for k in others}==others;assert np.array_equal(arr(bpy.data.objects[NAME].data.vertices,'co',3),d['vertices'].astype(np.float32));assert json.loads(bpy.data.texts['H227_WoodedRelief_Transport.json'].as_string())==dressing
 r=dict(result='WOODED_RELIEF_SOURCE_SAVED_REOPENED_ROOT_FIT_PENDING',source=str(OUT),sha256=digest,parent_sha256=sha(SOURCE),proposal_sha256=sha(H/'proposal02.npz'),dressing_proposal_sha256=sha(H/'dressing-proposal.json'),mesh=NAME,vertices=len(d['vertices']),triangles=len(f),other_source_objects_exact=len(others),transported_instances=dressing['instances'],root_fit_pending=True,native_visual_review_pending=True,art_accepted=False)
 (H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
def close():
 owned();proof=read(H/'source-manifest.json');assert Path(bpy.data.filepath).resolve()==Path(proof['source']).resolve() and sha(Path(proof['source']))==proof['sha256'];r=dict(pid=os.getpid(),source=proof['source'],sha256=proof['sha256'],dirty=False,saved_reopened=True);(H/'blender-ready-to-close.json').write_text(json.dumps(r,indent=2));return r

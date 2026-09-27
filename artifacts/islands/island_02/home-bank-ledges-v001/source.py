"""Inspect and author a versioned limestone ledges through Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('home-low-shore-v001');SOURCE=P/'HomeLowShore01.blend';OUT=H/'HomeBankLedges01.blend';NAME='HomeBankLedges01'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def fingerprint(o):
 r=dict(type=o.type,matrix=[list(row) for row in o.matrix_world])
 if o.type=='MESH':
  m=o.data;r['mesh']=hashlib.sha256(arr(m.vertices,'co',3).tobytes()+arr(m.loops,'vertex_index',dtype=np.int32).tobytes()+arr(m.polygons,'material_index',dtype=np.int32).tobytes()).hexdigest()
 return r
def inspect():
 cfg=read(H/'ledges.json');assert not bpy.data.is_dirty and sha(SOURCE)==cfg['parent_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
 o=bpy.data.objects['HomeLowShore01'];m=o.data;d=np.load(P/'geometry01.npz')
 assert np.array_equal(arr(m.vertices,'co',3),d['vertices']) and np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),d['triangles'])
 r=dict(result='H218_SOURCE_INSPECTED',source=str(SOURCE),sha256=sha(SOURCE),pid=os.getpid(),mesh=o.name,objects=len(bpy.data.objects),vertices=len(m.vertices),triangles=len(m.polygons),custom_normals=m.has_custom_normals,uvs=[x.name for x in m.uv_layers])
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def author():
 cfg=read(H/'ledges.json');assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not OUT.exists()
 assert sha(SOURCE)==cfg['parent_sha256'];stem=cfg['proposal_stem'];proof=read(H/(stem+'.json'));d=np.load(H/(stem+'.npz'))
 assert proof['collapsed_faces']==0 and proof['boundary_exact'] and proof['xy_exact'] and proof['submerged_exact'] and proof['upper_exact']
 assert read(H/'profile-check.json')['nonpositive_samples']==0
 o=bpy.data.objects['HomeLowShore01'];m=o.data;assert np.array_equal(arr(m.vertices,'co',3),d['previous_vertices'])
 others={ob.name:fingerprint(ob) for ob in bpy.data.objects if ob!=o};uvs={x.name:arr(x.data,'uv',2) for x in m.uv_layers};f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32)
 o.name=NAME;m.name=NAME;m.vertices.foreach_set('co',d['vertices'].ravel());m.update()
 # XY and the cylindrical U coordinate remain exact. Only height V changes.
 assert list(uvs)==['UV0World']
 old_uv=uvs['UV0World'];new_uv=old_uv.copy();changed=np.abs(d['vertices'][:,2]-d['previous_vertices'][:,2])>1e-6
 loop_vertices=f.ravel();take=changed[loop_vertices];new_uv[take,1]=d['vertices'][loop_vertices[take],2]/4
 m.uv_layers['UV0World'].data.foreach_set('uv',new_uv.ravel());m.update()
 assert np.array_equal(arr(m.uv_layers['UV0World'].data,'uv',2),new_uv)
 assert np.array_equal(f,d['triangles']) and np.array_equal(mat,d['materials']) and not m.has_custom_normals
 dressing=read(H/'dressing-proposal.json');text=bpy.data.texts.new('H223_Dressing_Transport.json');text.write(json.dumps(dressing,indent=2))
 np.savez_compressed(H/'geometry01.npz',vertices=arr(m.vertices,'co',3),triangles=f,materials=mat,normals=arr(m.corner_normals,'vector',3),uv0=arr(m.uv_layers[0].data,'uv',2))
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True);digest=sha(OUT);bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False)
 assert not bpy.data.is_dirty and {name:fingerprint(bpy.data.objects[name]) for name in others}==others
 assert np.array_equal(arr(bpy.data.objects[NAME].data.uv_layers['UV0World'].data,'uv',2),new_uv)
 assert np.array_equal(arr(bpy.data.objects[NAME].data.vertices,'co',3),d['vertices']) and json.loads(bpy.data.texts['H223_Dressing_Transport.json'].as_string())==dressing
 r=dict(result='HOME_BANK_LEDGES_SOURCE_SAVED_REOPENED',source=str(OUT),sha256=digest,parent_sha256=cfg['parent_sha256'],mesh=NAME,pid=os.getpid(),other_objects_exact=len(others),proposal=proof,dressing_transport_rows=len(dressing['rows']),native_visual_review_pending=True)
 (H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r

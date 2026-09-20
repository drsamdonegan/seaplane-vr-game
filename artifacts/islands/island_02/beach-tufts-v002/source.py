"""Layer scanned clumps into beach-only tufts. Official Blender MCP only."""
from pathlib import Path
import json,hashlib,os,math
import bpy,numpy as np
H=Path(__file__).parent;R=H.parents[3];P=R/'artifacts/environment/groundcover-v1/ShoreGrass.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def author():
 old=json.loads((H.with_name('beach-tufts-v001')/'source-inspection.json').read_text());assert sha(P)==old['sha256'];target=H/'BeachTufts02.blend';assert not target.exists();bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);cfg=json.loads((H/'config.json').read_text());rows=[]
 for o in list(bpy.context.scene.objects):
  src=o.data;src.calc_loop_triangles();v=np.array([x.co[:] for x in src.vertices]);tri=np.array([t.vertices[:] for t in src.loop_triangles]);loops=np.array([t.loops[:] for t in src.loop_triangles]);uv=np.array([x.uv[:] for x in src.uv_layers.active.data])[loops].reshape(-1,2);normal=np.array([n.vector[:] for n in src.corner_normals])[loops].reshape(-1,3);verts=[];faces=[];normals=[];zmin=v[:,2].min()
  for copy in cfg['copies']:
   a=math.radians(copy['angle_deg']);rot=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);matrix=rot@np.diag([copy['horizontal_scale'],copy['horizontal_scale'],copy['height_scale']]);q=(v-[0,0,zmin])@matrix.T+[0,0,zmin];norm=normal@np.linalg.inv(matrix);norm/=np.linalg.norm(norm,axis=1)[:,None];faces.extend((tri+len(verts)).tolist());verts.extend(q.tolist());normals.extend(norm.tolist())
  name=o.name.replace('ShoreGrass','BeachTuft02');m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();m.materials.append(src.materials[0]);layer=m.uv_layers.new(name='UVMap')
  for item,value in zip(layer.data,np.tile(uv,(3,1))):item.uv=value
  for face in m.polygons:face.use_smooth=True
  m.normals_split_custom_set(normals);m.update();m.calc_loop_triangles();assert len(m.loop_triangles)==len(tri)*3;vv=np.array([x.co[:] for x in m.vertices]);assert np.array_equal(vv[:len(v)],v);assert abs(vv[:,2].max()-v[:,2].max())<1e-7 and abs(vv[:,2].min()-zmin)<1e-7;o.data=m;o.name=name;rows.append(dict(name=name,original_triangles=len(tri),triangles=len(m.loop_triangles),vertices=len(vv),original_vertices_exact=True,height_range_exact=True,bounds=[vv.min(0).tolist(),vv.max(0).tolist()]))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(P)==old['sha256'];r=dict(result='BEACH_TUFT_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),original_source_sha256=old['sha256'],objects=20,meshes=rows,config=cfg,clean=True);write('source-manifest.json',r);return dict(result=r['result'],sha256=r['sha256'],objects=20)
def export():
 # Same verified FBX export contract as trial1, with this revision's destination names.
 path=H.with_name('beach-tufts-v001')/'source.py';text=path.read_text();body=text[text.index('def export():'):].replace('SM_BeachTuft01_','SM_BeachTuft02_');namespace=globals().copy();exec(compile(body,str(path),'exec'),namespace);return namespace['export']()
def close():
 assert not bpy.data.is_dirty;r=dict(result='BEACH_TUFT_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

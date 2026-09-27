from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent

def main():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).name=='HomeUpperLimestone16.blend';source=H/'HomeUpperLimestone17.blend';assert not source.exists();reports=[]
 for key,name in [('upper','HomeUpperLimestone16'),('coast','HomeRimJoin_Coast_02')]:
  d=np.load(H/(key+'-geometry16.npz'));v=d['vertices'];f=d['triangles'];n=d['normals'];used=np.unique(f);remap=np.full(len(v),-1,int);remap[used]=np.arange(len(used));nf=remap[f];nv=v[used];nn=n[used];assert np.isfinite(nn).all() and np.linalg.norm(nn,axis=1).min()>.5;o=bpy.data.objects[name];materials=list(o.data.materials);slots=np.array([p.material_index for p in o.data.polygons]);mesh=bpy.data.meshes.new('Clean_'+key+'17');mesh.from_pydata(nv.tolist(),[],nf.tolist());mesh.update();mesh.polygons.foreach_set('use_smooth',np.ones(len(nf),bool))
  for m in materials:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',slots);uv=mesh.uv_layers.new(name='UV0World');ids=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',ids);uv.data.foreach_set('uv',(nv[ids,:2]/4).ravel());singular=int(remap[40770]) if key=='upper' else -1
  if singular>=0:
   for e in mesh.edges:
    if singular in e.vertices:e.use_edge_sharp=True
  mesh.normals_split_custom_set_from_vertices(nn.tolist());mesh.update();o.data=mesh
  if key=='upper':o.name='HomeUpperLimestone17'
  np.savez_compressed(H/(key+'-geometry17.npz'),vertices=nv,triangles=nf,normals=nn,material_indices=slots,singular_vertex=singular);assert np.array_equal(nv[nf],v[f]);reports.append(dict(key=key,removed_unused_vertices=int(len(v)-len(nv)),vertices=len(nv),triangles=len(nf),positions_topology_normals_unchanged=True))
 bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);digest=hashlib.sha256(source.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty;result=dict(result='TWO_CLIFF_MESHES_CLEANED_SAVED_REOPENED',source=str(source),sha256=digest,meshes=reports);(H/'source17.json').write_text(json.dumps(result,indent=2));return result

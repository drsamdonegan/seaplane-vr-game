"""Restore the original shared shelf edge with a smooth submerged entrance taper."""
from pathlib import Path
import bpy,os,json,gzip,numpy as np,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 cfg=json.loads((H/'config.json').read_text());assert os.getpid()==cfg['owner_pid'] and not bpy.data.is_dirty and not bpy.data.filepath
 assert {o.name for o in bpy.data.objects}=={'Cube','Camera','Light'}
 d=np.load(H/'SM_NAV_EntranceSeabed-source.npz');base=d['vertices'];f=d['triangles'];boundary=d['boundary'];v=base.copy()
 t=np.clip((cfg['taper_start_blender_y_m']-v[:,1])/(cfg['taper_start_blender_y_m']-cfg['taper_end_blender_y_m']),0,1);w=t*t*t*(t*(t*6-15)+10);v[:,0]*=1-(1-cfg['terminal_x_factor'])*w
 assert np.array_equal(v[:,1:],base[:,1:]) and np.array_equal(v[base[:,1]>=-120],base[base[:,1]>=-120])
 area=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);assert np.all(area[:,2]>0)
 shelf=np.load(H/'SM_NAV_OuterShelf-source.npz');sv=shelf['vertices'];sf=shelf['triangles'];sb=shelf['boundary'];terminal=boundary[base[boundary].mean(1)[:,1]<-145];ids=np.unique(terminal);lookup={tuple(np.round(p,5)):i for i,p in enumerate(sv)};mapped=np.array([lookup[tuple(np.round(v[i],5))] for i in ids]);error=np.linalg.norm(v[ids]-sv[mapped],axis=1);assert error.max()<1e-5
 # Every terminal edge must be an actual edge of the adjoining shelf, not merely near it.
 edge_lookup={tuple(sorted(e)) for e in sb.tolist()};vi={i:j for i,j in zip(ids,mapped)};assert all(tuple(sorted([vi[a],vi[b]])) in edge_lookup for a,b in terminal)
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
 material=bpy.data.materials.new('Seabed_clay');material.diffuse_color=(.45,.36,.24,1)
 for name,vv,ff in [(cfg['object_name'],v,f),('Context_OuterShelf',sv,sf),('Context_DeepSeabed',np.load(H/'SM_NAV_DeepSeabed-source.npz')['vertices'],np.load(H/'SM_NAV_DeepSeabed-source.npz')['triangles'])]:
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(vv.tolist(),[],ff.tolist());mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(material)
  for p in mesh.polygons:p.use_smooth=True
 # Original UVs are preserved on the repaired render mesh, including every polygon corner.
 data=json.loads(gzip.decompress((H/'SM_LM_Flat_EntranceSeabed-geometry.json.gz').read_bytes()));s=data['sections'][0];uv=np.asarray(s['uvs']);tr=data['matches'][0]['facts']['world_transform'];original=(np.asarray(s['vertices_local_cm'])*np.array(tr[7:])+np.array(tr[:3]))/100;original[:,1]*=-1
 first={tuple(np.round(p,6)):i for i,p in enumerate(original)};uvs=np.asarray([uv[first[tuple(np.round(p,6))]] for p in base]);mesh=bpy.data.objects[cfg['object_name']].data;layer=mesh.uv_layers.new(name='UVMap')
 for loop in mesh.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
 np.savez_compressed(H/'EntranceSeabed-geometry.npz',vertices=v,base_vertices=base,triangles=f,uvs=uvs,boundary=boundary)
 src=H/cfg['source_name'];assert not src.exists();bpy.ops.wm.save_as_mainfile(filepath=str(src));digest=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and hashlib.sha256(src.read_bytes()).hexdigest()==digest
 readback=np.array([p.co[:] for p in bpy.data.objects[cfg['object_name']].data.vertices]);assert abs(readback-v).max()<.00003
 result=dict(result='SUBMERGED_ENTRANCE_TAPER_SAVED_REOPENED',source_sha256=digest,vertices=len(v),triangles=len(f),changed_vertices=int((abs(v[:,0]-base[:,0])>1e-6).sum()),max_horizontal_change_m=float(abs(v[:,0]-base[:,0]).max()),height_change_m=0,terminal_shared_edges=len(terminal),terminal_shared_points=len(ids),max_terminal_join_error_m=float(error.max()),unchanged_y_above=-120,minimum_changed_depth_m=float(-v[abs(v[:,0]-base[:,0])>1e-6,2].max()),context_unchanged=True)
 (H/'author.json').write_text(json.dumps(result,indent=2));return result

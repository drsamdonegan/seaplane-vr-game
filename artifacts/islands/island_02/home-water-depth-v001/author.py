from pathlib import Path
import bpy,os,json,numpy as np,hashlib
H=Path(__file__).parent;old=H.with_name('home-seabed-v001')
def main():
 cfg=json.loads((H/'config.json').read_text());assert os.getpid()==cfg['owner_pid'] and not bpy.data.is_dirty and not bpy.data.filepath
 previous=old/'HomeEntranceSeabed.blend';digest=hashlib.sha256(previous.read_bytes()).hexdigest();assert digest==json.loads((old/'author.json').read_text())['source_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(previous),load_ui=False,use_scripts=False)
 data=np.load(old/'EntranceSeabed-geometry.npz');base=data['base_vertices'];current=data['vertices'];f=data['triangles'];boundary=data['boundary'];v=base.copy();o=bpy.data.objects['HomeEntranceSeabed_01'];assert abs(np.array([p.co[:] for p in o.data.vertices])-current).max()<.00003
 t=np.clip((cfg['taper_start_blender_y_m']-v[:,1])/(cfg['taper_start_blender_y_m']-cfg['taper_end_blender_y_m']),0,1);w=t*t*t*(t*(t*6-15)+10);v[:,0]*=1-(1-cfg['terminal_x_factor'])*w
 assert np.array_equal(v[:,1:],current[:,1:]) and np.array_equal(v[base[:,1]>=-60],current[base[:,1]>=-60])
 area=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);assert np.all(area[:,2]>0)
 shelf=np.load(old/'SM_NAV_OuterShelf-source.npz');sv=shelf['vertices'];sb=shelf['boundary'];seams=boundary[np.max(base[boundary,1],axis=1)<=-75];ids=np.unique(seams);lookup={tuple(np.round(p,5)):i for i,p in enumerate(sv)};mapped=np.array([lookup[tuple(np.round(v[i],5))] for i in ids]);error=np.linalg.norm(v[ids]-sv[mapped],axis=1);assert error.max()<1e-5
 edge_lookup={tuple(sorted(e)) for e in sb.tolist()};vi={i:j for i,j in zip(ids,mapped)};assert all(tuple(sorted([vi[a],vi[b]])) in edge_lookup for a,b in seams)
 o.name=cfg['object_name'];o.data.name=cfg['object_name'];o.data.vertices.foreach_set('co',v.ravel());o.data.update()
 np.savez_compressed(H/'EntranceSeabed-geometry.npz',vertices=v,base_vertices=current,triangles=f,uvs=data['uvs'],boundary=boundary)
 src=H/cfg['source_name'];assert not src.exists();bpy.ops.wm.save_as_mainfile(filepath=str(src));newhash=hashlib.sha256(src.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and hashlib.sha256(src.read_bytes()).hexdigest()==newhash
 assert abs(np.array([p.co[:] for p in bpy.data.objects[cfg['object_name']].data.vertices])-v).max()<.00003 and hashlib.sha256(previous.read_bytes()).hexdigest()==digest
 changed=abs(v[:,0]-current[:,0])>1e-6
 result=dict(result='ENTRANCE_LATERAL_AND_TERMINAL_JOINS_SAVED_REOPENED',source_sha256=newhash,previous_source_sha256=digest,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),max_horizontal_change_m=float(abs(v[:,0]-current[:,0]).max()),height_change_m=0,shared_edges=len(seams),shared_points=len(ids),max_join_error_m=float(error.max()),unchanged_y_above=-60,minimum_changed_depth_m=float(-v[changed,2].max()),context_unchanged=True)
 (H/'author.json').write_text(json.dumps(result,indent=2));return result

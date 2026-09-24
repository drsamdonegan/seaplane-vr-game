"""Blend one folded waterline patch to the already-screened coarse field.
The fine field remains everywhere beyond1.5m of the measured intersection cluster.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,time,os
H=Path(__file__).parent;S=H.with_name('cliff-cage-v059')
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
 started=time.monotonic();prefix='fine-collar';q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend'
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256'] and not (H/(prefix+'-geometry.json')).exists()
 d=np.load(H/'fine-alternate-union.npz');old=np.load(H/'compressed-union.npz');v=d['vertices'].copy();ref=d['reference_vertices'];f=d['triangles'];parents=d['source_faces'];bary=d['source_barycentric']
 used,first=np.unique(f,return_index=True);assert np.array_equal(used,np.arange(len(v)))
 coarse_delta=(old['vertices']-old['reference_vertices'])[:,0];coarse=np.einsum('ij,ij->i',bary.reshape(-1,3)[first],coarse_delta[old['triangles'][parents[first//3]]])
 r=np.hypot(-ref[:,1].astype(float)-200.025,ref[:,2].astype(float)-2.03);t=np.clip((r-.35)/1.15,0,1);w=1-t*t*(3-2*t);w[ref[:,0]>=65]=0
 v[:,0]=(v[:,0].astype(float)+w*(ref[:,0]+coarse-v[:,0])).astype(np.float32)
 changed=np.any(v!=d['vertices'],axis=1);assert np.array_equal(v[:,1:],ref[:,1:])
 np.savez_compressed(H/(prefix+'-union.npz'),vertices=v,reference_vertices=ref,triangles=f,source_faces=parents,source_barycentric=bary)
 records=[];boundaries=[];start=0;closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))
 for si,name in enumerate(['SM_Island02_Sector_04','SM_Island02_Sector_05']):
  previous=np.load(S/(name+'.npz'));count=len(previous['triangles']);selected=(parents>=start)&(parents<start+count);sf=f[selected];u,ii=np.unique(sf,return_inverse=True);sv=v[u];sr=ref[u];sf=ii.reshape(-1,3);ring=closure['ring'](sf)
  ext=closure['masks'](name,previous['before_triangles'])[si][previous['parent_faces']][parents[selected]-start];assert np.array_equal(sv[np.unique(sf[ext])],sr[np.unique(sf[ext])])
  boundaries.append({tuple(sorted((sv[a].tobytes(),sv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))});areas=[]
  for coords in [sv,sv*np.array([100,-100,100],np.float32)]:
   p=coords[sf].astype(float);areas.append(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5)
  np.savez_compressed(H/(prefix+'-'+name+'.npz'),vertices=sv,reference_vertices=sr,triangles=sf,source_faces=parents[selected]-start,source_barycentric=bary[selected],shared_boundary_vertex_ids=ring)
  records.append(dict(name=name,vertices=len(sv),triangles=len(sf),minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist(),shared_boundary=len(ring),maximum_delta_xyz_m=np.max(abs(sv-sr),axis=0).tolist()))
  start+=count
 assert boundaries[0]==boundaries[1]
 topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);assert not topo['not_two'] and not topo['bad_winding']
 hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f);good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
 prior=json.loads((H/'fine-alternate-geometry.json').read_text());r=dict(result='FINE_COLLAR60_GEOMETRY_PASS' if good else 'FINE_COLLAR60_GEOMETRY_REJECTED',records=records,topology=topo,proper_intersections=hits,nonadjacent_pairs_tested=tested,paired_boundary_edges=len(boundaries[0]),maximum_parent_reconstruction_error_m=prior['maximum_parent_reconstruction_error_m'],conditioning_distance_limit_m=.0005,changed_from_fine_vertices=int(changed.sum()),max_additional_x_m=float(abs(v[:,0]-d['vertices'][:,0]).max()),collar_center_yz=[200.025,2.03],collar_inner_outer_radius_m=[.35,1.5],source59_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Only one1.5m radius waterline neighbourhood blends from fine field to barycentrically interpolated coarse field; all other positions exact to fine-alternate. Topology/YZ/lineage unchanged. Complete finite screen and degeneracy thresholds unchanged; roots/visual pending.')
 write(prefix+'-geometry.json',r);return {k:v for k,v in r.items() if k!='proper_intersections'}|dict(proper_intersection_count=len(hits))

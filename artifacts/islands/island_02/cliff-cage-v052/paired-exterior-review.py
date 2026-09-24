"""Test removal of duplicate internal caps against a welded closed exterior."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v051')
def run():
 source=S/'DriftwoodCove_CliffCage.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve();rows=[];points=[];faces=[];offset=0;boundaries=[]
 closure=runpy.run_path(str(H/'shared-closure.py'))
 for sector in ['04','05']:
  name='SM_Island02_Sector_'+sector;s=np.load(H/('foot-v2-final-'+name+'.npz'));v=s['vertices'];allfaces=s['triangles'];parents=s['source_faces'];keep=parents<int(s['source_cap_start']);f=allfaces[keep];cap=allfaces[~keep];ring=closure['ring'](cap);edgekeys={tuple(sorted((v[a].tobytes(),v[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))};boundaries.append(edgekeys)
  used,inv=np.unique(f,return_inverse=True);points.append(v[used]);faces.append(inv.reshape(-1,3)+offset);offset+=len(used)
  data={k:s[k] for k in s.files};data.update(triangles=f,source_faces=parents[keep],source_barycentric=s['source_barycentric'][keep],common_cap_face_count=np.array(0),shared_boundary_vertex_ids=ring,removed_internal_cap_faces=np.flatnonzero(~keep));np.savez_compressed(H/('exterior-'+name+'.npz'),**data);rows.append(dict(name=name,triangles=len(f),removed_internal_faces=len(cap),shared_boundary_edges=len(ring),positions_unchanged=True))
 assert boundaries[0]==boundaries[1]
 joined=np.concatenate(points);unique,inverse=np.unique(joined,axis=0,return_inverse=True);f=inverse[np.concatenate(faces)];e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);ue,ii,count=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True);winding=np.zeros(len(ue),int);np.add.at(winding,ii,np.where(e[:,0]<e[:,1],1,-1));assert np.all(count==2) and not winding.any(),(int((count!=2).sum()),int((winding!=0).sum()))
 hits,tested=runpy.run_path(str(H/'collision-refine.py'))['screen'](unique,f)
 areas=[]
 for v in [unique,unique*np.array([100,-100,100],np.float32)]:
  p=v[f].astype(float);areas.append(float(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).min()*.5))
 result=dict(result='PAIRED_EXTERIOR52_PASS' if not hits and areas[0]>1e-10 and areas[1]>0 else 'PAIRED_EXTERIOR52_REJECTED',records=rows,welded_vertices=len(unique),triangles=len(f),open_or_nonmanifold_edges=0,bad_winding_edges=0,proper_intersections=hits,nonadjacent_pairs_tested=tested,minimum_source_area_m2=areas[0],minimum_native_area_cm2=areas[1],paired_boundary_exact=True,source51_unchanged=not bpy.data.is_dirty,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),native_accepted=False,scope='Two unchanged exterior position sets with only duplicate internal closure faces removed. Closure and winding proven on their exactly welded union, rather than on each chunk independently. Cross-sector and within-sector finite float64 proper intersections screened; shared-vertex neighbours and coplanar containment excluded. Root, native seam/collision and visual checks remain required.')
 (H/'paired-exterior-review.json').write_text(json.dumps(result,indent=2)+'\n');return result

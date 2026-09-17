"""Non-destructive numerical shape54 study through Blender MCP; leave source53 clean."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
from mathutils import Vector
from mathutils.kdtree import KDTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v053')
def write(p,x):(H/p).write_text(json.dumps(x,indent=2)+'\n')
def run():
 source=S/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256'];assert not (H/'slab-v3-geometry.json').exists();F=runpy.run_path(str(H/'slab-field-v2.py'));smooth=F['smooth'];C=runpy.run_path(str(S/'shared-closure.py'));plants=json.loads((S.with_name('canopy-v026')/'manifest.json').read_text())['placements'];roots=KDTree(len(plants))
 for i,r in enumerate(plants):roots.insert(Vector((r['location_m'][1],r['ground_z_m'],0)),i)
 roots.balance();data=[];ends=[]
 for si,name in enumerate(['SM_Island02_Sector_04','SM_Island02_Sector_05']):
  d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];external=C['masks'](name,d['before_triangles'])[si][d['parent_faces']];ends.extend(v[np.unique(f[external])]);data.append((name,d,external))
 endtree=KDTree(len(ends))
 for i,p in enumerate(ends):endtree.insert(Vector((-float(p[1]),float(p[2]),0)),i)
 endtree.balance();records=[];points=[];faces=[];offset=0;boundaries=[]
 for name,d,external in data:
  v=d['blender_vertices_m'];f=d['triangles'];nv=v.copy();used=np.unique(f);ids=used[(v[used,2]>.02)&(v[used,2]<37)&(-v[used,1]>168)&(-v[used,1]<217)&(v[used,0]<65)];p=v[ids].astype(float);rd=np.array([roots.find(Vector((-a[1],a[2],0)))[2] for a in p]);ed=np.array([endtree.find(Vector((-a[1],a[2],0)))[2] for a in p]);y=-p[:,1];z=p[:,2]
  weight=smooth(2,4,rd)*smooth(0,1.5,ed)*smooth(.02,1.25,z)*(1-smooth(33,37,z))*smooth(168,171,y)*(1-smooth(212,217,y))*(1-smooth(56,65,p[:,0]));oldq=json.loads((H/'previous-field-config.json').read_text());oldtarget=runpy.run_path(str(H/'previous-target.py'))['field'](oldq,p,'fractured');raw=F['target'](q,p)-oldtarget;delta=raw*weight;nv[ids,0]=(p[:,0]+delta).astype(np.float32);assert np.array_equal(nv[:,1:],v[:,1:]) and np.array_equal(nv[nv[:,2]<=0],v[nv[:,2]<=0]) and np.array_equal(nv[np.unique(f[external])],v[np.unique(f[external])]);areas=[]
  for coords in [nv,nv*np.array([100,-100,100],np.float32)]:
   x=coords[f].astype(float);areas.append(np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)*.5)
  ring=d['shared_boundary_vertex_ids'];boundaries.append({tuple(sorted((nv[a].tobytes(),nv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))});np.savez_compressed(H/('slab-v3-'+name+'.npz'),vertices=nv,triangles=f,reference_vertices=v,shared_boundary_vertex_ids=ring,external_faces=external);rec=dict(name=name,triangles=len(f),changed_vertices=int(np.any(nv!=v,axis=1).sum()),maximum_delta_m=float(abs(nv[:,0]-v[:,0]).max()),minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist());records.append(rec);write('study-v3-progress.json',dict(pid=os.getpid(),records=records));uu,inv=np.unique(f,return_inverse=True);points.append(nv[uu]);faces.append(inv.reshape(-1,3)+offset);offset+=len(uu)
 assert boundaries[0]==boundaries[1] and len(boundaries[0])==906
 v,inv=np.unique(np.concatenate(points),axis=0,return_inverse=True);f=inv[np.concatenate(faces)];e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];ue,ei,count=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True);w=np.zeros(len(ue),int);np.add.at(w,ei,np.where(e[:,0]<e[:,1],1,-1));assert np.all(count==2) and not w.any();hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f);good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records);result=dict(result='SLAB54_GEOMETRY_PASS' if good else 'SLAB54_GEOMETRY_REJECTED',source_sha256=q['source_sha256'],records=records,paired_boundary_edges=906,closed_union=True,proper_intersections=hits,nonadjacent_pairs_tested=tested,source53_clean=not bpy.data.is_dirty,native_accepted=False,scope='Combined float64 proper crossings exclude shared-vertex neighbours and coplanar containment; no global nonintersection theorem. Unchanged topology/UV lineage. Root support and actual appearance require next preview.');write('slab-v3-geometry.json',result);return dict(result=result['result'],records=records,proper_intersection_count=len(hits),nonadjacent_pairs_tested=tested)

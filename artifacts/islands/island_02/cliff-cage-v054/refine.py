"""One bounded conforming refinement of intersecting faces; retain paired exterior."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os
from mathutils import Vector
from mathutils.kdtree import KDTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v053');L=H.with_name('cliff-cage-v052')
def write(p,x):(H/p).write_text(json.dumps(x,indent=2)+'\n')
def run(step):
 source=S/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256'];assert 1<=step<=8 and not (H/f'refine{step}-geometry.json').exists();lib=runpy.run_path(str(L/'conforming-oriented.py'));C=runpy.run_path(str(S/'shared-closure.py'));F=runpy.run_path(str(H/'slab-field-v2.py'));oldF=runpy.run_path(str(H/'previous-target.py'));oldq=json.loads((H/'previous-field-config.json').read_text());smooth=F['smooth'];plants=json.loads((S.with_name('canopy-v026')/'manifest.json').read_text())['placements'];roots=KDTree(len(plants))
 for i,r in enumerate(plants):roots.insert(Vector((r['location_m'][1],r['ground_z_m'],0)),i)
 roots.balance();ends=[];rows=[]
 for si,name in enumerate(['SM_Island02_Sector_04','SM_Island02_Sector_05']):
  d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];external=C['masks'](name,d['before_triangles'])[si][d['parent_faces']];ends.extend(v[np.unique(f[external])])
  if step==1:row=dict(name=name,reference=v,faces=f,source_faces=np.arange(len(f)),bary=np.broadcast_to(np.eye(3,dtype=np.float32),(len(f),3,3)).copy(),weight=np.ones(len(v)),vertex_edges=np.empty((0,2),np.int32),source_cap_start=len(f),source_vertex_count=len(v),external_faces=external)
  else:
   prev=np.load(H/f'refine{step-1}-{name}.npz');row=dict(name=name,reference=prev['reference_vertices'],faces=prev['triangles'],source_faces=prev['source_faces'],bary=prev['source_barycentric'],weight=np.ones(len(prev['reference_vertices'])),vertex_edges=prev['vertex_parent_edges'],source_cap_start=len(f),source_vertex_count=len(v),external_faces=external)
  rows.append(row)
 endtree=KDTree(len(ends))
 for i,p in enumerate(ends):endtree.insert(Vector((-float(p[1]),float(p[2]),0)),i)
 endtree.balance()
 def evaluate(points,weight):
  result=points.copy();ids=np.flatnonzero((points[:,2]>.02)&(points[:,2]<37)&(-points[:,1]>168)&(-points[:,1]<217)&(points[:,0]<65));p=points[ids].astype(float);y=-p[:,1];z=p[:,2];rd=np.array([roots.find(Vector((yy,zz,0)))[2] for yy,zz in zip(y,z)]);ed=np.array([endtree.find(Vector((yy,zz,0)))[2] for yy,zz in zip(y,z)]);w=smooth(2,4,rd)*smooth(0,1.5,ed)*smooth(.02,1.25,z)*(1-smooth(33,37,z))*smooth(168,171,y)*(1-smooth(212,217,y))*(1-smooth(56,65,p[:,0]));delta=(F['target'](q,p)-oldF['field'](oldq,p,'fractured'))*w;result[ids,0]=(p[:,0]+delta).astype(np.float32);return result
 previous=json.loads((H/('slab-v3-geometry.json' if step==1 else f'refine{step-1}-geometry.json')).read_text());hits=np.array(previous['proper_intersections']);assert len(hits)>0;offset=0;selections=[]
 for row in rows:
  f=row['faces'];ids=np.unique(hits[(hits>=offset)&(hits<offset+len(f))])-offset;offset+=len(f);edges,inv=lib['edge_table'](f);marked=np.zeros(len(edges),bool);marked[inv[ids].ravel()]=True;protected=np.zeros(len(edges),bool);protected[inv[row['external_faces'][row['source_faces']]].ravel()]=True;length=np.linalg.norm(row['reference'][edges[:,1]].astype(float)-row['reference'][edges[:,0]],axis=1);safe=(length>2e-4)&~protected;marked&=safe;selections.append([edges,inv,marked,safe])
 def synchronize():
  maps=[]
  for row,s in zip(rows,selections):
   counts=np.bincount(s[1].ravel(),minlength=len(s[0]));ids=np.flatnonzero(counts==1);v=row['reference'];maps.append({tuple(sorted((v[a].tobytes(),v[b].tobytes()))):int(j) for j in ids for a,b in [s[0][j]]})
  assert set(maps[0])==set(maps[1]);n=0
  for key in maps[0]:
   a,b=maps[0][key],maps[1][key];on=(selections[0][2][a] or selections[1][2][b]) and selections[0][3][a] and selections[1][3][b];selections[0][2][a]=selections[1][2][b]=on;n+=int(on)
  return dict(boundary_edges=len(maps[0]),boundary_splits=n)
 sync=synchronize();veto=[0,0]
 for round in range(8):
  extra=[lib['precision_veto'](r,s,evaluate) for r,s in zip(rows,selections)];veto=[a+b for a,b in zip(veto,extra)];sync=synchronize()
  if not any(extra):break
 else:raise AssertionError('Paired veto did not converge')
 assert any(s[2].any() for s in selections),'No safe edges remain'
 rows=[lib['split'](r,s[0],s[1],s[2]) for r,s in zip(rows,selections)];records=[];points=[];faces=[];offset=0;boundaries=[]
 for row in rows:
  v=evaluate(row['reference'],row['weight']);f=row['faces'];used=np.zeros(len(v),bool);used[np.unique(f)]=True;v[~used]=row['reference'][~used];ring=C['ring'](f);boundaries.append({tuple(sorted((v[a].tobytes(),v[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))});areas=[]
  for coords in [v,v*np.array([100,-100,100],np.float32)]:
   x=coords[f].astype(float);areas.append(np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)*.5)
  np.savez_compressed(H/f'refine{step}-{row["name"]}.npz',vertices=v,triangles=f,reference_vertices=row['reference'],source_faces=row['source_faces'],source_barycentric=row['bary'],vertex_parent_edges=row['vertex_edges'],shared_boundary_vertex_ids=ring)
  records.append(dict(name=row['name'],triangles=len(f),vertices=len(v),added_vertices=len(row['vertex_edges']),minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist()));uu,inv=np.unique(f,return_inverse=True);points.append(v[uu]);faces.append(inv.reshape(-1,3)+offset);offset+=len(uu)
 assert boundaries[0]==boundaries[1];v,inv=np.unique(np.concatenate(points),axis=0,return_inverse=True);f=inv[np.concatenate(faces)];e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];ue,ei,count=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True);w=np.zeros(len(ue),int);np.add.at(w,ei,np.where(e[:,0]<e[:,1],1,-1));assert np.all(count==2) and not w.any();hits,tested=runpy.run_path(str(L/'collision-refine.py'))['screen'](v,f);good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records);result=dict(result='SLAB54_REFINED_GEOMETRY_PASS' if good else 'SLAB54_REFINED_GEOMETRY_REJECTED',step=step,source_sha256=q['source_sha256'],records=records,paired_boundary_edges=len(boundaries[0]),shared_splits=sync,precision_vetoed=veto,closed_union=True,proper_intersections=hits,nonadjacent_pairs_tested=tested,source53_clean=not bpy.data.is_dirty,native_accepted=False,scope='Same additive target, conforming geometry refinement, exact parent barycentric lineage. Combined proper crossings exclude shared-vertex neighbours and coplanar containment; not a global theorem.');write(f'refine{step}-geometry.json',result);return dict(result=result['result'],records=records,proper_intersection_count=len(hits),shared_splits=sync,precision_vetoed=veto)

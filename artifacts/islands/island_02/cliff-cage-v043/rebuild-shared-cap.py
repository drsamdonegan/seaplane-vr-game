"""Retriangulate the changed shared perimeter in its actual X/Z projection."""
from pathlib import Path
import numpy as np,runpy,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent
def run(rows,q,report_dir=None):
 output=H if report_dir is None else Path(report_dir)
 closure=runpy.run_path(str(H/'shared-closure.py'));lib=runpy.run_path(str(H.with_name('cliff-closure-v001')/'author.py'))
 master=rows[0][0];mv=master['blender_vertices_m'];mf=master['triangles'];n=int(master['common_cap_face_count']);boundary=closure['ring'](mf[-n:]);poly=mv[boundary][:,[0,2]].astype(float)
 if np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))<0:boundary=boundary[::-1];poly=poly[::-1]
 offset=poly.mean(0);step=1.0;xx,zz=np.meshgrid(np.arange(np.ceil(poly[:,0].min()),poly[:,0].max(),step),np.arange(np.ceil(poly[:,1].min()),poly[:,1].max(),step));points=np.c_[xx.ravel(),zz.ravel()];points=points[lib['inside'](points,poly)];distance=np.full(len(points),np.inf)
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  ab=b-a;t=np.clip(((points-a)*ab).sum(1)/(ab@ab),0,1);distance=np.minimum(distance,np.linalg.norm(points-a-t[:,None]*ab,axis=1))
 points=points[distance>.12];coords=np.r_[poly,points]
 cv,ce,cf,ancestry,_,regions=delaunay_2d_cdt([Vector(p-offset) for p in coords],[],[list(range(len(poly)))],0,1e-9,True)
 assert len(cv)==len(coords) and all(len(a)==1 for a in ancestry),'Shared projection merged or crossed input vertices'
 mapping=np.array([a[0] for a in ancestry]);tri=mapping[np.array([f for f,ids in zip(cf,regions) if 0 in ids],np.int32)];assert set(np.unique(tri))==set(range(len(coords)))
 tri,cap_flips=runpy.run_path(str(H/'improve-cap-triangles.py'))['run'](coords,tri,len(poly))
 initial=np.c_[coords[:,0],np.full(len(coords),float(mv[boundary,1].mean())),coords[:,1]];initial[:len(poly)]=mv[boundary]
 solved,solver=lib['harmonic'](coords,tri,initial,len(poly),1e-7);solved[:,[0,2]]=coords
 # At the inner wall, run a short collar along the actual shared-sector plane
 # before easing into the interior. An unconstrained harmonic Y fill leaned
 # toward Sector05 too quickly and cut across its projecting rock shoulders.
 # Determine that plane from the innermost perimeter crossing at each height.
 collar=[]
 for i in range(len(poly),len(coords)):
  x,z=coords[i];hits=[]
  for j,(a,b) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
   if a[1]==b[1] or not min(a[1],b[1])<=z<=max(a[1],b[1]):continue
   t=(z-a[1])/(b[1]-a[1]);xx=a[0]+t*(b[0]-a[0]);yy=float(mv[boundary[j],1])*(1-t)+float(mv[boundary[(j+1)%len(poly)],1])*t;hits.append((xx,yy))
  assert hits
  inner_x,inner_y=min(hits);u=np.clip((x-inner_x-1.5)/3.5,0,1);w=u*u*(3-2*u)
  support=q['cap_rebuild42'];low=np.clip((z-support['z_support'][0])/support['z_fade'],0,1);high=np.clip((support['z_support'][1]-z)/support['z_fade'],0,1);activation=low*low*(3-2*low)*high*high*(3-2*high)
  solved[i,1]+=activation*(1-w)*(inner_y-solved[i,1]);collar.append(float(w))
 solved[:len(poly)]=mv[boundary];positions=solved.astype(np.float32)
 paired=[];records=[];key_to_local={mv[i].tobytes():j for j,i in enumerate(boundary)}
 for k,(d,smooth,r) in enumerate(rows):
  v=d['blender_vertices_m'];f=d['triangles'];oldcount=int(d['common_cap_face_count']);oldcap=f[-oldcount:];ob=closure['ring'](oldcap);by_key={v[i].tobytes():int(i) for i in ob};assert set(by_key)==set(key_to_local)
  ids=np.r_[[by_key[mv[i].tobytes()] for i in boundary],np.arange(len(v),len(v)+len(points))];nf=ids[tri];nv=np.r_[v,positions[len(poly):]]
  oldnormal=np.cross(v[oldcap[:,1]]-v[oldcap[:,0]],v[oldcap[:,2]]-v[oldcap[:,0]]).sum(0);newnormal=np.cross(nv[nf[:,1]]-nv[nf[:,0]],nv[nf[:,2]]-nv[nf[:,0]]).sum(0)
  tex=coords[tri]/8
  if oldnormal@newnormal<0:nf=nf[:,[0,2,1]];tex=tex[:,[0,2,1]]
  keep=len(f)-oldcount;d['triangles']=np.r_[f[:keep],nf];d['blender_vertices_m']=nv;d['uv']=np.r_[d['uv'][:keep],tex.astype(np.float32)];d['roles']=np.r_[d['roles'][:keep],np.full(len(nf),d['roles'][-1],np.int32)];d['parent_faces']=np.r_[d['parent_faces'][:keep],np.full(len(nf),d['parent_faces'][-1],np.int32)]
  for key in ('before_vertices','stable_chart','parent29_surface_vertices'):
   if key in d:d[key]=np.r_[d[key],positions[len(poly):]]
  d['top_values']=np.r_[d['top_values'],np.full(len(points),d['top_values'].max(),dtype=d['top_values'].dtype)]
  d['common_cap_vertex_ids']=ids;d['common_cap_face_count']=np.array(len(nf));d['cap_boundary_count']=np.array(len(poly));d['cap_rebuild42_new_vertices']=np.arange(len(v),len(nv));d['cap_rebuild42_old_vertex_count']=np.array(len(v))
  ns=np.r_[smooth[:keep],np.zeros(len(nf),bool)];paired.append({tuple(sorted(nv[j].tobytes() for j in t)) for t in nf})
  xyz=nv[d['triangles']].astype(float);area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2
  bad=np.flatnonzero(area<=1e-10);diagnostic=dict(name=r['name'],minimum_area_m2=float(area.min()),bad_faces=[dict(face=int(i),vertices=d['triangles'][i].tolist(),positions=xyz[i].tolist(),area=float(area[i]),is_rebuilt_cap=bool(i>=keep),parent38_face=int(d['refinement42_face_source_faces'][i]) if i<keep else None) for i in bad]);(output/(r['name']+'-area-diagnostic.json')).write_text(json.dumps(diagnostic,indent=2)+'\n');assert not len(bad),diagnostic
  r.pop('yz_topology_uv_exact38',None)
  r.update(existing_yz_exact38=True,external_caps_exact38=True,shared_cap_retriangulated=True,vertices=len(nv),triangles=len(d['triangles']),added_vertices=len(points),added_triangles=len(nf)-oldcount,volume_m3=float(np.einsum('ij,ij->i',xyz[:,0],np.cross(xyz[:,1],xyz[:,2])).sum()/6),minimum_triangle_area_m2=float(area.min()))
  rows[k]=(d,ns,r);records.append(dict(name=r['name'],old_cap_faces=oldcount,new_cap_faces=len(nf),boundary_vertices=len(poly),new_interior_vertices=len(points),actual_xz_projection=True,cap_interior_diagonal_flips=cap_flips))
 assert paired[0]==paired[1]
 proof=dict(result='SHARED_CAP_RETRIANGULATED_IN_CHANGED_PROJECTION',records=records,solver=solver,inner_collar_width_m=1.5,collar_ease_m=3.5,collar_height_support_m=q['cap_rebuild42']['z_support'],collar_height_fade_m=q['cap_rebuild42']['z_fade'],exact_matching_faces=len(paired[0]),boundary_exact=True,note='The prior cap triangulation crossed a newly concave perimeter after deformation. Re-triangulate actual changed outline and extend its local sector plane into a short collar before harmonic interior fill. Collar is confined to the changed height range, preserving the unmodified base/top cap shape. Exact X/Z projection retained. Wall faces are unchanged by this cap operation; earlier42 edge refinement is recorded separately.')
 (output/'shared-cap-rebuild.json').write_text(json.dumps(proof,indent=2)+'\n');return rows,proof

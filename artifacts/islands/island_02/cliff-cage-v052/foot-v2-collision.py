"""Refine the actual intersecting triangles under the same continuous spatial map."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v051')
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')
def screen(v,f):
 xyz=v[f].astype(float);tree=BVHTree.FromPolygons([Vector(x) for x in v],f.tolist(),all_triangles=True);hits=[];tested=0
 def crosses(i,j):
  a,b=xyz[i],xyz[j];e1,e2=b[1]-b[0],b[2]-b[0]
  for k in range(3):
   start=a[k];direction=a[(k+1)%3]-start;h=np.cross(direction,e2);det=e1@h
   if abs(det)<1e-16:continue
   s=start-b[0];u=(s@h)/det;q=np.cross(s,e1);w=(direction@q)/det;t=(e2@q)/det
   if 1e-5<t<1-1e-5 and min(u,w,1-u-w)>1e-8:return True
  return False
 for i,j in tree.overlap(tree):
  if i>=j or any(x in f[j] for x in f[i]):continue
  tested+=1
  if crosses(i,j) or crosses(j,i):hits.append([i,j])
 return hits,tested
def run():
 source=S/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'foot-config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve();assert hashlib.sha256(source.read_bytes()).hexdigest()==q['immediate_parent_sha256']
 lib=runpy.run_path(str(H/'conforming-oriented.py'));field=runpy.run_path(str(H/'foot-field.py'));fq=json.loads(json.dumps(q));fq['support']['y'][1]=q['warp50']['y_high'];fq['support']['z']=[q['warp50']['z_low'],q['warp50']['z_high']];fq['support']['lower_z_fade']=1.25
 for key in ['runout_wavelength_m','runout_limits','fracture_depth_scale']:fq['profile46'][key]=q['profile52'][key]
 plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];roots=KDTree(len(plants))
 for i,r in enumerate(plants):roots.insert(Vector((r['location_m'][1],r['ground_z_m'],0)),i)
 roots.balance();rows=[];evaluators=[];history=[]
 for sector in ['04','05']:
  name='SM_Island02_Sector_'+sector;s=np.load(H/('foot-v2-'+name+'.npz'));d=np.load(S/(name+'.npz'));ends=np.unique(d['triangles'][s['source_external_faces']]);et=KDTree(len(ends))
  for i,j in enumerate(ends):et.insert(Vector((-float(d['blender_vertices_m'][j,1]),float(d['blender_vertices_m'][j,2]),0)),i)
  et.balance()
  def make_evaluator(endtree):
   def evaluate(points,weight):
    result=points.copy();ids=np.flatnonzero((weight>0)&(points[:,2]>.02)&(points[:,2]<35)&(-points[:,1]>167)&(-points[:,1]<217)&(points[:,0]<65));p=points[ids].astype(float);rd=np.array([roots.find(Vector((-x[1],x[2],0)))[2] for x in p]);ed=np.array([endtree.find(Vector((-x[1],x[2],0)))[2] for x in p]);protect=field['smooth'](2,4,rd)*field['smooth'](0,1.5,ed)*field['smooth'](.02,.7,p[:,2]);raw=field['field'](fq,p,'fractured');bound=q['profile52']['maximum_additional_displacement_m'];result[ids,0]=(p[:,0]+bound*np.tanh(raw/bound)*q['profile52']['strength']*protect*weight[ids]).astype(np.float32);return result
   return evaluate
  evaluators.append(make_evaluator(et));rows.append(dict(name=name,reference=s['reference_vertices'],faces=s['triangles'],bary=s['source_barycentric'],source_faces=s['source_faces'],weight=s['deformation_weight'],vertex_edges=s['vertex_parent_edges'],source_cap_start=int(s['source_cap_start']),source_vertex_count=int(s['source_vertex_count']),external_faces=s['source_external_faces'],source_wall_faces=s['source_wall_faces']))
 try:
  for iteration in range(11):
   values=[e(r['reference'],r['weight']) for r,e in zip(rows,evaluators)];screens=[screen(v,r['faces']) for v,r in zip(values,rows)];entry=dict(iteration=iteration,records=[dict(name=r['name'],triangles=len(r['faces']),vertices=len(r['reference']),crossings=len(s[0]),pairs=s[0],tested=s[1]) for r,s in zip(rows,screens)]);history.append(entry);write('foot-v2-collision-progress.json',dict(pid=os.getpid(),history=history))
   if not any(s[0] for s in screens) or iteration==10:break
   selections=[]
   for row,(hits,tested) in zip(rows,screens):
    edges,inv=lib['edge_table'](row['faces']);marked=np.zeros(len(edges),bool)
    if hits:marked[inv[np.unique(hits)].ravel()]=True
    protected=np.zeros(len(edges),bool);protected[inv[row['external_faces'][row['source_faces']]].ravel()]=True;length=np.linalg.norm(row['reference'][edges[:,1]].astype(float)-row['reference'][edges[:,0]],axis=1);safe=(length>1e-4)&~protected;marked&=safe;selections.append([edges,inv,marked,safe])
   lib['synchronize'](rows,selections)
   for check in range(12):
    veto=[lib['precision_veto'](r,s,e) for r,s,e in zip(rows,selections,evaluators)];lib['synchronize'](rows,selections)
    if not any(veto):break
   else:raise AssertionError('Paired precision veto failed')
   if not any(s[2].any() for s in selections):
    entry['termination_reason']='No orientation-preserving refinement remains at current float32 precision';break
   rows=[lib['split'](r,s[0],s[1],s[2]) for r,s in zip(rows,selections)]
  records=[];capkeys=[]
  for row,v,(hits,tested) in zip(rows,values,screens):
   f=row['faces'];used=np.zeros(len(v),bool);used[np.unique(f)]=True;v[~used]=row['reference'][~used];cap=f[row['source_faces']>=row['source_cap_start']];capkeys.append({tuple(sorted(v[j].tobytes() for j in t)) for t in cap});edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);ue,inv,counts=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True);winding=np.zeros(len(ue),int);np.add.at(winding,inv,np.where(edges[:,0]<edges[:,1],1,-1));assert np.all(counts==2) and not winding.any()
   areas=[]
   for coords in [v,(v*np.array([100,-100,100],np.float32))]:
    p=coords[f].astype(float);areas.append(float(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).min()*.5))
   np.savez_compressed(H/('foot-v2-final-'+row['name']+'.npz'),vertices=v,reference_vertices=row['reference'],triangles=f,source_faces=row['source_faces'],source_barycentric=row['bary'],vertex_parent_edges=row['vertex_edges'],source_vertex_count=row['source_vertex_count'],source_cap_start=row['source_cap_start'],common_cap_face_count=len(cap),source_wall_faces=row['source_wall_faces'],source_external_faces=row['external_faces'],deformation_weight=row['weight'])
   records.append(dict(name=row['name'],vertices=len(v),triangles=len(f),common_cap_faces=len(cap),proper_intersections=hits,nonadjacent_pairs_tested=tested,minimum_source_area_m2=areas[0],minimum_native_area_cm2=areas[1],changed_vertices=int(np.any(v!=row['reference'],axis=1).sum()),unused_vertices_preserved=True))
  assert capkeys[0]==capkeys[1]
  good=all(not x['proper_intersections'] and x['minimum_source_area_m2']>1e-10 and x['minimum_native_area_cm2']>0 for x in records);report=dict(result='ADAPTIVE52_COLLISION_REFINEMENT_PASS' if good else 'ADAPTIVE52_COLLISION_REFINEMENT_REJECTED',records=records,history=history,paired_cap_exact=True,source51_unchanged=not bpy.data.is_dirty,native_accepted=False,scope='Float64 within-mesh proper edge/triangle screen; excludes shared-vertex neighbours and coplanar containment. All source faces screened. Not a global proof.');write('foot-v2-collision-geometry.json',report);return {k:v for k,v in report.items() if k!='history'}
 except Exception:write('foot-v2-collision-failure.json',dict(error=traceback.format_exc(),history=history));raise

"""Read-only narrower support study from the exact refined backing; no scene edits."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038');C=Path('C:/Users/User/Desktop/seaplane-vr-game/gates/mcp/aaa03-cliff-cage-source-28/repair-study')
def run():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(H/'DriftwoodCove_CliffCage.blend').resolve();C.mkdir(exist_ok=False);q=json.loads((H/'config.json').read_text());q['support']['y'][1]=209;q['support']['z']=[9,34];q['cap_rebuild42']['z_support']=[5,35];(C/'config.json').write_text(json.dumps(q,indent=2)+'\n');field=runpy.run_path(str(H/'surface-field.py'))['field'];rows=[]
 for sector in ('04','05'):
  name='SM_Island02_Sector_'+sector
  with np.load(H/(name+'.npz')) as pack:d={k:pack[k].copy() for k in pack.files}
  a=np.load(S/(name+'.npz'));oldcap=int(a['common_cap_face_count']);cap=int(d['common_cap_face_count']);back=d['refinement42_backing_vertices'];nv=len(back);v=back.astype(float);delta=field(q,v,'weathered');allowed=np.zeros(nv,bool);allowed[d['refinement42_allowed_vertices']]=True;delta[~allowed]=0;v[:,0]+=delta;d['blender_vertices_m']=v.astype(np.float32);d['triangles']=np.r_[d['triangles'][:-cap],a['triangles'][-oldcap:]]
  for key in ('uv','roles','parent_faces'):d[key]=np.r_[d[key][:-cap],a[key][-oldcap:]]
  for key in ('before_vertices','stable_chart','parent29_surface_vertices','top_values'):
   if key in d:d[key]=d[key][:nv]
  d['common_cap_face_count']=np.array(oldcap);smooth=np.array([f.use_smooth for f in bpy.data.objects[name].data.polygons]);smooth=np.r_[smooth[:-cap],np.zeros(oldcap,bool)];rows.append((d,smooth,dict(name=name)))
 rows,cap=runpy.run_path(str(H/'rebuild-shared-cap.py'))['run'](rows,q,C);trees={};records=[]
 for d,smooth,r in rows:
  name=r['name'];v=d['blender_vertices_m'];f=d['triangles'];vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);trees[name]=tree;changed=np.any(v!=d['before_vertices'],axis=1);outside=~np.any(changed[f],axis=1);outside[-int(d['common_cap_face_count']):]=False;hits=[];tested=0
  def crosses(i,j):
   tri=[vec[int(k)] for k in f[j]]
   for k in range(3):
    start=vec[int(f[i,k])];direction=vec[int(f[i,(k+1)%3])]-start
    if direction.length_squared<1e-16:continue
    p=intersect_ray_tri(*tri,direction,start,True)
    if p is not None and 1e-5<(p-start).dot(direction)/direction.length_squared<1-1e-5:return True
   return False
  for i,j in tree.overlap(tree):
   if i>=j or (outside[i] and outside[j]) or any(k in f[j] for k in f[i]):continue
   tested+=1
   if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
  records.append(dict(name=name,nonadjacent_pairs_tested=tested,proper_intersections=hits))
 for o in bpy.data.objects:
  if o.name.startswith('SM_Island02_') and o.name not in trees:trees[o.name]=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
 def ground(x,y):
  hits=[]
  for name,tree in trees.items():
   p,n,f,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
   if p is not None:hits.append((p.z,n.z,name))
  return max(hits) if hits else None
 cp=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution'];roots=[]
 for row in json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements']:
  x,y,z=row['location_m'];hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))];relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None;good=bool(hit and all(feet) and hit[0]>=cp['minimum_height_m'] and hit[1]>=cp['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=cp['maximum_root_relief_m']);roots.append(dict(id=row['id'],hit=hit,relief=relief,passed=good))
 assert not bpy.data.is_dirty
 out=dict(result='NARROW_SUPPORT_READ_ONLY_STUDY',saved42_sha256=hashlib.sha256((H/'DriftwoodCove_CliffCage.blend').read_bytes()).hexdigest(),scene_unchanged=True,config=str(C/'config.json'),records=records,failed_roots=[r for r in roots if not r['passed']],roots_count=len(roots),qualified=False,note='Focused root/intersection screen only; no new saved mesh, normal, export, visual or native acceptance.');(C/'result.json').write_text(json.dumps(out,indent=2)+'\n');return dict(result=out['result'],crossings={r['name']:len(r['proper_intersections']) for r in records},failed_roots=out['failed_roots'],scene_unchanged=True)

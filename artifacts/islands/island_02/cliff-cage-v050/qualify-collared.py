"""Temporary bounded50 actual-surface checks; restores the untouched49 source."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,traceback,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent;S=H.with_name('cliff-cage-v049');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def run():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
 result=dict(result='COLLARED50_CHECKS_RUNNING',pid=os.getpid(),records=[],roots=[])
 try:
  for sector in ['04','05']:
   name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));s=np.load(H/('collared-'+name+'.npz'));v=s['vertices'];f=s['triangles'];old=d['blender_vertices_m'];assert np.array_equal(f,d['triangles']) and abs(v-old).max()<=1.25
   displacement=np.linalg.norm(v-d['before_vertices'],axis=1);assert displacement.max()<=4.5
   mesh=bpy.data.objects[name].data.copy();mesh.vertices.foreach_set('co',v.ravel());mesh.update();bpy.data.objects[name].data=mesh
   xyz=v[f].astype(float);area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5;assert area.min()>1e-10
   cm=(v*np.array([100,-100,100],np.float32)).astype(float);na=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)*.5;assert na.min()>0
   changed=np.any(v!=old,axis=1);outside=~np.any(changed[f],axis=1);outside[-int(d['common_cap_face_count']):]=False
   vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
   def crosses(i,j):
    tri=[vec[int(x)] for x in f[j]]
    for k in range(3):
     start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
     if direction.length_squared<1e-16:continue
     p=intersect_ray_tri(*tri,direction,start,True)
     if p is not None and 1e-5<(p-start).dot(direction)/direction.length_squared<1-1e-5:return True
    return False
   for i,j in pairs:
    if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
    tested+=1
    if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
   result['records'].append(dict(name=name,maximum_reference_displacement_m=float(displacement.max()),minimum_source_area_m2=float(area.min()),minimum_native_area_cm2=float(na.min()),nonadjacent_pairs_tested=tested,proper_intersections=hits))
  bpy.context.view_layer.update();trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
  def ground(x,y):
   hits=[]
   for name,tree in trees:
    p,n,f,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
    if p is not None:hits.append((p.z,n.z,name))
   return max(hits) if hits else None
  plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text());cp=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution']
  for row in plants['placements']:
   o=bpy.data.objects['Island02_Tree_%04d'%row['id']];loc=np.array(o.location)*[1,-1,1];assert np.max(abs(loc-row['location_m']))<.0001;x,y,z=loc;hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))];relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None;good=bool(hit and all(feet) and hit[0]>=cp['minimum_height_m'] and hit[1]>=cp['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=cp['maximum_root_relief_m']);result['roots'].append(dict(id=row['id'],hit=hit,root_relief_m=relief,passed=good))
  result['failed_roots']=[r for r in result['roots'] if not r['passed']];result['root_count']=len(result['roots']);result['proper_intersections']=sum(len(r['proper_intersections']) for r in result['records']);result['result']='COLLARED50_SOURCE_STUDY_PASS' if len(result['roots'])==822 and not result['failed_roots'] and not result['proper_intersections'] else 'COLLARED50_SOURCE_STUDY_REJECTED';result['scope']='Finite nonadjacent within-mesh edge/triangle screen; shared-vertex neighbours and coplanar containment excluded. Not a global nonintersection proof. Actual822 ground/footprint rays use preserved canopy criteria.'
 except Exception:result['result']='COLLARED50_SOURCE_STUDY_ERROR';result['error']=traceback.format_exc();raise
 finally:
  bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);result['source49_restored_clean']=not bpy.data.is_dirty;result['source_sha256']=hashlib.sha256(SOURCE.read_bytes()).hexdigest();(H/'collared-source-review.json').write_text(json.dumps(result,indent=2)+'\n')
 return {k:v for k,v in result.items() if k!='roots'}

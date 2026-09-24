"""Finite-crossing, shared-boundary and exact outside checks on the actual hero source."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/hero-wall-v005'
def run():
 source=OUT/'DriftwoodCove_HeroWall.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
 baseline=np.load('D:/SeaplaneVR-Authoring/new-island/aaa03-hero-wall-source-1/canonical-arrays.npz');v3=np.load(ROOT/'artifacts/islands/island_02/hero-wall-v003/hero-surfaces.npz');records=[];all_old={};shared=[];surface={}
 for o in sorted(bpy.data.objects,key=lambda x:x.name):
  if not o.name.startswith('SM_Island02_'):continue
  v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);f=np.array([tuple(x.vertices) for x in o.data.polygons],np.int32);ov=baseline[o.name+'_v'].astype(np.float32);of=baseline[o.name+'_f']
  changed=np.any(v!=ov,axis=1);known=o.name in ['SM_Island02_Sector_07','SM_Island02_Sector_08']
  if known:
   assert np.array_equal(v,v3[o.name+'_vertices_m'])
   def noncaps(tris):
    xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);cap=np.zeros(len(tris),bool)
    for col in [0,144]:cap|=np.all((abs(theta-theta[col*232])<1e-6)[tris],axis=1)
    assert int(cap.sum())==464
    return np.sort(tris[~cap],axis=1)
   assert np.array_equal(noncaps(f),noncaps(of)), 'Non-cap topology changed'
  else:assert np.array_equal(f,of)
  if not known:assert not changed.any()
  for old,new in zip(ov,v):
   key=old.tobytes()
   if key in all_old:
    assert all_old[key]==new.tobytes(),('Mismatched common position',o.name);shared.append(key.hex())
   all_old[key]=new.tobytes()
  if not known:continue
  area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5;assert (area>1e-10).all()
  outside=~np.any(changed[f],axis=1);vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
  def crosses(i,j):
   tri=[vec[int(x)] for x in f[j]]
   for k in range(3):
    start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
    if direction.length_squared<1e-16:continue
    point=intersect_ray_tri(*tri,direction,start,True)
    if point is not None and 1e-5<(point-start).dot(direction)/direction.length_squared<1-1e-5:return True
   return False
  for i,j in pairs:
   if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
   tested+=1
   if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
  records.append({'name':o.name,'vertices':len(v),'triangles':len(f),'changed_vertices':int(changed.sum()),'original_triangles_outside_changed_region':int(outside.sum()),'zero_area_triangles':int((area<=1e-10).sum()),'bvh_pairs':len(pairs),'nonadjacent_pairs_tested':tested,'proper_intersections':hits})
  surface[o.name+'_vertices_m']=v;surface[o.name+'_triangles']=f
 report={'result':'HERO_SOURCE_GEOMETRY_REVIEW','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'records':records,'all18_mesh_inventory_and_other16_geometry_exact':True,'shared_position_comparisons':len(shared),'shared_positions_exact':True,'scope':'Finite crossings within each changed closed sector; shared-vertex neighbours and coplanar containment excluded. No complete intersection theorem.'}
 np.savez_compressed(OUT/'hero-surfaces.npz',**surface);(OUT/'geometry-review.json').write_text(json.dumps(report,indent=2)+chr(10));assert not any(r['proper_intersections'] for r in records)
 return report

"""Measure prop support against the proposed surface before editing any object."""
from pathlib import Path
import bpy,numpy as np,json,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];p=np.load(H/'proposal.npz');new=p['vertices'];changed=p['affected_faces'];terrain=bpy.data.objects['SM_Island02_Continuous69']
 trees=[BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get()),BVHTree.FromPolygons(new.tolist(),p['faces'].tolist(),all_triangles=True)]
 bounds=new[p['faces'][changed]].reshape(-1,3);lo=bounds.min(0);hi=bounds.max(0);rows=[];support=[];point_count=0
 def pair(point):
  hits=[]
  for tree in trees:
   co,n,i,dist=tree.ray_cast(Vector((point.x,point.y,max(point.z+1,4))),Vector((0,0,-1)),35);hits.append(co.z if co else None)
  assert None not in hits,(list(point),hits)
  return hits
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH' or obj==terrain:continue
  center=obj.matrix_world.translation
  if not (lo[0]-2<center.x<hi[0]+2 and lo[1]-2<center.y<hi[1]+2 and center.z<hi[2]+2):continue
  stone=obj.name.startswith(('Island02_BeachScatter_','Island02_ReefShelf_'))
  if stone:
   points=[obj.matrix_world@vert.co for vert in obj.data.vertices];rel=[[],[]];deltas=[]
   for point in points:
    a,b=pair(point);rel[0].append(point.z-a);rel[1].append(point.z-b);deltas.append(b-a)
   point_count+=len(points);delta=max(abs(x) for x in deltas)
   shift=max(rel[0])-max(rel[1]) if delta>1e-6 else 0
   assert abs(shift)<=delta+1e-5
   if shift:assert min(rel[1])+shift<0, obj.name
   rows.append(dict(name=obj.name,kind='reef' if obj.name.startswith('Island02_ReefShelf_') else 'beach',shift_z_m=shift,old_signed_surface_range_m=[min(rel[0]),max(rel[0])],new_signed_surface_range_m=[min(rel[1])+shift,max(rel[1])+shift],maximum_support_change_m=delta,highest_vertex_after_m=max(x.z for x in points)+shift,old_position=list(obj.location),quaternion=list(obj.rotation_quaternion),scale=list(obj.scale),vertices=len(points)))
  else:
   a,b=pair(center);support.append(dict(name=obj.name,old_position=list(obj.location),old_support_z_m=a,new_support_z_m=b,delta_z_m=b-a))
 assert not bpy.data.is_dirty
 (H/'stone-contact-proposal.json').write_text(json.dumps(rows,indent=2)+'\n');(H/'other-prop-support.json').write_text(json.dumps(support,indent=2)+'\n')
 r=dict(result='SHORELINE_CONTACT_PROPOSAL_MEASURED',pid=os.getpid(),stone_objects_checked=len(rows),stone_vertices_checked=point_count,moved_stones=sum(abs(x['shift_z_m'])>1e-6 for x in rows),maximum_stone_shift_m=max(abs(x['shift_z_m']) for x in rows),maximum_other_prop_support_delta_m=max([abs(x['delta_z_m']) for x in support] or [0]),other_props_with_changed_support=[x for x in support if abs(x['delta_z_m'])>1e-6],source_unmodified=not bpy.data.is_dirty)
 (H/'contact-review.json').write_text(json.dumps(r,indent=2)+'\n');return r

from pathlib import Path
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 assert not bpy.data.is_dirty
 def tree(key,kind):
  d=np.load(H/(key+'-'+kind+'.npz'));return BVHTree.FromPolygons(d['vertices'].tolist(),d['triangles'].tolist(),all_triangles=True)
 old=[tree(k,'source') for k in ['Beach02A','Pier02B']];new=[tree(k,'geometry') for k in ['Beach02A','Pier02B']];ob=tree('Backing','source');nb=tree('Backing','geometry');rows=[]
 for a in np.radians(np.arange(-8,90,1.7)):
  direction=Vector((math.cos(a),math.sin(a),0))
  for z in np.arange(3,48,1.4):
   p=Vector((0,52.5,float(z)))
   def ray(t):return t.ray_cast(p,direction,220)[3]
   ro=[v for v in map(ray,old) if v is not None];rn=[v for v in map(ray,new) if v is not None];bo=ray(ob);bn=ray(nb)
   if not ro or not rn or bo is None or bn is None:continue
   eo=min(ro)-bo;en=min(rn)-bn;rows.append(dict(angle=math.degrees(a),z=z,old_protrusion_m=eo,new_protrusion_m=en,added_protrusion_m=en-eo))
 bad=[r for r in rows if r['new_protrusion_m']>.04 and r['added_protrusion_m']>.04]
 result=dict(result='SHARED_BACKING_COMPARISON',rays=len(rows),new_penetrations_over_4cm=bad,maximum_added_protrusion_m=max(r['added_protrusion_m'] for r in rows),maximum_new_protrusion_m=max(r['new_protrusion_m'] for r in rows),source_clean=not bpy.data.is_dirty)
 (H/'backing-comparison.json').write_text(json.dumps(result,indent=2));return result

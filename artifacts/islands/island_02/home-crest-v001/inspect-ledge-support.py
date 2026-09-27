"""Read-only attachment diagnosis for two offset ledge plants."""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 assert not bpy.data.is_dirty;rows=json.loads((H/'root-adjustments.json').read_text())['unmatched'];out=[]
 for key in ['Pier','East','Plateau']:
  d=np.load(H/(key+'-source.npz'));v=d['vertices'];f=d['triangles'];tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  for row in rows:
   p=Vector(row['position_m']);q,n,face,dist=tree.find_nearest(p);out.append(dict(label=row['label'],index=row['index'],key=key,distance=dist,support=list(q),normal=list(n),face=face))
 (H/'ledge-support-inspection.json').write_text(json.dumps(out,indent=2));return dict(result='LEDGE_SUPPORTS_INSPECTED',rows=out)

from pathlib import Path
import bpy,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def main():
 d=np.load(H/'upper-band-plan05.npz');v=d['vertices'];f=d['triangles'];tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);out=[]
 for a in [-.6,-.2,0,.2,.6,1.2]:
  axis=Vector((math.cos(a),math.sin(a),0));rows=[]
  for z in np.arange(22,63,1):
   p,n,face,dist=tree.ray_cast(Vector((axis.x*600,195.25+axis.y*600,z)),-axis,600)
   if p:rows.append([int(z),round(600-dist,2),round(n.z,2)])
  out.append(dict(angle=a,profile=rows))
 (H/'radial-profiles.json').write_text(json.dumps(out,indent=2));return out

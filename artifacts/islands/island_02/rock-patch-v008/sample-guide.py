"""Read the retained wall and repaired scan in a shared cylindrical chart."""
from pathlib import Path
import bpy, numpy as np, math, hashlib, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rock-patch-v008'
TARGET='SM_Island02_Sector_08'
def run():
 assert not bpy.data.is_dirty
 paths=[('canonical',ROOT/'artifacts/islands/island_02/canopy-v018/DriftwoodCove_Canopy.blend','e06793dc2d783242582ccec896a9ac065e64e4fceed8f047aa4bcd3df6d61b75'),('stitched',ROOT/'artifacts/islands/island_02/rock-patch-v007/DriftwoodCove_RockPatch.blend','c954cd1be2db2fa4d9d71b97dc493952387dde1f39cbf2c5f718c973c51cdf33')]
 u=np.arange(-14,14.001,.1);z=np.arange(8,41.001,.1);result={}
 arrays={'u_m':u,'z_m':z}
 for name,path,digest in paths:
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
  bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
  assert len(bpy.data.objects)==840
  obj=bpy.data.objects[TARGET];tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get());field=np.full((len(z),len(u)),np.nan)
  for j,x in enumerate(u):
   a=math.radians(99.875)+x/84.82524568018049;direction=Vector((math.cos(a),-math.sin(a),0))
   for k,height in enumerate(z):
    start=Vector((0,-161.16,height))+55*direction;hit=tree.ray_cast(start,direction,100)
    if hit[0] is not None:field[k,j]=55+hit[3]
  arrays[name+'_radius_m']=field
  result[name]={'source_sha256':digest,'vertices':len(obj.data.vertices),'triangles':len(obj.data.polygons),'misses':int(np.isnan(field).sum()),'radial_range_m':[float(np.nanmin(field)),float(np.nanmax(field))]}
 np.savez_compressed(OUT/'wall-guide.npz',**arrays)
 (OUT/'guide-review.json').write_text(json.dumps(result,indent=2)+'\n')
 return result

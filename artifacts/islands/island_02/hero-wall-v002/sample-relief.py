from pathlib import Path
import numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/hero-wall-v002'
def run():
 p=ROOT/'artifacts/islands/island_02/rock-patch-v001/donor-repaired.npz';assert hashlib.sha256(p.read_bytes()).hexdigest()=='bb326846ca2894d79ee60d3e9df41fb0a0877c2659f4676dfece8cec510f84fd'
 a=np.load(p);v=a['vertices']@a['rotation'].T;tree=BVHTree.FromPolygons([Vector(x) for x in v],a['triangles'].tolist(),all_triangles=True)
 u=np.linspace(-1.6,1.2,193);z=np.linspace(1.2,4.8,257);field=np.full((len(z),len(u)),np.nan)
 for j,x in enumerate(u):
  for k,h in enumerate(z):
   hit=tree.ray_cast(Vector((x,-2,h)),Vector((0,1,0)),5)
   if hit[0] is not None:field[k,j]=hit[0].y
 count=int(np.isnan(field).sum());np.savez_compressed(OUT/'measured-relief.npz',u_m=u,z_m=z,radial_m=field)
 report={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'samples':field.size,'misses':count,'range_m':[float(np.nanmin(field)),float(np.nanmax(field))],'result':'EXISTING_CC0_GEOMETRY_RELIEF_SAMPLED'};(OUT/'relief-review.json').write_text(json.dumps(report,indent=2)+chr(10));return report

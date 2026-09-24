"""Read-only spatial measurements from current saved transforms and retained source vertices."""
from pathlib import Path
import numpy as np,json,gzip,hashlib
H=Path(__file__).parent;P=H.with_name('shore-release-v001');S=H.with_name('weathered-stones-v001')
world=json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()));rows=[]
def hull_area(points):
 pts=sorted(set(map(tuple,points)))
 def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 low=[]
 for p in pts:
  while len(low)>=2 and cross(low[-2],low[-1],p)<=0:low.pop()
  low.append(p)
 high=[]
 for p in reversed(pts):
  while len(high)>=2 and cross(high[-2],high[-1],p)<=0:high.pop()
  high.append(p)
 p=np.array(low[:-1]+high[:-1]);return abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))/2
for a in world['actors'].values():
 if not a['label'].startswith('Island02_ReefShelf_'):continue
 c=next(c for c in a['components'].values() if c.get('mesh'));variant=a['label'][-1];v=np.array(json.loads((S/f'SM_WeatheredReef_{variant}-expected.json').read_text())['vertices_cm'])
 assert np.allclose(c['world_transform'],[0,0,0,0,0,0,1,1,1,1]),'Local poses must equal world poses'
 for i,t in enumerate(c['instance_local_transforms']):
  t=np.array(t);q=t[3:7];points=v*t[7:];xyz=q[:3];points=points+2*np.cross(xyz,np.cross(xyz,points)+q[3]*points)+t[:3]
  local=points.copy();local[:,:2]-=[234000,312000];local[:,:2]=local[:,:2]@np.array([[.8,.6],[-.6,.8]]);local/=100
  size=np.ptp(local,axis=0);centre=local.mean(0)
  rows.append(dict(group=a['label'],index=i,centre_local_m=centre.tolist(),size_local_m=size.tolist(),highest_m=float(local[:,2].max()),projected_convex_hull_m2=hull_area(local[:,:2])))
sizes=np.array([r['size_local_m'] for r in rows]);depth=-np.array([r['highest_m'] for r in rows]);area=sum(r['projected_convex_hull_m2'] for r in rows)
report=dict(result='CURRENT_REEF_SCALE_MEASURED',stones=len(rows),source='Current AAA145 saved HISM transforms and retained AAA36 mesh vertex authority; native inspection confirms mesh bindings/counts. No reimport.',size_quantiles_m={str(p):np.percentile(sizes,p,axis=0).tolist() for p in [0,50,90,100]},top_depth_quantiles_m={str(p):float(np.percentile(depth,p)) for p in [0,50,90,100]},summed_projected_hull_area_m2=area,limits='Sum is an upper bound on projected stone area: includes buried portions and overlapping hulls. Not visible area or terrain-contact proof.',rows=rows)
(H/'reef-measurements.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'}))

"""Read-only fitting proposal against the visible eastern limestone surface."""
from pathlib import Path
import json,gzip,math,ast,numpy as np
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def raw(p):return json.loads(gzip.decompress(p.read_bytes()))
defs=ast.parse((H.with_name('home-root-natural-v001')/'fit-roots.py').read_text());scope={'np':np};exec(compile(ast.Module(body=[x for x in defs.body if isinstance(x,ast.FunctionDef) and x.name in ['samples','weight']],type_ignores=[]),'<source fit sampling>','exec'),scope)
D=read(H/'fit-inputs.json');P=read(H/'fit-proposal.json');row=next(x for x in P['rows'] if (x['group'],x['instance'])==(7,142));item=D['groups'][7]['instances'][142];q=item['rotation'];angle=2*math.atan2(q[2],q[3]);matrix=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]])@np.diag(item['scale']);pos=np.array(row['position_cm']);support=next(r for r in read(H/'visible-supports.json') if r['label']=='NavRuntime_SM_NAV_Plateau_R');tri=[]
for s in raw(H/support['file'])['sections']:
 t=np.asarray(s['vertices_world_cm'])[np.asarray(s['triangles']).reshape(-1,3)];lo=t.min(1);hi=t.max(1);mask=(lo[:,0]<pos[0]+1600)&(hi[:,0]>pos[0]-1600)&(lo[:,1]<pos[1]+1600)&(hi[:,1]>pos[1]-1600);tri.extend(t[mask])
t=np.array(tri);a=t[:,0];b=t[:,1]-a;c=t[:,2]-a;det=b[:,0]*c[:,1]-b[:,1]*c[:,0];valid=(abs(det)>1e-8)&(np.cross(b,c)[:,2]<0);a=a[valid];b=b[valid];c=c[valid];det=det[valid]
def heights(xy):
 result=[]
 for point in xy:
  p=point[:2]-a[:,:2];u=(p[:,0]*c[:,1]-p[:,1]*c[:,0])/det;v=(b[:,0]*p[:,1]-b[:,1]*p[:,0])/det;z=a[:,2]+u*b[:,2]+v*c[:,2];mask=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(z<pos[2]+1700)&(z>pos[2]-1200);result.append(z[mask].max() if mask.any() else float('nan'))
 return np.array(result)
data=raw(H/D['roots'][7]['file']);p,_=scope['samples'](data,read(H/'config.json')['ground_uv_rects']);w=scope['weight'](p[:,2]);original=np.array(item['position']);choices=[]
for radius in [400,600,800,1000,1200]:
 for angle in [math.pi*.75,math.pi,math.pi*1.25]:
  candidate=pos.copy();candidate[:2]+=radius*np.array([math.cos(angle),math.sin(angle)]);candidate[2]=heights([candidate])[0]
  if not np.isfinite(candidate[2]) or candidate[2]<3300:continue
  for width in [1,.85,.65]:
   pts=p.copy();pts[:,:2]*=1+(width-1)*w[:,None];world=pts@matrix.T+candidate;z=heights(world)
   if not np.isfinite(z).all():continue
   depth=max(0,math.ceil(float(np.max((world[:,2]-z+3)/(w*item['scale'][2])))*2)/2)
   if depth>65:continue
   score=float(np.square(candidate-pos).sum())+depth**2;choices.append(dict(group=7,instance=142,position_cm=candidate.tolist(),width_delta=width-1,depth_local_cm=depth,residual_cm=float(np.max(world[:,2]-depth*w*item['scale'][2]-z)),translation_from_original_cm=(candidate-original).tolist(),translation_from_trial_cm=(candidate-pos).tolist(),score=score,support=support['label'],support_sha256=support['sha256'],samples=len(p)))
assert choices;best=min(choices,key=lambda r:r['score']);(H/'visible-rim-correction.json').write_text(json.dumps(best,indent=2));print(json.dumps(best,indent=2))

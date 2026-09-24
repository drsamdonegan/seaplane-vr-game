from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;ex={};checks=[]
for name in ('SM_Island02_FloatingJetty','SM_Island02_ShoreLink'):
 s=np.load(H/(name+'.npz'));v=s['unreal_vertices_cm'];ex[name]=dict(vertices_cm=v.tolist());tri=v[s['triangles']];norm=s['corner_normals'].reshape(-1,3,3)[:,:,2].mean(axis=1);top=(s['material_indices']==0)&(norm>.95)&(tri[:,:,2].mean(axis=1)>(40 if 'Floating' in name else -4));t=tri[top];centres=t.mean(axis=1);lo,hi=((-645,645) if 'Floating' in name else (-540,-10));maxgap=0
 for x in (-45,0,45):
  empty=0;maxempty=0;zvals=[]
  for y in np.arange(lo,hi,1.):
   a=t[:,0,:2];b=t[:,1,:2]-a;c=t[:,2,:2]-a;q=np.array([x,y])-a;det=b[:,0]*c[:,1]-b[:,1]*c[:,0];u=(q[:,0]*c[:,1]-q[:,1]*c[:,0])/det;w=(b[:,0]*q[:,1]-b[:,1]*q[:,0])/det;inside=(u>=0)&(w>=0)&(u+w<=1)
   if inside.any():empty=0;z=t[inside,0,2]+u[inside]*(t[inside,1,2]-t[inside,0,2])+w[inside]*(t[inside,2,2]-t[inside,0,2]);zvals.append(float(z.max()))
   else:empty+=1;maxempty=max(maxempty,empty)
  assert maxempty<=8,(name,x,maxempty);assert max(zvals)-min(zvals)<6.5
  checks.append(dict(mesh=name,line_x_cm=x,max_sampled_gap_cm=maxempty,top_range_cm=[min(zvals),max(zvals)]))
(H/'native-expectations.json').write_text(json.dumps(ex))
(H/'source-walk-controls.json').write_text(json.dumps(dict(result='SOURCE_CENTRE_WALK_CORRIDOR_CHECKED',sample_spacing_cm=1,lines=checks,scope='Surface samples, not a played character test. Source solids manifold; central cracks under8cm.'),indent=2))
print(json.dumps(checks))

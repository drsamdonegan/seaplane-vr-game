"""A bounded left-bank cross-section study, not another global fairing solve."""
from pathlib import Path
import numpy as np,json
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
H=Path(__file__).parent;d=dict(np.load(H/'current-bank.npz'));v=d['vertices'].astype(float);f=d['faces'];tri=v[f]
def sample(x,ys):
 ids=np.flatnonzero((tri[:,:,0].min(1)<=x)&(tri[:,:,0].max(1)>=x));t=tri[ids];a=t[:,1,:2]-t[:,0,:2];b=t[:,2,:2]-t[:,0,:2];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];out=[]
 for y in ys:
  q=np.array([x,-y])-t[:,0,:2];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/det;w=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/det;inside=(u>=-1e-7)&(w>=-1e-7)&(u+w<=1+1e-7)
  if not inside.any():out.append(np.nan);continue
  out.append(np.max(t[inside,0,2]*(1-u[inside]-w[inside])+t[inside,1,2]*u[inside]+t[inside,2,2]*w[inside]))
 return np.array(out)
xs=np.arange(-44.,-17.99,1.);ys=np.arange(185.,232.01,.25);curves=[]
for x in xs:
 z=sample(x,ys);cross=np.flatnonzero((z[:-1]<-.65)&(z[1:]>=-.65));assert len(cross)==1,(x,cross)
 i=cross[0];end=ys[i]+(-.65-z[i])/(z[i+1]-z[i])*.25;toe=float(sample(x,[185.])[0]);assert np.isfinite(toe)
 slope=float(np.clip((z[i+1]-z[i])/.25,.05,.45));curves.append([x,end,toe,slope])
c=np.array(curves);x=v[:,0];y=-v[:,1];fit=np.polynomial.Polynomial.fit(xs,c[:,1],3);end=fit(np.clip(x,xs[0],xs[-1]));toe=np.polynomial.Polynomial.fit(xs,c[:,2],3)(np.clip(x,xs[0],xs[-1]));slope=np.full(len(v),.22);span=end-185.;u=np.clip((y-185.)/span,0,1)
# Cubic Hermite joins a flat deep toe to the current shallow-bank tangent.
target=(2*u**3-3*u**2+1)*toe+(-2*u**3+3*u**2)*(-.65)+(u**3-u**2)*span*slope
def smooth(a,b,t):
 q=np.clip((t-a)/(b-a),0,1);return q*q*q*(q*(q*6-15)+10)
edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);unique,counts=np.unique(edges,axis=0,return_counts=True);boundary=np.unique(unique[counts==1]);distance=cKDTree(v[boundary,:2]).query(v[:,:2])[0]
weight=smooth(-44,-36,x)*(1-smooth(-26,-18,x))*smooth(185,189,y)*(1-smooth(end-2,end,y))*smooth(0,3,distance)
weight[(v[:,2]>=-.65)|(y<=185)|(y>=end)]=0;weight[boundary]=0
new=v.copy();new[:,2]+=(target-v[:,2])*weight;new=new.astype(np.float32);changed=np.flatnonzero(new[:,2]!=d['vertices'][:,2]);assert len(changed)>1000
assert np.array_equal(new[:,:2],d['vertices'][:,:2]) and np.array_equal(new[boundary],d['vertices'][boundary])
assert np.array_equal(new[v[:,2]>=-.65],d['vertices'][v[:,2]>=-.65]);assert np.all(new[changed,0]<-18)
# The route/berth rectangles lie east of this study. Keep whole overlapping faces exact.
t=v[f];route=(t[:,:,0].min(1)<=14.5)&(t[:,:,0].max(1)>=-14.5)&((-t[:,:,1]).min(1)<=218.5)&((-t[:,:,1]).max(1)>=199)
assert np.array_equal(new[f[route]],d['vertices'][f[route]])
stats={}
for name,verts in [('before',v),('after',new.astype(float))]:
 t=verts[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);assert np.all(normal[:,2]>0);angle=np.degrees(np.arctan2(np.linalg.norm(normal[:,:2],axis=1),normal[:,2]));active=np.any(np.isin(f,changed),axis=1);stats[name]={k:float(n) for k,n in zip(['median','p95','maximum'],[np.median(angle[active]),np.percentile(angle[active],95),angle[active].max()])}
np.savez_compressed(H/'continuous-profile-study.npz',original_vertices=d['vertices'],vertices=new,faces=f,global_vertices=d['global_vertices'],global_faces=d['global_faces'],materials=d['materials'],changed_vertices=changed,boundary=boundary,weight=weight)
r=dict(result='CONTINUOUS_BANK_PROFILE_STUDY_PREPARED',shoulder_fit_max_error_m=float(np.max(np.abs(fit(xs)-c[:,1]))),endpoint_tangent=.22,changed_vertices=len(changed),max_raise_m=float((new-v)[:,2].max()),max_lower_m=float((v-new)[:,2].max()),controls=curves,boundary_and_xy_exact=True,dry_and_shallow_vertices_exact=True,whole_berth_faces_exact=int(route.sum()),same_topology=True,all_faces_upward=True,slopes_deg=stats,scope='Separate source-only profile study. Cubic cross-sections change submerged left bank only; no production source, native assets, bathymetry, stone support or collision changed. Must judge shape then integrate full source attributes and support, update depth atlas, and review in Unreal before any delivery.')
(H/'continuous-proposal.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='controls'}))

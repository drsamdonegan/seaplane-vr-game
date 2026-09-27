"""Read-only source cross sections for the visible home low shoreline."""
from pathlib import Path
import numpy as np,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent;P=H.with_name('home-lagoon-unify-v001');d=np.load(P/'Rear03-geometry.npz');v=d['vertices'];f=d['triangles'];m=d['materials'];q=v[f];center=q.mean(1)
fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained');reports=[]
for ax,y in zip(axes.flat,[65,70,75,80,85,90]):
 sel=(q[:,:,1].min(1)<y)&(q[:,:,1].max(1)>=y)&(center[:,0]>-85)&(center[:,0]<-25)&(q[:,:,2].min(1)<10)&(q[:,:,2].max(1)>-8);tris=q[sel];lines=[];mats=[]
 for t,mat in zip(tris,m[sel]):
  points=[]
  for a,b in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]:
   if (a[1]<y)<=(b[1]<y) and (a[1]<y)==(b[1]<y):continue
   if (a[1]<y)!=(b[1]<y):points.append((a+(b-a)*(y-a[1])/(b[1]-a[1]))[[0,2]])
  if len(points)==2:lines.append(points);mats.append(mat)
 ax.add_collection(LineCollection(lines,colors=['#b48d60' if n else '#556b6a' for n in mats],linewidths=1));ax.autoscale();ax.set_ylim(-8,10);ax.axhline(0,c='steelblue',lw=.7);ax.set_title(f'Source y={y} m / native y={-90.25-y} m');ax.set_xlabel('source x (m)');ax.set_ylabel('height (m)');ax.grid(alpha=.2)
 reports.append(dict(y=y,segments=len(lines),materials=np.unique(mats).tolist()))
fig.savefig(H/'profile-before.png',dpi=120);plt.close(fig)
sel=(v[:,0]>-85)&(v[:,0]<-25)&(v[:,1]>55)&(v[:,1]<100)&(v[:,2]>-8)&(v[:,2]<10)
fig,ax=plt.subplots(figsize=(11,8),layout='constrained');p=v[sel];ax.scatter(p[:,0],p[:,1],c=p[:,2],s=.2,cmap='terrain',vmin=-8,vmax=10);ax.set_aspect('equal');fig.savefig(H/'region-before.png',dpi=120);plt.close(fig)
report=dict(arrays=d.files,vertices=len(v),triangles=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],cross_sections=reports)
(H/'profile-before.json').write_text(json.dumps(report,indent=2));print(report)

"""Read-only patch-boundary survey; no source edits."""
from pathlib import Path
import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H=Path(__file__).parent;Q=H.with_name('shore-grade-v001');d=np.load(Q/'native-expectations.npz');v=d['vertices_cm'].astype(np.float64)*.01;f=d['triangles'];t=v[f]
inside=(v[:,0]>11.3)&(v[:,0]<38)&(v[:,1]>68)&(v[:,1]<125)&(v[:,2]<-.25)&(v[:,2]>-9.5)
normal=-np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);front=(normal@np.array([-1.,1.,1.]))>0;cut=np.all(inside[f],axis=1)&front;edges=np.sort(np.concatenate([f[cut][:,[0,1]],f[cut][:,[1,2]],f[cut][:,[2,0]]]),axis=1);e,n=np.unique(edges,axis=0,return_counts=True);boundary=e[n==1]
adj={}
for a,b in boundary:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
components=[];seen=set()
for a in adj:
 if a in seen:continue
 stack=[a];ids=[]
 while stack:
  q=stack.pop()
  if q in seen:continue
  seen.add(q);ids.append(q);stack.extend(adj[q])
 components.append(ids)
r=dict(result='DENSE_JUNCTION_BOUNDARY_SURVEY',cut_faces=int(cut.sum()),boundary_edges=len(boundary),boundary_components=[dict(vertices=len(c),degree_histogram={str(n):sum(len(adj[x])==n for x in c) for n in sorted(set(len(adj[x]) for x in c))},minimum=v[c].min(0).tolist(),maximum=v[c].max(0).tolist()) for c in components],scope='Read-only full current expectation-array survey; native local centimetres converted to local metres. No asset mutation. Boundary topology must be inspected before authoring.')
(H/'dense-survey.json').write_text(json.dumps(r,indent=2)+'\n');np.savez_compressed(H/'dense-survey.npz',vertices=v,faces=f,cut=cut,boundary=boundary)
fig=plt.figure(figsize=(16,7))
for i,(az,elev) in enumerate([(-140,25),(-90,0)]):
 ax=fig.add_subplot(1,2,i+1,projection='3d');ax.add_collection3d(Poly3DCollection(t[cut],facecolors='#a2b9ba',edgecolors='#506c79',linewidths=.15,alpha=.85))
 for j,c in enumerate(components):ax.scatter(*v[c].T,s=8,label=str(j))
 ax.set(xlim=(10,40),ylim=(65,128),zlim=(-19,1),xlabel='X',ylabel='Y',zlabel='Z');ax.set_box_aspect((30,63,20));ax.view_init(elev=elev,azim=az);ax.legend()
fig.tight_layout();fig.savefig(H/'dense-survey.png',dpi=110);print(json.dumps(r))

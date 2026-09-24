"""Read-only sections of the exact delivered shoreline source, in island-local metres."""
from pathlib import Path
import json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001')
v=np.load(S/'proposal.npz')['vertices']*[1,-1,1]
raw=np.load(S/'terrain-before.npz');f=raw['faces'];m=raw['materials']
# Inspect both arch supports. This is a data selection, not a proposed edit mask.
t=v[f];sel=(t[:,:,0].min(1)<65)&(t[:,:,0].max(1)>-65)&(t[:,:,1].min(1)<120)&(t[:,:,1].max(1)>25)&(t[:,:,2].min(1)<3)&(t[:,:,2].max(1)>-20)
ids=np.flatnonzero(sel);t=t[sel];mat=m[sel]
fig,ax=plt.subplots(figsize=(10,9));rows=[]
for z,col in [(1,'#b88447'),(-.5,'#b8d8ca'),(-2,'#54b9b5'),(-5,'#2699bf'),(-10,'#4056ab'),(-18,'#6d277d')]:
 segments=[];faces=[]
 for i,tri in enumerate(t):
  points=[]
  for j,k in ((0,1),(1,2),(2,0)):
   a,b=tri[j],tri[k]
   if (a[2]<=z<b[2]) or (b[2]<=z<a[2]):points.append(a+(b-a)*(z-a[2])/(b[2]-a[2]))
  if len(points)==2:
   segments.append(points);faces.append(int(ids[i]))
 segments=np.asarray(segments);length=np.linalg.norm(segments[:,1,:2]-segments[:,0,:2],axis=1)
 from matplotlib.collections import LineCollection
 ax.add_collection(LineCollection(segments[:,:,:2],colors=col,linewidths=1.0,label=f'{z:g} m'))
 order=np.argsort(length)[-12:][::-1];rows.append(dict(height_m=z,segments=len(segments),longest_segment_m=float(length.max()),longest=[dict(face=faces[i],material=int(m[faces[i]]),length_m=float(length[i]),endpoints=segments[i].tolist()) for i in order]))
ax.set(xlim=(-60,60),ylim=(25,120),xlabel='Island-local X (m)',ylabel='Island-local Y (m)',title='Arch supports: horizontal source-mesh sections\nDelivered ShorelineForm01; no geometry changes')
ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(H/'arch-sections.png',dpi=150);plt.close(fig)
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
record=dict(result='READ_ONLY_SOURCE_SECTIONS',coordinate_system='Source Blender metres converted by [1,-1,1] to island local',selection='Triangles intersecting X[-65,65], Y[25,120], Z[-20,3]; selection not a proposed edit mask',source_files=[dict(path=str(S/n),sha256=sha(S/n)) for n in ('proposal.npz','terrain-before.npz')],sections=rows,whole_goal_accepted=False)
(H/'arch-sections.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps([{k:r[k] for k in ('height_m','segments','longest_segment_m')} for r in rows]))

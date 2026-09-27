"""Read-only horizontal sections of the saved H218 rock bank, with retained roots."""
from pathlib import Path
import numpy as np,json,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent;P=H.with_name('home-low-shore-v001')
d=np.load(P/'geometry01.npz');v=d['vertices'];f=d['triangles'];t=v[f]
sections=[];fig,ax=plt.subplots(figsize=(11,8),layout='constrained')
for z,color in [(0,'#248bbc'),(.5,'#edbf33'),(1,'#a67c49'),(2,'#4b823e')]:
 take=(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>z)&(t[:,:,0].min(1)<-25)&(t[:,:,0].max(1)>-95)&(t[:,:,1].max(1)>50)&(t[:,:,1].min(1)<105)
 q=t[take];points=[];triangle_ids=np.flatnonzero(take)
 for a,b in [(0,1),(1,2),(2,0)]:
  pa=q[:,a];pb=q[:,b];cross=(pa[:,2]<=z)!=(pb[:,2]<=z);ids=np.flatnonzero(cross)
  p=pa[ids]+(pb[ids]-pa[ids])*((z-pa[ids,2])/(pb[ids,2]-pa[ids,2]))[:,None]
  points.extend((int(i),point[:2].tolist()) for i,point in zip(ids,p))
 grouped={}
 for i,point in points:grouped.setdefault(i,[]).append(point)
 segments=np.array([p for p in grouped.values() if len(p)==2]);assert len(segments)
 ax.add_collection(LineCollection(segments,colors=color,linewidths=.8,label=f'Height {z:g}m'))
 sections.append(dict(height_m=z,segments=len(segments),bounds=[segments.reshape(-1,2).min(0).tolist(),segments.reshape(-1,2).max(0).tolist()]))
roots=[]
for row in json.loads((H/'plant-survey.json').read_text()):
 if not row['label'].startswith('HomeArt_Canopy_SM_Veg_small_tree'):continue
 for i,pose in enumerate(row['poses']):
  p=pose['location_cm'];x=p[0]/100;y=-p[1]/100-90.25
  if -95<x<-25 and 50<y<105:
   roots.append(dict(group=row['label'],index=i,source_position_m=[x,y,p[2]/100]));ax.scatter(x,y,c='#942db6',s=22,zorder=4);ax.annotate(f'{row["label"][-2:]}:{i}',(x,y),xytext=(3,4),textcoords='offset points',fontsize=8)
ax.set(xlim=(-85,-25),ylim=(50,105),xlabel='Source X (m)',ylabel='Source Y (m)',title='Saved home rock bank: horizontal sections and retained small-tree roots');ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend();fig.savefig(H/'bank-outline-sections.png',dpi=135);plt.close(fig)
(H/'bank-outline-analysis.json').write_text(json.dumps(dict(result='SAVED_UPPER_BANK_SECTIONS',source=str(P/'geometry01.npz'),sha256=hashlib.sha256((P/'geometry01.npz').read_bytes()).hexdigest(),sections=sections,roots=roots,scope='Read-only shape analysis. No authored geometry or placement edits.'),indent=2));print('Four saved bank sections,',len(roots),'retained tree roots.')

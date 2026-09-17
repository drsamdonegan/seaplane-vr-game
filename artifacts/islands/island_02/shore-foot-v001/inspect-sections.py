"""Read actual saved70 render triangles; diagnostic sections, not authored geometry."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent;d=np.load(H.with_name('cliff-cage-v070')/'native-expectations.npz');v=d['vertices_cm'].astype(float)/100;f=d['triangles'];roles=d['material_indices'];xyz=v[f];records=[]
fig,axes=plt.subplots(2,2,figsize=(14,9),constrained_layout=True)
for ax,y in zip(axes.flat[:3],[140,185,210]):
    ids=np.flatnonzero((xyz[:,:,1].min(1)<y)&(xyz[:,:,1].max(1)>y));t=xyz[ids];segments=[]
    for face in t:
        points=[]
        for a,b in zip(face,np.roll(face,-1,axis=0)):
            if (a[1]-y)*(b[1]-y)<0:points.append(a+(b-a)*(y-a[1])/(b[1]-a[1]))
        if len(points)==2:segments.append(np.asarray(points)[:,[0,2]])
    a=np.asarray(segments);ax.add_collection(LineCollection(a,linewidths=.65,color='#526c7a'));ax.axhline(0,color='#00a2ba');ax.axhline(-6,color='#dc8536',linestyle='--');ax.set_xlim(-145,125);ax.set_ylim(-17,9);ax.set_title(f'Actual mesh section: native local y={y} m');ax.set_xlabel('x (m)');ax.set_ylabel('z (m)');ax.grid(alpha=.15);records.append(dict(y=y,segments=len(a)))
ax=axes.flat[3];mask=(v[:,2]>-1)&(v[:,2]<1);ax.scatter(v[mask,0],v[mask,1],s=.15,color='#43666d');ax.plot([0,0],[-10,191],color='#e7aa4e');ax.set_aspect('equal');ax.set_xlim(-145,125);ax.set_ylim(20,310);ax.set_title('Existing near-waterline vertices and taxi axis');ax.set_xlabel('x (m)');ax.set_ylabel('native local y (m)')
fig.savefig(H/'source70-sections.png',dpi=150);plt.close(fig)
summary=dict(result='ACTUAL_SAVED70_SECTIONS',sections=records,vertices=len(v),triangles=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],underwater_band_vertices=int(((v[:,2]>-12)&(v[:,2]<1.4)).sum()))
(H/'source70-sections.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))

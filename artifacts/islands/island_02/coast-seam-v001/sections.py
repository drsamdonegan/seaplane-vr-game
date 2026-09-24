"""Review the proposed underwater support sections, not a rendered acceptance image."""
from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent;q=np.load(H/'proposal-closed.npz');f=q['faces'];before=q['before']*[1,-1,1];after=q['vertices']*[1,-1,1]
t=before[f];keep=(t[:,:,0].min(1)<40)&(t[:,:,0].max(1)>-40)&(t[:,:,1].min(1)<120)&(t[:,:,1].max(1)>15)&(t[:,:,2].min(1)<0)&(t[:,:,2].max(1)>-15);ff=f[keep]
def segments(v,z):
 t=v[ff];rows=[];counts=np.zeros(len(t),np.int32);points=np.zeros((len(t),2,3))
 for a,b in ((0,1),(1,2),(2,0)):
  pick=((t[:,a,2]<=z)&(t[:,b,2]>z))|((t[:,b,2]<=z)&(t[:,a,2]>z));ids=np.flatnonzero(pick);fraction=(z-t[ids,a,2])/(t[ids,b,2]-t[ids,a,2]);points[ids,counts[ids]]=t[ids,a]+fraction[:,None]*(t[ids,b]-t[ids,a]);counts[ids]+=1
 return points[counts==2,:,:2]
fig,axes=plt.subplots(1,3,figsize=(13,7),sharex=True,sharey=True)
for ax,z in zip(axes,(-2.5,-6,-12)):
 for v,col,label in ((before,'#ac8762','Current source'),(after,'#007d9f','PassageSlope01 candidate')):ax.add_collection(LineCollection(segments(v,z),colors=col,linewidths=.8,label=label))
 ax.axvspan(-11,11,color='#9fdac9',alpha=.2,label='Unchanged central corridor');ax.set(xlim=(-40,40),ylim=(15,120),title=f'{abs(z):g} metres below water',xlabel='Island-local X (m)');ax.grid(alpha=.15);ax.set_aspect('equal')
axes[0].set_ylabel('Island-local Y (m)');axes[0].legend(fontsize=7,loc='lower left');fig.suptitle('Submerged arch supports — source geometry comparison\nDry cliff surfaces remain unchanged; Unreal appearance and collision review pending',fontsize=12);fig.tight_layout();fig.savefig(H/'source-sections.png',dpi=140);plt.close(fig)
print('Saved source-sections.png')

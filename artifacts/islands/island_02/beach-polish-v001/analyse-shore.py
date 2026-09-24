"""Read-only sectional analysis of the actual Blender shoreline."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;s=json.loads((H/'shore-survey.json').read_text());data=np.load(H/'terrain-before.npz');v=data['vertices'];f=data['faces'];m=data['materials'];protected=np.zeros(len(v),bool);protected[np.unique(f[(m==0)|(m==2)])]=True
beach=np.unique(f[(m==1)|(m==3)]);print(json.dumps(dict(beach_seabed_vertices=len(beach),cliff_or_ground_shared_vertices=int(protected[beach].sum()),eligible_vertices=int((~protected[beach]).sum()))))
fig,axes=plt.subplots(2,1,figsize=(12,8),constrained_layout=True)
for row in s['sections']:
 x=row['x'];ys=np.array([r['y'] for r in row['samples']]);z=np.array([r['height'] if r['height'] is not None and r['material'] in (1,3) else np.nan for r in row['samples']]);axes[0].plot(ys,z,label=f'x={x}m');crossings=[]
 for i in range(len(z)-1):
  if np.isfinite(z[i:i+2]).all() and z[i]<=0<z[i+1]:crossings.append(float(np.interp(0,z[i:i+2],ys[i:i+2])))
 print(json.dumps(dict(x=x,shore_crossings=crossings,profile=[dict(y=r['y'],height=round(r['height'],4) if r['height'] is not None else None,material=r['material']) for r in row['samples'] if r['y'] in [200,205,210,215,220,225,230,235,240]])))
axes[0].axhline(0,color='navy',ls='--',lw=1);axes[0].set(xlim=(195,245),ylim=(-5,4),xlabel='Local y (m), shoreward →',ylabel='Height above water (m)',title='Actual current sand/seabed sections');axes[0].legend(ncol=6,fontsize=8);axes[0].grid(alpha=.25)
centres=v[f].mean(1);sel=((m==1)|(m==3))&(centres[:,2]>-2)&(centres[:,2]<3)&(-centres[:,1]>175);scatter=axes[1].scatter(centres[sel,0],-centres[sel,1],c=centres[sel,2],s=2,vmin=-2,vmax=3,cmap='terrain');axes[1].set(xlabel='Local x (m)',ylabel='Local y (m)',title='Existing beach face centres / height',aspect='equal');fig.colorbar(scatter,ax=axes[1],label='Height (m)');fig.savefig(H/'shore-sections-before.png',dpi=140);plt.close(fig)

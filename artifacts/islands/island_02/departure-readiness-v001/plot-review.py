"""Plot actual trajectories separately from the measured berth terrain samples."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H=Path(__file__).parent
fig,(a,b)=plt.subplots(1,2,figsize=(13,7),layout='constrained')
for i,col in ((1,'#007e9c'),(2,'#c44028')):
    r=json.loads((H/f'aaa194-turn-{i}/result.json').read_text())
    xy=np.array([s['local_m'] for s in r['samples']])
    a.plot(*xy.T,color=col,label=f'Trial {i}: actual body path (failed stop)')
    a.scatter(*xy[0],color=col,marker='o',s=35)
    a.scatter(*xy[-1],color=col,marker='s',s=35)
    for e in r['events']:
        a.scatter(*e['local_m'],color=col,marker='x',s=85)
a.text(-47,236,'Circles: start  /  squares: end  /  crosses: engine cut',fontsize=8)
a.set(title='Measured input trials, including coast',xlim=(-50,10),ylim=(145,240))
a.legend(loc='lower left',fontsize=8)
r=json.loads((H/'aaa194-bed-1.json').read_text())
xs=np.arange(-40,41,2);ys=np.arange(198,243,2);z=np.full((len(ys),len(xs)),np.nan)
for row in r['rows']:
    if row['blocking_hit']:
        x,y=row['local_xy_m'];z[list(ys).index(y),list(xs).index(x)]=row['impact_point_cm'][2]/100
c=b.pcolormesh(xs,ys,np.clip(z,-4,3),shading='nearest',cmap='terrain',vmin=-4,vmax=3)
fig.colorbar(c,ax=b,shrink=.7,label='Collision height above sea (m), clipped')
lines=b.contour(xs,ys,z,levels=[-3,-2,-1,0,1],colors='black',linewidths=.5)
b.clabel(lines,fmt='%g m',fontsize=8)
b.set(title='Both sides of berth: 943 native terrain rays',xlim=(-42,42),ylim=(197,244))
b.text(-39,240,'Blank = no ray hit; 2 m grid is not swept clearance',fontsize=8)
for ax in (a,b):
    ax.add_patch(Rectangle((-1.36,218.493),2.72,13.018,facecolor='#684126',edgecolor='white'))
    ax.scatter(-4.0316,224.0707,marker='*',color='#f4ce20',edgecolor='black',s=100,zorder=6)
    ax.set(xlabel='Island local X (m)',ylabel='Island local Y (m)',aspect='equal')
    ax.grid(alpha=.15)
fig.suptitle('Departure remains unverified — yellow star is the prior close-berth pass',fontsize=14)
fig.savefig(H/'departure-review.png',dpi=140)

"""Show model validation separately from hypothetical route planning."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H=Path(__file__).parent
fig,axs=plt.subplots(2,2,figsize=(13,10),layout='constrained')
for trial,col in ((1,'#007e9c'),(2,'#bd4b35')):
    r=np.load(H/f'feedback-{trial}-60.npz');t=r['time']
    position=np.linalg.norm(r['predicted'][:,:2]-r['actual'][:,:2],axis=1)
    from scipy.spatial.transform import Rotation
    q=r['predicted'][:,3:7];forward=Rotation.from_quat(q).apply([1,0,0]);yaw=np.degrees(np.arctan2(forward[:,1],forward[:,0]))
    yaw_error=(yaw-r['actual_yaw']+180)%360-180
    axs[0,0].plot(t,position*100,color=col,label=f'Moving trial {trial}, 60 Hz feedback')
    axs[0,1].plot(t,yaw_error,color=col,label=f'Moving trial {trial}')
axs[0,0].set(title='Independent model vs actual motion',xlabel='Trial simulation time (s)',ylabel='Horizontal position error (cm)')
axs[0,1].set(title='Heading error; no physical parameters fitted',xlabel='Trial simulation time (s)',ylabel='Predicted minus actual (degrees)')
for a in axs[0]:a.grid(alpha=.2);a.legend(fontsize=8)
bed=json.loads((H.with_name('departure-readiness-v001')/'aaa194-bed-1.json').read_text())
xs=np.arange(-40,41,2);ys=np.arange(198,243,2);z=np.full((len(ys),len(xs)),np.nan)
for row in bed['rows']:
    if row['blocking_hit']:
        x,y=row['local_xy_m'];z[list(ys).index(y),list(xs).index(x)]=row['impact_point_cm'][2]/100
for a in axs[1]:
    a.pcolormesh(xs,ys,np.clip(z,-4,3),shading='nearest',cmap='terrain',vmin=-4,vmax=3,alpha=.75)
    lines=a.contour(xs,ys,z,levels=[-3,-2,-1,0,1],colors='black',linewidths=.4);a.clabel(lines,fmt='%g m',fontsize=7)
    a.add_patch(Rectangle((-1.36,218.493),2.72,13.018,facecolor='#684126',edgecolor='white',zorder=5))
    a.set(xlim=(-32,30),ylim=(191,233),xlabel='Island local X (m)',ylabel='Island local Y (m)',aspect='equal')
    a.grid(alpha=.15)

def draw(a,filename,start,angle,color,label,hitfile=None):
    r=json.loads((H/filename).read_text());t=np.array(r['chosen']['trajectory']);v=t[:,1:3];theta=np.radians(angle)
    xy=v@np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])+start
    a.plot(*xy.T,color=color,label=label,linewidth=2,zorder=6)
    a.scatter(*xy[0],color=color,marker='o',zorder=7);a.scatter(*xy[-1],color=color,marker='s',zorder=7)
    cut=r['chosen']['cut']['time_s'];i=np.argmin(abs(t[:,0]-cut));a.scatter(*xy[i],color='black',marker='x',s=65,zorder=8)
    if hitfile:
        hit=json.loads((H/hitfile).read_text());indices=sorted(set(row['segment'] for row in hit['blocked']))
        a.scatter(*xy[indices].T,color='#bb2222',s=7,label='Intervals with padded box hits',zorder=8)
draw(axs[1,0],'turn-plan.json',[-4.8,216.8],180,'#006b8f','Hypothetical departure; sweep clear')
arrival=json.loads((H/'arrival-plan.json').read_text())
draw(axs[1,1],'arrival-plan.json',arrival['start_local_m'],90,'#9b3865','Hypothetical approach; rejected','aaa195-arrival-1.json')
axs[1,0].set_title('90 s turn + coast: 65,554 clear box queries')
axs[1,1].set_title('Approach crosses the jetty corner too closely')
for a in axs[1]:a.legend(fontsize=8,loc='lower left')
fig.suptitle('Planning evidence only — no actual berth departure or return pass',fontsize=14)
fig.savefig(H/'model-review.png',dpi=150)

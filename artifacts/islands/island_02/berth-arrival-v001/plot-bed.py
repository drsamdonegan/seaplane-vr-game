"""Engineering diagram of directly observed native berth collision heights."""
from pathlib import Path
import json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H=Path(__file__).parent;r=json.loads((H/'aaa193-bed-survey-1.json').read_text())
p=r['placement'];theta=math.radians(p['yaw_deg']);c,s=math.cos(theta),math.sin(theta)
def local(v):
    x,y=(v[0]-p['location_cm'][0])/100,(v[1]-p['location_cm'][1])/100
    return np.array([c*x+s*y,-s*x+c*y])
xs=np.arange(-36,9,2);ys=np.arange(198,243,2);z=np.full((len(ys),len(xs)),np.nan)
for row in r['rows']:
    if row['blocking_hit']:
        x,y=row['local_xy_m'];z[list(ys).index(y),list(xs).index(x)]=row['impact_point_cm'][2]/100
q=r['actual_aircraft']['quaternion_xyzw'];yaw=math.atan2(2*(q[3]*q[2]+q[0]*q[1]),1-2*(q[1]**2+q[2]**2))-theta
start=local(r['actual_aircraft']['location_cm'])
fig,ax=plt.subplots(figsize=(10,8),layout='constrained')
mesh=ax.pcolormesh(xs,ys,np.clip(z,-3,3),shading='nearest',cmap='terrain',vmin=-3,vmax=3)
fig.colorbar(mesh,ax=ax,label='First collision height above sea level (m), clipped ±3 m')
contour=ax.contour(xs,ys,z,levels=[-1,-.5,0,.5,1],colors='black',linewidths=.5)
ax.clabel(contour,fmt='%g m',fontsize=8)
ax.add_patch(Rectangle((-1.36,218.493),2.72,13.018,facecolor='#6c4329',edgecolor='white',label='Floating deck / fender extent'))
for radius,colour in [(2,'#e24500'),(6,'#6c0080')]:
    angles=yaw+np.linspace(0,math.pi,80)
    points=np.column_stack([start[0]+radius*(np.sin(angles)-math.sin(yaw)),start[1]-radius*(np.cos(angles)-math.cos(yaw))])
    ax.plot(points[:,0],points[:,1],color=colour,label=f'{radius} m radius candidate body path')
ax.scatter(*start,c='white',edgecolors='black',s=70,zorder=5,label='Actual settled aircraft reference')
ax.quiver(*start,math.cos(yaw),math.sin(yaw),angles='xy',scale_units='xy',scale=.2,color='white',width=.005)
ax.set(xlabel='Island local X (m)',ylabel='Island local Y (m)',aspect='equal',title='Jetty departure: collision surface near the actual berth')
ax.legend(loc='lower left',fontsize=8)
fig.savefig(H/'berth-bed.png',dpi=150)
print('Settled aircraft local:',start.tolist(),'heading local:',math.degrees(yaw))
for y in (214,218,222,224,226,228,230):
    print('Y',y,[(int(x),None if np.isnan(z[list(ys).index(y),list(xs).index(x)]) else round(float(z[list(ys).index(y),list(xs).index(x)]),2)) for x in (-16,-12,-8,-6,-4,-2,0)])

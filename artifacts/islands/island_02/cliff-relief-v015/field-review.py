"""Two-dimensional scalar-field diagnostic; not a Blender/Unreal render."""
from pathlib import Path
import json,runpy,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
S=Path(__file__).parent;step=.10
old=np.load(S.with_name('cliff-relief-v014')/'wall-field.npz')
u=np.arange(old['u_m'][0],old['u_m'][-1]+step/2,step);z=np.arange(3,36+step/2,step)
U,Z=np.meshgrid(u,z,indexing='xy');results=[];fig,axs=plt.subplots(2,3,figsize=(17,9),constrained_layout=True)
def runs(mask):
    out=[]
    for line in mask:
        e=np.diff(np.r_[False,line,False].astype(int));out.extend((np.flatnonzero(e==-1)-np.flatnonzero(e==1))*step)
    return out
for index,name in enumerate(('cliff-relief-v014','cliff-relief-v015')):
    folder=S.with_name(name);q=json.loads((folder/'config.json').read_text());f,c=runpy.run_path(str(folder/'strata-field.py'))['make'](q)
    values=f(U.ravel(),Z.ravel()).reshape(U.shape);assert np.isfinite(values).all()
    if hasattr(f,'exposure'):exposure=f.exposure(U,Z)
    else:
        def noise(x,channel):
            i=np.floor(x);t=x-i
            a=np.sin((i+q['angular_geology']['seed'])*127.1+channel*311.7)*43758.5453123
            b=np.sin((i+1+q['angular_geology']['seed'])*127.1+channel*311.7)*43758.5453123
            return 2*((a-np.floor(a))*(1-t)+(b-np.floor(b))*t)-1
        exposure=np.clip(.76+.28*noise(U/7+Z*.018,11)+.20*noise(Z/6+U*.025,12),.30,1.15)
    dz,du=np.gradient(values,step,step);normal=np.stack((-du,-dz,np.ones_like(du)),axis=-1);normal/=np.linalg.norm(normal,axis=-1)[...,None]
    light=np.array([-.35,.72,.60]);light/=np.linalg.norm(light);shade=.20+.80*np.clip(normal@light,0,1)
    lengths=runs(exposure>.35);summary=dict(version=name,sampled_points=values.size,zero_exposure_fraction=float((exposure<1e-9).mean()),strong_exposure_fraction=float((exposure>.35).mean()),strong_horizontal_run_median_m=float(np.median(lengths)),strong_horizontal_run_maximum_m=float(max(lengths)),depth_range_m=[float(values.min()),float(values.max())]);results.append(summary)
    for column,(array,title,cmap,limits) in enumerate(((values,'Raw relief (normal metres)','terrain',(-2.5,1.5)),(exposure,'Bedding exposure','viridis',(0,1)),(shade,'Analytic slope lighting','gray',(0,1)))):
        ax=axs[index,column];m=ax.imshow(array,origin='lower',extent=[u[0],u[-1],z[0],z[-1]],aspect='equal',cmap=cmap,vmin=limits[0],vmax=limits[1]);ax.set_title(name+' / '+title);ax.set_xlabel('Cliff chart distance (m)');ax.set_ylabel('Height (m)');fig.colorbar(m,ax=ax,shrink=.6)
fig.suptitle('Raw fields before blur, composition, scope fades or materials — diagnostic, not game appearance')
fig.savefig(S/'field-comparison.png',dpi=140);plt.close(fig)
r=dict(result='FINITE_LEDGE_FIELD_DIAGNOSTIC',step_m=step,records=results,scope='Finite regular chart samples before source deformation. Exposure runs are not rendered shadow runs, world distances, collision or art acceptance.')
(S/'field-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

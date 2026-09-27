"""Read-only native topology comparison and entrance coverage figure."""
from pathlib import Path
import numpy as np,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection,PolyCollection
H=Path(__file__).parent
fig,axs=plt.subplots(1,3,figsize=(18,7));report=[]
for ax,name in zip(axs,['DeepSeabed','EntranceSeabed','OuterShelf']):
 d=np.load(H/('SM_NAV_'+name+'-source.npz'));v=d['vertices'];f=d['triangles'];b=d['boundary'];t=v[f];centre=t.mean(1);local=(abs(centre[:,0])<110)&(centre[:,1]<-85)&(centre[:,1]>-205)
 ax.add_collection(PolyCollection(t[local,:,:2],array=t[local,:,2].mean(1),cmap='viridis',clim=(-20,0),edgecolors='black',linewidths=.15));ax.add_collection(LineCollection(v[b][:,:,:2],colors='red',linewidths=1.4));ax.set(xlim=(-110,110),ylim=(-205,-85),title=name,xlabel='Blender X metres',ylabel='Blender Y metres');ax.set_aspect('equal')
 samples=[]
 for x,y in [(0,-120),(0,-140),(0,-150),(0,-160),(40,-140),(-20,-140),(0,-180),(70,-140)]:
  a=t[:,0,:2];u=t[:,1,:2]-a;w=t[:,2,:2]-a;q=np.array([x,y])-a;den=u[:,0]*w[:,1]-u[:,1]*w[:,0];safe=np.where(abs(den)>1e-8,den,np.nan);s=(q[:,0]*w[:,1]-q[:,1]*w[:,0])/safe;r=(u[:,0]*q[:,1]-u[:,1]*q[:,0])/safe;mask=(s>=-1e-6)&(r>=-1e-6)&(s+r<=1.000001);z=t[:,0,2]+s*(t[:,1,2]-t[:,0,2])+r*(t[:,2,2]-t[:,0,2]);samples.append(dict(xy=[x,y],heights=z[mask].tolist()));ax.plot(x,y,'ro',markersize=3)
 report.append(dict(name=name,samples=samples,boundary_local=v[b][((v[b].mean(1)[:,1]<-120)&(v[b].mean(1)[:,1]>-190)&(abs(v[b].mean(1)[:,0])<100))].tolist()))
fig.tight_layout();fig.savefig(H/'entrance-topology.png',dpi=130);(H/'analysis.json').write_text(json.dumps(report,indent=2));print(json.dumps([{k:v for k,v in r.items() if k!='boundary_local'} for r in report],indent=2))

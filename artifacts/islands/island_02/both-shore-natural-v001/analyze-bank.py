from pathlib import Path
import json,gzip,numpy as np
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
H=Path(__file__).parent;d=np.load(H/'current-bank.npz');v=d['vertices'].astype(float);f=d['faces'];t=v[f];normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);slope=np.degrees(np.arctan2(np.linalg.norm(normal[:,:2],axis=1),normal[:,2]))
# Re-read native export coordinates to prove the Blender bank is the active mesh.
n=json.loads(gzip.decompress((H/'Island02_Continuous69_Diagnostic-geometry.json.gz').read_bytes()));nv=np.concatenate([np.array(s['local_vertices_cm']) for s in n['sections'] if s['section'] in [1,3]])*np.array([.01,-.01,.01]);err=cKDTree(nv).query(v)[0]
tri=mtri.Triangulation(v[:,0],-v[:,1],f)
fig,axes=plt.subplots(1,3,figsize=(17,7),constrained_layout=True)
for ax,val,title,limits,cmap in [(axes[0],t[:,:,2].mean(1),'Bank elevation (m)',(-11,3),'terrain'),(axes[1],slope,'Face slope (degrees)',(0,65),'magma'),(axes[2],d['materials'],'Material section',(1,3),'viridis')]:
 c=ax.tripcolor(tri,facecolors=val,vmin=limits[0],vmax=limits[1],cmap=cmap);fig.colorbar(c,ax=ax,shrink=.6);ax.set(xlim=(-55,48),ylim=(175,244),aspect='equal',title=title,xlabel='Local X (m)',ylabel='Native local Y (m)');ax.plot([20,18],[209,230],'r-o');ax.plot([-14.5,14.5,14.5,-14.5,-14.5],[199,199,218.5,218.5,199],'w--',linewidth=1)
fig.savefig(H/'bank-analysis.png',dpi=120);plt.close(fig)
report=dict(native_source_bank_max_error_m=float(err.max()),vertices=len(v),faces=len(f),slopes=dict(max=float(slope.max()),p95=float(np.percentile(slope,95))))
(H/'bank-analysis.json').write_text(json.dumps(report,indent=2));print(report)

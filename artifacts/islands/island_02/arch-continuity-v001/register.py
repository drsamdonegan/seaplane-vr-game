from pathlib import Path
import numpy as np,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
H=Path(__file__).parent;Q=H.with_name('arch-junction-local-v001')
a=np.load(Q/'native-expectations.npz');v=a['vertices_cm'].astype(float);d=json.loads((Q/'boundary-diagnosis.json').read_text());cam=json.loads(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa167-local-arch-motion/native-020.json').read_text());p=np.array([cam['cameraLocation'][k] for k in ['x','y','z']]);pitch,yaw=np.deg2rad([cam['cameraRotation']['pitch'],cam['cameraRotation']['yaw']]);fwd=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)]);right=np.array([-np.sin(yaw),np.cos(yaw),0]);up=np.cross(fwd,right)
world=v@np.array([[.8,-.6,0],[.6,.8,0],[0,0,1]])+np.array([234000,312000,0]);rel=world-p;depth=rel@fwd;uv=np.column_stack([1019+1019*(rel@right)/depth,394-1019*(rel@up)/depth]);edges=np.array([r['vertices'] for r in d['rows']]);segments=uv[edges];weights=np.array([r['original_section_weight_jump'] for r in d['rows']]);inside=np.all(depth[edges]>0,axis=1)&np.all((segments[:,:,0]>0)&(segments[:,:,0]<2038)&(segments[:,:,1]>0)&(segments[:,:,1]<788),axis=1)
fig,ax=plt.subplots(figsize=(15,5.8));lc=LineCollection(segments[inside],array=weights[inside],cmap='plasma',linewidths=1.5);lc.set_clim(0,1);ax.add_collection(lc);ax.set_xlim(0,2038);ax.set_ylim(788,0);ax.set_aspect('equal');fig.colorbar(lc,ax=ax,label='Predicted section-weight jump');ax.set_title('Native frame020 camera: projected shared rock/bed edges (no refraction)');fig.tight_layout();fig.savefig(H/'projected-boundary.png',dpi=120);plt.close(fig)
rows=[]
for i in np.flatnonzero(inside):rows.append(dict(**d['rows'][i],pixel_endpoints=segments[i].tolist()))
(H/'projection.json').write_text(json.dumps(dict(camera=cam,visible_edges=rows,scope='Geometric pinhole projection to actual native frame020 camera. Does not account for water refraction, depth occlusion, wave offset or temporal AA. Use correspondence as diagnostic, not exact final pixel attribution.'),indent=2)+'\n')
print(json.dumps(dict(in_frame_edges=len(rows),pixel_y_range=[float(segments[inside,:,1].min()),float(segments[inside,:,1].max())])))

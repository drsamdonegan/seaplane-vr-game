"""Prepare fixed existing-grove and source-grounded plateau review cameras."""
from pathlib import Path
import copy,json,numpy as np
ROOT=Path(__file__).resolve().parents[2]
views=json.loads((ROOT/'gates/crown-impostor/views.json').read_text())['views']
views=[v for v in views if v['name'] not in ['far250','far500']]
d=np.load(ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_Plateau_R.npz');t=d['verts'][d['faces']]
n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);up=n[:,2]/np.maximum(np.linalg.norm(n,axis=1),1e-12)
centres=t.mean(1);candidates=centres[up>.95]
point=candidates[np.argmin(np.linalg.norm(candidates[:,:2]-[350,200],axis=1))]
a=copy.deepcopy(views[0]['arguments']);a['captureTransform']['location']=dict(x=float(point[0]*100),y=float(-point[1]*100),z=float(point[2]*100+170));a['captureTransform']['rotation']=dict(pitch=-15,yaw=35,roll=0)
views.append(dict(name='plateau-ground',arguments=a))
a=copy.deepcopy(a);a['captureTransform']['location']['z']=float(point[2]*100+3000);a['captureTransform']['rotation']['pitch']=-65;views.append(dict(name='plateau-wide',arguments=a))
(ROOT/'gates/floor-native/views.json').write_text(json.dumps(dict(views=views,plateau_source_surface_metres=point.tolist()),indent=2)+'\n');print(point.tolist())

"""Read-only source extraction for the separate home shoreline continuation."""
from pathlib import Path
import gzip,json,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent;meshes={};rows=[]
for label in ['Beach','LagoonFloor','EntranceSeabed','OuterShelf','DeepSeabed']:
 p=H/('NavRuntime_SM_NAV_'+label+'-geometry.json.gz');data=json.loads(gzip.decompress(p.read_bytes()));q=data['sections'][0];v=np.array(q['vertices_cm'])/100;f=np.array(q['triangles']).reshape(-1,3)
 # Weld coincident render vertices before extracting true surface boundaries.
 v,inv=np.unique(np.round(v,5),axis=0,return_inverse=True);f=inv[f];edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);edge,count=np.unique(edges,axis=0,return_counts=True);b=edge[count==1];ids=np.unique(b);meshes[label]=(v,f,b,ids)
 rows.append(dict(label=label,bounds=[v.min(0).tolist(),v.max(0).tolist()],triangles=len(f),boundary_edges=len(b),near_west_shore_vertices=int(((v[:,0]>-60)&(v[:,0]<-35)&(v[:,1]>-180)&(v[:,1]<-145)&(v[:,2]>-8)&(v[:,2]<4)).sum())))
summary=dict(result='HOME_SHORE_READONLY_GEOMETRY_INVENTORY',surfaces=rows,interpretation='The home west bank visible in native views needs the adjoining cliff/rock actor inspection as well; these five beach/bottom components alone do not establish the brown seam cause.')
(H/'home-edge-analysis.json').write_text(json.dumps(summary,indent=2));print(summary)

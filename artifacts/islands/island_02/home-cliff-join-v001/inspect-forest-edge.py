"""Offline follow-up inventory only; does not edit the source or native scene."""
from pathlib import Path
import json,gzip,hashlib,collections,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
d=np.load(H/'wall-upper.npz');v=d['vertices'];f=d['triangles'];m=d['material_indices'];rim=np.intersect1d(np.unique(f[m==0]),np.unique(f[m==1]));assert len(rim)>100;tree=cKDTree(v[rim,:2]);world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));rows=[]
for ap,a in world['actors'].items():
 for cp,c in a['components'].items():
  poses=c.get('instance_local_transforms') or []
  if not poses or not c.get('observable_render_eligible'):continue
  assert np.allclose(c['world_transform'],[0,0,0,0,0,0,1,1,1,1]),cp
  for i,p in enumerate(poses):
   point=np.array([p[0],-p[1],p[2]])/100;angle=np.degrees(np.arctan2(point[1]-195.25,point[0]));dist,ix=tree.query(point[:2]);near=v[rim[ix]]
   if not (point[0]>150 and 10<=angle<=40 and dist<=12 and abs(point[2]-near[2])<15):continue
   rows.append(dict(actor=ap,component=cp,index=i,label=a['label'],mesh=c['mesh'],source_position_m=point.tolist(),angle_deg=float(angle),soil_rock_boundary_distance_xy_m=float(dist),boundary_z_difference_m=float(point[2]-near[2])))
counts=collections.Counter(x['mesh'].split('/')[-1].split('.')[0] for x in rows)
result=dict(result='OFFLINE_VISIBLE_FOREST_EDGE_INVENTORY',source_geometry_sha256=sha(H/'wall-upper.npz'),world_sha256=sha(H/'world-after.json.gz'),scope='Visible instances in larger eastern forest edge, angle10–40 degrees, within12m in XY of the soil/rock material boundary. This geometric selection is a planning aid, not root-contact or visual acceptance.',instances=len(rows),mesh_counts=dict(counts),rows=rows,next='After fresh native ownership, inspect a small matched-view sector and adapt compact-island shrubs/groundcover into irregular rooted pockets. Preserve canopy and avoid blanket scatter or broad clearings.',native_or_source_mutations=False)
(H/'forest-edge-inventory.json').write_text(json.dumps(result,indent=2)+'\n');print({'selected_instances':len(rows),'mesh_counts':dict(counts)})

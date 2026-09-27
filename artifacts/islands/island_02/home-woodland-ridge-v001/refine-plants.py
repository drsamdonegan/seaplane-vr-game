"""Use actual native rock contacts to preserve supported smaller vegetation."""
from pathlib import Path
import json,copy
import numpy as np
from scipy.spatial.transform import Rotation
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'plant-survey.json');p=read(H/'proposal.json');groups=[];moves=[];removed=[]
for cp,meta in s['components'].items():
 rows=[r for r in s['rows'] if r['component']==cp and r['intersects']]
 if not rows:continue
 assert meta['custom_floats']==0 and meta['custom_data']==[]
 c=meta['before'];before=c['instance_local_transforms'];after=copy.deepcopy(before);drop=[];ct=c['world_transform']
 for row in rows:
  hit=row['rock_hit']
  if hit['impact_normal'][2]<.75:drop.append(row['index']);removed.append(row);continue
  world=np.array(hit['impact_point_cm']);world[2]-=18
  local=Rotation.from_quat(ct[3:7]).inv().apply(world-np.array(ct[:3]))/np.array(ct[7:]);after[row['index']][:3]=local.tolist()
  moves.append(dict(**row,after_world_cm=world.tolist(),after_local=after[row['index']],root_embed_cm=18))
 keep=[i for i in range(len(before)) if i not in drop]
 groups.append(dict(actor=meta['actor'],component=cp,mesh=c['mesh'],materials=c['materials'],component_transform=ct,before=before,after=[after[i] for i in keep],retained_source_indices=keep,custom_floats=0,custom_before=[],custom_after=[]))
p.update(small_plant_groups=groups,small_plant_moves=moves,small_plants_removed=removed,collision_strategy='Existing immutable complex-as-simple static rock collision; BlockAll without simulation')
out=H/'proposal02.json';assert not out.exists();out.write_text(json.dumps(p,indent=2));print(json.dumps(dict(groups=len(groups),small_plant_moves=len(moves),small_plants_removed=len(removed))))

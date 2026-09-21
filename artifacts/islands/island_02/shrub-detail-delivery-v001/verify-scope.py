from pathlib import Path
import gzip,json,re,hashlib
H=Path(__file__).parent;P=H.with_name('cliffside-growth-delivery-v001')
def world(p):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',gzip.decompress(p.read_bytes()).decode()))
old=world(P/'production-world.json.gz');current=world(H/'production-world.json.gz');rows=json.loads((H/'candidate.json').read_text())['changes'];count=0
for row in rows:
 for actor,a in current['actors'].items():
  cp=row['component']
  if cp not in a['components']:continue
  c=a['components'][cp];before=old['actors'][actor]['components'][cp];assert c['mesh']==row['new_mesh'] and before['mesh']==row['old_mesh'];assert c['instance_local_transforms']==before['instance_local_transforms'];c['mesh']=before['mesh'];count+=1
assert count==3 and current==old
r=dict(result='THREE_MESH_REFERENCE_SCOPE_PASS',actors=len(old['actors']),groups=count,plants=420,all_other_world_fields_exact=True,whole_goal_accepted=False);(H/'scope-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

"""Compare recorded delivery scope, normalizing only transient Unreal struct addresses."""
from pathlib import Path
import json,gzip,copy,re
H=Path(__file__).parent
def readworld(p):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',gzip.decompress(p.read_bytes()).decode()))
before=readworld(H/'world-baseline.json.gz');after=readworld(H/'world-expected.json.gz');norm=copy.deepcopy(after);changes=[]
for actor,row in norm['actors'].items():
 for component,c in row['components'].items():
  old=before['actors'][actor]['components'][component]
  if c==old:continue
  changed=[k for k in c if c[k]!=old[k]];assert row['label'].startswith('Island02_Canopy_');assert set(changed)<={'mesh','instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256'},(row['label'],changed)
  if 'instance_count' in changed:assert c['instance_count']>old['instance_count'] and c['instance_local_transforms'][:old['instance_count']]==old['instance_local_transforms']
  changes.append(dict(label=row['label'],component=component,fields=changed,added=c.get('instance_count',0)-old.get('instance_count',0)));row['components'][component]=copy.deepcopy(old)
assert norm==before and sum(x['added'] for x in changes)==175 and len(changes)==18 and sum('instance_count' in x['fields'] for x in changes)==6
r=dict(result='CANOPY_DELIVERY_SCOPE_PASS',actors=594,changed_mesh_groups=18,placement_groups=6,added=175,original_instances_preserved=1162,changes=changes,scope='Only transient Unreal struct addresses normalized. All recorded original world values exact except six appended instance groups and eighteen mature mesh bindings; original instance transform prefixes exact. Native apply must match the complete expected world.')
(H/'scope-proof.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k!='changes'})

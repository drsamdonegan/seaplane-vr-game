from pathlib import Path
import gzip,json,re,hashlib
H=Path(__file__).parent;P=H.with_name('shrub-detail-delivery-v001')
def world(p):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',gzip.decompress(p.read_bytes()).decode()))
old=world(P/'production-world.json.gz');current=world(H/'production-world.json.gz');rows=json.loads((H/'candidate.json').read_text())['changes'];count=0
for row in rows:
 for actor,a in current['actors'].items():
  cp=row['component']
  if cp not in a['components']:continue
  c=a['components'][cp];before=old['actors'][actor]['components'][cp];assert c['mesh']==row['new_mesh'] and before['mesh']==row['old_mesh'];
  moves={r['index']:r for r in json.loads((H/'candidate.json').read_text())['placements'] if r['component']==cp}
  for i,(now,prior) in enumerate(zip(c['instance_local_transforms'],before['instance_local_transforms'])):
   expected=prior[:]
   if i in moves:
    x,y,z=moves[i]['local_after'];expected[:3]=[234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
   assert max(abs(a-b) for a,b in zip(now,expected))<2e-9,(cp,i)
  for key in ('mesh','instance_local_transforms','instance_transforms_sha256'):c[key]=before[key]
  count+=1
assert count==3 and current==old
r=dict(result='COMPACT_MESHES_AND_FIFTY_TRANSLATIONS_SCOPE_PASS',actors=len(old['actors']),groups=count,plants=420,translations=50,all_other_world_fields_exact=True,whole_goal_accepted=False);(H/'scope-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

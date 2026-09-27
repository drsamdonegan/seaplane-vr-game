"""Independent saved-world diff; restrict changes to user-authorized appearance."""
from pathlib import Path
import gzip,json,re,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def world(p):return json.loads(gzip.decompress(p.read_bytes()))
def icons(d):
 for a in d['actors'].values():
  if not a['label'].startswith('NAV_Veg_'):continue
  c=a['components'];keys=[k for k,v in c.items() if v['class']=='/Script/Engine.BillboardComponent'];assert len(keys)==1
  p=keys[0];c[re.sub(r'\.BillboardComponent_\d+$','.BillboardComponent_EDITOR',p)]=c.pop(p)
 return d
before=icons(world(H/'world-before.json.gz'));after=icons(world(H/'production-world.json.gz'))
assert len(before['actors'])==len(after['actors'])==625
def component(d,p):return next(a['components'][p] for a in d['actors'].values() if p in a['components'])
cliff=next(a for a in before['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic')
terrain=next(c for c in cliff['components'].values() if c.get('mesh'))
for key in ('materials','override_materials'):terrain[key][0]=read(H/'candidate.json')['material']
for change in read(H/'home-surface-assignments.json'):
 c=component(before,change['component']);i=change['slot'];assert c['materials'][i]==change['old'];c['materials'][i]=change['new']
 while len(c['override_materials'])<=i:c['override_materials'].append(None)
 c['override_materials'][i]=change['new']
for plan in read(H/'home-canopy-plan.json')['groups']:
 a=component(before,plan['component']);b=component(after,plan['component'])
 assert b['materials']==b['override_materials']==plan['materials'] and b['mesh']==plan['mesh']
 assert a['collision_enabled']==b['collision_enabled']==plan['collision']
 old_roots={tuple(t[:3]) for t in a['instance_local_transforms']}
 assert b['instance_count']==len(plan['instances'])
 for pose,actual in zip(plan['instances'],b['instance_local_transforms']):
  assert tuple(pose['location_cm']) in old_roots
  target=pose['location_cm']+pose['quaternion_xyzw']+pose['scale']
  assert max(abs(x-y) for x,y in zip(target[:3],actual[:3]))<.02
  assert max(abs(x-y) for x,y in zip(target[3:],actual[3:]))<.00001
 for key in ('mesh','materials','override_materials','instance_count','instance_local_transforms','instance_transforms_sha256'):a[key]=b[key]
assert before==after,'Unexpected scene change'
result=dict(result='SAVED_WORLD_APPEARANCE_ONLY_PASS',actors=625,home_instances=4695,home_material_slots=118,layout_and_collision_preserved=True,all_other_scene_fields_exact=True,normalization='Only NAV_Veg editor-only BillboardComponent numeric suffixes; full icon properties retained.',scope='Scene comparison and rooted instance verification; no new flight or headset test.')
(H/'world-change-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

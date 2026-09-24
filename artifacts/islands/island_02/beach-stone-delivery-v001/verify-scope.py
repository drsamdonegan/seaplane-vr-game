"""Check the saved full-world difference against the reviewed six-reference change."""
from pathlib import Path
import gzip,json,copy,hashlib
H=Path(__file__).parent;P=H.with_name('beach-light-delivery-v001');S=H.with_name('beach-limestone-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def world(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=world(P/'production-world.json.gz');after=world(H/'production-world.json.gz');expected=copy.deepcopy(before)
meshes={x['variant']:x['mesh'] for x in read(S/'import02-proof.json')['meshes']};rows=[];instances=0
for actor,a in expected['actors'].items():
 if a['label'].startswith('Island02_Dressing_pebble_'):
  for cp,c in a['components'].items():
   if c.get('mesh'):
    rows.append(dict(actor=a['label'],component=cp,old=c['mesh'],new=meshes[a['label'][-1]]));c['mesh']=meshes[a['label'][-1]];instances+=c['instance_count']
 if a['label']=='Island02_Continuous69_Diagnostic':
  c=next(c for c in a['components'].values() if c.get('mesh'))
  for i in (1,3):
   path=read(S/'contact-candidate.json')['material'];rows.append(dict(actor=a['label'],slot=i,old=c['materials'][i],new=path))
   for key in ('materials','override_materials'):c[key][i]=path
assert after==expected and len(after['actors'])==625 and instances==1855 and len(rows)==6
saved=read(H/'production-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
assert sha(H/'JourneyBeforeBeachStones.umap.rollback')==read(P/'production-manifest.json')['map_sha256']
for row in read(H/'candidate.json')['packages']:assert sha(R/row['path'])==row['sha256']
result=dict(result='EXACT_SIX_REFERENCE_WORLD_CHANGE',actors=625,stone_instances=instances,changes=rows,all_other_observed_fields_exact=True,rollback_verified=True,whole_goal_accepted=False)
(H/'scope-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(result=result['result'],actors=625,stone_instances=instances)))

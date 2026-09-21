"""Independently verify all instance entries and every other saved scene field."""
from pathlib import Path
import gzip,json,copy,hashlib
H=Path(__file__).parent;P=H.with_name('beach-stone-delivery-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def world(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=world(P/'production-world.json.gz');after=world(H/'production-world.json.gz');normalized=copy.deepcopy(after);rows=read(H/'candidate.json')['placements'];groups={};changes=[];maximum=0.
for row in rows:groups.setdefault(row['component'],{})[row['index']]=row
for actor,a in normalized['actors'].items():
 for cp,c in a['components'].items():
  if cp not in groups:continue
  old=before['actors'][actor]['components'][cp];assert c['instance_count']==old['instance_count']
  for i,(actual,original) in enumerate(zip(c['instance_local_transforms'],old['instance_local_transforms'])):
   expected=list(original)
   if i in groups[cp]:
    r=groups[cp][i];expected[7:]=[v*.55 for v in original[7:]];expected[2]-=r['contact_sink_m']*100;changes.append(dict(component=cp,index=i,before=original,after=actual))
   else:assert actual==original,(cp,i,'Unselected pose changed')
   error=max(abs(x-y) for x,y in zip(actual,expected));maximum=max(maximum,error);assert len(actual)==10 and error<1e-10,(cp,i)
  for key in ('instance_local_transforms','instance_transforms_sha256'):c[key]=old[key]
assert normalized==before and len(changes)==23 and len(after['actors'])==625
saved=read(H/'production-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert sha(H/'JourneyBeforeCliffsideGrowth.umap.rollback')==read(P/'production-manifest.json')['map_sha256'];c=read(H/'candidate.json');assert sha(Path(c['source']))==c['source_sha256']
r=dict(result='EXACT_REVIEWED23_TREE_SCOPE',actors=625,changes=changes,maximum_transform_error=maximum,all_other_observed_fields_exact=True,rollback_verified=True,whole_goal_accepted=False);(H/'scope-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='changes'}))

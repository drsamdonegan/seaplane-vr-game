"""Retain rejected trial evidence without changing production content."""
from pathlib import Path
import json, hashlib, shutil, math
H=Path(__file__).parent; R=H.parents[3]; B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
A=R/'docs/audits/new-island/2026-09-21-passage-slope-native'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert read(B/'aaa87-close-1/result.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
raw=[]
for folder in sorted(B.glob('aaa87-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw)
observed=read(H/'collision-observed.json');deltas=[]
for i,(a,b) in enumerate(zip(*observed['paired_hits'])):
 if a!=b:
  fields={}
  for k in a:
   if k in ('face_index','element_index','serialized_hit_result') or a[k]==b[k]:continue
   av,bv=a[k],b[k]
   if isinstance(av,(float,int)) and not isinstance(av,bool):fields[k]=dict(before=av,after=bv,absolute_delta=abs(av-bv))
   elif isinstance(av,list) and len(av)==len(bv) and all(isinstance(v,(float,int)) for v in av+bv):fields[k]=dict(before=av,after=bv,euclidean_delta=math.dist(av,bv))
   else:fields[k]=dict(before=av,after=bv)
  if fields:deltas.append(dict(index=i,ray=observed['controls'][i],fields=fields))
write(H/'collision-review.json',dict(result='UNACCEPTED_EXACT_CONTROL_COMPARISON_FAILED',pairs=51,source_support_rays=240,maximum_source_error_cm=observed['maximum_source_error_cm'],changed_controls=deltas,scope='No tolerance was weakened. The candidate is rejected visually and is not production. This is not a full aircraft sweep or played route.'))
A.mkdir(exist_ok=True)
views=[('aaa87-entrance-original-1','entrance'),('aaa87-entrance-candidate-1','entrance'),('aaa87-center-candidate-1','center'),('aaa87-dry-original-1','entrance'),('aaa87-dry-candidate-1','entrance'),('aaa87-restored-coast-1','coast')]
viewed=[]
for run,name in views:
 p=B/run/(name+'.png');q=A/(run+'-'+name+'.png');shutil.copyfile(p,q)
 viewed.append(dict(path=q.relative_to(R).as_posix(),sha256=sha(q),inspected=True))
write(A/'viewed-images.json',viewed)
for run in ('aaa87-collision-1','aaa87-collision-2','aaa87-restored-reload-1','aaa87-close-1'):
 shutil.copyfile(B/run/'result.json',A/(run+'-result.json'))
native=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/PassageSlope_V1Trial'
packages=[dict(path=p.relative_to(R).as_posix(),size=p.stat().st_size,sha256=sha(p)) for p in sorted(native.glob('*.uasset'))]
assert len(packages)==9
write(H/'native-packages.json',dict(result='SAVED_UNASSIGNED_TRIAL_PACKAGES',packages=packages))
print(json.dumps(dict(images=len(viewed),raw_files=len(raw),packages=len(packages),package_bytes=sum(p['size'] for p in packages),changed_controls=len(deltas),max_source_error_cm=observed['maximum_source_error_cm'])))

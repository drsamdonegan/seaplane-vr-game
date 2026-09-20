from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-arrival-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2))
baseline=read(H/'baseline.json');protected=read(H/'protected-before.json')
for row in protected:assert sha(R/row['path'])==row['sha256'],row['path']
for row in baseline['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
saved=baseline['saved'];content=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'
assert sha(content/'L_IslandJourney_V1.umap')==saved['map_sha256']
assert sha(content/'L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
assert read(B/'aaa56-arrival-review-close-1/result.json')['result']=='ARRIVAL_REVIEW_CLOSED'
runs=[];images=[]
for kind,frames in [('approach',[3,15,27,39,46]),('arrival',[3,29,54]),('orbit',[5,27,48,68,84])]:
 run='aaa56-'+kind+'-motion-1';result=read(B/run/'result.json');receipt=read(H/(run+'-complete.json'))
 assert result['result']==receipt['result']=='ARRIVAL_REVIEW1_MOTION_RESTORED'
 assert len(list((B/run).glob('native-*.png')))==receipt['frames']
 runs.append(dict(run=run,frames=receipt['frames'],moving_seconds=result['moving_seconds'],scope=result['scope']))
 for n in frames:
  p=B/run/f'native-{n:03d}.png';dst=A/(run+'-'+p.name);assert not dst.exists();shutil.copy2(p,dst)
  images.append(dict(source=str(p),file=dst.name,sha256=sha(dst),actually_viewed=True))
write(H/'visual-review.json',dict(result='INTEGRATED_ARRIVAL_REVIEWED',runs=runs,viewed=images,scene_changed=False,whole_goal_accepted=False))
write(H/'protected-after.json',dict(result='EXACT',protected=len(protected),external=len(baseline['external_files']),map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],selectors=baseline['selectors']))
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[]
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa56-*')) if p.is_dir()]
folders += [('controls/aaa56-arrival-review-native-1',R/'gates/mcp/aaa56-arrival-review-native-1')]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA56_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
print(json.dumps(dict(raw_records=len(entries),motion_frames=sum(r['frames'] for r in runs),actually_viewed=len(images),protected=len(protected),external=len(baseline['external_files']))))

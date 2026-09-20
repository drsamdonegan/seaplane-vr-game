from pathlib import Path
import json,gzip,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('entrance-delivery-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'baseline.json').exists()
b=read(P/'baseline.json');b.update(saved=read(P/'saved-manifest.json'),parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='NO_PROGRESS: restated delivered jetty; no blocker exists')
pins=read(P/'protected-before.json')
for p,digest in b['saved']['new_packages'].items():pins.append(dict(path='unreal/SeaplaneVR/Content/'+p,sha256=digest))
for p in ['SeaplaneVR/Maps/L_IslandJourney_V1.umap','SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset']:
 f=R/'unreal/SeaplaneVR/Content'/p;pins.append(dict(path=f.relative_to(R).as_posix(),sha256=sha(f)))
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],p
(H/'baseline.json').write_text(json.dumps(b,indent=2));(H/'protected-before.json').write_text(json.dumps(pins,indent=2))
(H/'world-baseline.json.gz').write_bytes((P/'world-candidate.json.gz').read_bytes())
world=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));groups=[]
for actor,a in world['actors'].items():
 if not a['label'].startswith('Island02_Canopy_'):continue
 for component,c in a['components'].items():
  if 'instance_count' not in c:continue
  groups.append(dict(actor=actor,component=component,label=a['label'],mesh=c['mesh'],materials=c['materials'],transforms=c['instance_local_transforms']))
assert len(groups)==21 and sum(len(g['transforms']) for g in groups)==1162
(H/'groups.json').write_text(json.dumps(groups,indent=2));print(dict(groups=21,plants=1162,protected=len(pins),parent=b['parent']))

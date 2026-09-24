from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-exit-v002')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA60 local optics prototypes and retained atlas coverage lead; no replacement promoted')
assert b['parent']=='5952397fb19ac45cbd612eaf83721dd6f16948b3'
pins=read(P/'protected-before.json')
for p,d in read(P/'controls-verified.json')['packages'].items():pins.append(dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d,category='AAA60 saved prototype/control'))
for row in pins+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for name,data in [('baseline.json',b),('protected-before.json',pins)]:
 assert not (H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
(H/'world-baseline.json.gz').write_bytes((P/'world-baseline.json.gz').read_bytes())
print(json.dumps(dict(protected=len(pins),external=len(b['external_files']),parent=b['parent'])))

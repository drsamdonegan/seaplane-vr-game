from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-delivery-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA58 saved/reopened/packaged Exterior04Live and selected verified build',saved=read(P/'saved-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors']);assert b['parent']=='38c18a43960cf99d32a7e222206c802fbaaf0a24'
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
pins={x['path']:x for x in read(P/'protected-before.json')}
for name,digest in b['saved']['new_packages'].items():
 path='unreal/SeaplaneVR/Content/'+name;assert sha(R/path)==digest;pins[path]=dict(path=path,sha256=digest,category='AAA57 trial preserved')
(H/'baseline.json').write_text(json.dumps(b,indent=2));(H/'protected-before.json').write_text(json.dumps(list(pins.values()),indent=2));(H/'world-baseline.json.gz').write_bytes((P/'world-candidate.json.gz').read_bytes())
for name in ('motion.py','motion-configs.json','capture-motion.py'):(H/name).write_text((P/name).read_text(encoding='utf-8-sig').replace('WATER_DELIVERY1_','WATER_EXIT1_'))
s=(R/'gates/mcp/aaa58-water-delivery-native-2/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa58-water-delivery-native-2','aaa59-water-exit-native-1').replace('scratch/aaa58','scratch/aaa59').replace('9c07eb2f93ffed29b3b0fc625667d941f636c4dd',b['parent']);(R/'gates/mcp/aaa59-water-exit-native-1/launch.ps1').write_text(s)
print(json.dumps(dict(result='AAA58_BASELINE_PINNED',protected=len(pins),external=len(b['external_files']))))

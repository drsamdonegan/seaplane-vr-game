from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coast-column-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
assert not (H/'baseline.json').exists()
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
b['unrelated']={p:sha(R/p) for p in subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines()}
write(H/'baseline.json',b)
pins=read(P/'protected-before.json')
pins.extend(dict(path='unreal/SeaplaneVR/Content/'+k,sha256=v) for k,v in read(P/'assets-verified-12600.json')['packages'].items())
write(H/'protected-before.json',pins)
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();needle="    if mode.startswith('COAST_COLUMN1_'):";assert s.count(needle)==1
s=s.replace(needle,"    if mode.startswith('BEACH_INTEGRATION1_'):\n        sub='beach-integration-v001';mode=mode.removeprefix('BEACH_INTEGRATION1_')\n    elif mode.startswith('COAST_COLUMN1_'):");p.write_text(s,encoding='utf-8')
g=R/'gates/mcp/aaa73-beach-integration-native-1';g.mkdir()
s=(R/'gates/mcp/aaa72-coast-column-native-1/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa72-coast-column-native-1','aaa73-beach-integration-native-1').replace('scratch/aaa72','scratch/aaa73').replace('c34076013ae9af1ee4087658d8e469f0435cd9ce',b['parent'])
(g/'launch.ps1').write_text(s,encoding='utf-8')

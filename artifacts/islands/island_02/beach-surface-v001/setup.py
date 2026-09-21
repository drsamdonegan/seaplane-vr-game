from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=R/'artifacts/islands/island_02/beach-surface-v001';P=H.with_name('sunlight-delivery-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA97 sheltered water integrated, packaged and selected',saved=read(P/'production-manifest.json'))
for row in b['selectors']:row['sha256']=sha(Path(row['config']))
for name,digest in b['unrelated'].items():assert sha(R/name)==digest
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n',encoding='utf-8')
v=read(R/'scripts/game/new_island_art_views.json')['views'];v.update(read(P/'views.json'));v['beach_detail']={'position':[-14,233,2.3],'target':[-28,237,0.65]}
(H/'views.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
s=(P/'launch-owned.ps1').read_text(encoding='utf-8').replace('aaa97-sunlight-delivery','aaa98-beach-surface').replace('aaa96-lagoon-sunlight','aaa97-sunlight-delivery');(H/'launch-owned.ps1').write_text(s,encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();s=s.replace("    if mode.startswith('SUNLIGHT_DELIVERY1_'):","    if mode.startswith('BEACH_SURFACE1_'):\n        sub='beach-surface-v001';mode=mode.removeprefix('BEACH_SURFACE1_')\n    elif mode.startswith('SUNLIGHT_DELIVERY1_'):");p.write_text(s,encoding='utf-8')

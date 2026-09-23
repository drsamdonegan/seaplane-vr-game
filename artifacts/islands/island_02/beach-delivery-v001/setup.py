from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-output-v001')
for name in ('native-pilot.py','material-study.py','cost.py','run-cost.py','views.json','ShallowBlend01.json'):
 s=(P/name).read_text()
 if name=='native-pilot.py':s=s.replace('_island02_beach_output1','_island02_beach_delivery1').replace('aaa175-beach-output-native-','aaa176-beach-delivery-native-')
 if name=='cost.py':
  s=s.replace("['shore_float','bank_overhead']","['bank_overhead']").replace('capture_frames=240','capture_frames=900').replace('warmup_seconds=3','warmup_seconds=5').replace(">=3:",">=5:").replace('FRAMES=240','FRAMES=900')
 if name=='run-cost.py':s=s.replace('BEACH_OUTPUT1_','BEACH_DELIVERY1_').replace('aaa175','aaa176').replace('qualified-cost','long-overhead-cost')
 (H/name).write_text(s)
b=json.loads((P/'baseline.json').read_text());b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous']='AAA175';(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_bytes();needle=b"    if mode.startswith('BEACH_OUTPUT1_'):";assert s.count(needle)==1
s=s.replace(needle,b"    if mode.startswith('BEACH_DELIVERY1_'):\n        sub='beach-delivery-v001';mode=mode.removeprefix('BEACH_DELIVERY1_')\n    elif mode.startswith('BEACH_OUTPUT1_'):");p.write_bytes(s)
p=R/'docs/goals/GAME-STATE.md';s=p.read_bytes();needle=b'**AAA175 -';idx=s.index(needle);s=s[:idx]+b'**AAA176 WIP - qualify and deliver the reviewed shallow beach blend.**\r\nH176=artifacts/islands/island_02/beach-delivery-v001; parent48615b2a.\r\nOne overhead-only 900-frame-per-stage ABBA, then only terrain material slots1/3\r\nif timing supports delivery. Candidate exact AAA175; no shader edits. H173\r\nremains production and selected archive until verified replacement. Full NI-AAA ACTIVE.\r\n\r\n'+s[idx:];p.write_bytes(s)
print('H176 scoped baseline and longer comparison ready')

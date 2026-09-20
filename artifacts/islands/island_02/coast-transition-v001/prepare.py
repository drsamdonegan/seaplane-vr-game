from pathlib import Path
import json,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coast-depth-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (H/'baseline.json').exists()
for name in ['world-baseline.json.gz','source-manifest.json','native-fidelity.json','water-manifest.json']:shutil.copy2(P/name,H/name)
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous_turn']='PROGRESS: AAA69 optical candidate retained with fresh assets, coast motion and ABAB timing evidence.';write(H/'baseline.json',b)
pins=read(P/'protected-before.json');pins.extend(dict(path='unreal/SeaplaneVR/Content/'+k,sha256=v,category='aaa69-depth-trials') for k,v in read(P/'assets-verified-16344.json')['packages'].items());write(H/'protected-before.json',pins)
s=(P/'native-pilot.py').read_text(encoding='utf-8').replace('_island02_coast_depth1','_island02_coast_transition1').replace('aaa69-coast-depth-native-','aaa70-coast-transition-native-')
s=s.replace("p['review_cameras_local_m']=dict(aerial=", "p['review_cameras_local_m']=dict(west=dict(position=[-255,150,65],target=[-120,145,-3]),east=dict(position=[255,145,65],target=[125,145,-3]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),north=dict(position=[0,405,90],target=[0,285,-3]),aerial=")
(H/'native-pilot.py').write_text(s,encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text(encoding='utf-8');needle="    if mode.startswith('COAST_DEPTH1_'):";assert s.count(needle)==1;s=s.replace(needle,"    if mode.startswith('COAST_TRANSITION1_'):\n        sub='coast-transition-v001';mode=mode.removeprefix('COAST_TRANSITION1_')\n    elif mode.startswith('COAST_DEPTH1_'):");p.write_text(s,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA69 —');s=s[:i]+'''**AAA70 in progress — wider coast/entrance comparison.**
Previous turn890b1c15 was PROGRESS. Initial process inventory: no authoring owner.
Coast-transition-v001 compares production and CoastExtinction02 on fresh west/east/
north/entrance views. Original production and all prior trial packages protected.

'''+s[i:];p.write_text(s,encoding='utf-8')

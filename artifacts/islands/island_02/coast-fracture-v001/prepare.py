from pathlib import Path
import json,shutil,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coast-transition-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'baseline.json').exists()
for name in ['world-baseline.json.gz','water-manifest.json','verify-native.py','motion.py','motion-configs.json']:shutil.copy2(P/name,H/name)
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous_turn']='PROGRESS: AAA70 shallower source/native shelf retained; exact collision and moving art evidence identify continuous pale collar as next defect.';write(H/'baseline.json',b)
pins=read(P/'protected-before.json');pins.extend(dict(path='unreal/SeaplaneVR/Content/'+k,sha256=v,category='aaa70-native-trials') for k,v in read(P/'assets-verified-14064.json')['packages'].items())
for name in ['DriftwoodCove_CoastShelf02.blend','SM_Island02_CoastShelf02.fbx','native-expectations.npz']:
 pins.append(dict(path=(P/name).relative_to(R).as_posix(),sha256=sha(P/name),category='aaa70-source-rollback'))
write(H/'protected-before.json',pins)
s=(P/'native-pilot.py').read_text(encoding='utf-8').replace('_island02_coast_transition1','_island02_coast_fracture1').replace('aaa70-coast-transition-native-','aaa71-coast-fracture-native-').replace('CoastTransition_V1Trial','CoastFracture_V1Trial').replace('CoastShelf02','CoastShelf03')
(H/'native-pilot.py').write_text(s,encoding='utf-8')
s=(P/'capture-motion.py').read_text(encoding='utf-8').replace('COAST_TRANSITION1_','COAST_FRACTURE1_');(H/'capture-motion.py').write_text(s,encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text(encoding='utf-8');needle="    if mode.startswith('COAST_TRANSITION1_'):";assert s.count(needle)==1;s=s.replace(needle,"    if mode.startswith('COAST_FRACTURE1_'):\n        sub='coast-fracture-v001';mode=mode.removeprefix('COAST_FRACTURE1_')\n    elif mode.startswith('COAST_TRANSITION1_'):");p.write_text(s,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA70 —');s=s[:i]+'''**AAA71 in progress — fractured submerged limestone.**
Previous turn e3b6d750 was PROGRESS. Initial process inventory has no authoring owner.
Coast-fracture-v001 varies the shallow bench into connected fractured ledges and
deeper pockets. Preserve above-water terrain, navigation, prior sources and launchers.

'''+s[i:];p.write_text(s,encoding='utf-8')

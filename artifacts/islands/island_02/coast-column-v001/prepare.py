from pathlib import Path
import json,shutil,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coast-fracture-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'baseline.json').exists()
for name in ['world-baseline.json.gz','water-manifest.json','source-manifest.json','native-fidelity.json','motion.py','motion-configs.json','capture-motion.py','perf.py','collision-samples.json']:shutil.copy2(P/name,H/name)
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous_turn']='PROGRESS: AAA71 sculpted verified shelf03, identified shelf lit patch independently from water and measured geometry plus water cost.';write(H/'baseline.json',b)
pins=read(P/'protected-before.json');pins.extend(dict(path='unreal/SeaplaneVR/Content/'+k,sha256=v,category='aaa71-native-trials') for k,v in read(P/'assets-verified-23872.json')['packages'].items())
for name in ['DriftwoodCove_CoastShelf03.blend','SM_Island02_CoastShelf03.fbx','native-expectations.npz']:pins.append(dict(path=(P/name).relative_to(R).as_posix(),sha256=sha(P/name),category='aaa71-source-rollback'))
write(H/'protected-before.json',pins)
s=(P/'native-pilot.py').read_text(encoding='utf-8').replace('_island02_coast_fracture1','_island02_coast_column1').replace('aaa71-coast-fracture-native-','aaa72-coast-column-native-')
s=s.replace("            if mode=='IMPORT':", "            if mode=='PREPARE':\n                r.update(runpy.run_path(str(H/'water.py'))['prepare'](N,s,out))\n            elif mode=='IMPORT':\n                raise AssertionError('This pass reuses the protected Shelf03; do not import geometry')\n")
s=s.replace("(content/'SeaplaneVR/Islands/Island02/CoastFracture_V1Trial').glob('*.uasset')", "(content/'SeaplaneVR/Islands/Island02/CoastColumn_V1Trial').glob('*.uasset')")
(H/'native-pilot.py').write_text(s,encoding='utf-8')
p=H/'capture-motion.py';p.write_text(p.read_text().replace('COAST_FRACTURE1_','COAST_COLUMN1_'),encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text(encoding='utf-8');needle="    if mode.startswith('COAST_FRACTURE1_'):";assert s.count(needle)==1;s=s.replace(needle,"    if mode.startswith('COAST_COLUMN1_'):\n        sub='coast-column-v001';mode=mode.removeprefix('COAST_COLUMN1_')\n    elif mode.startswith('COAST_FRACTURE1_'):");p.write_text(s,encoding='utf-8')
s=(H.with_name('coast-shelf-v001')/'prepare-atlas.py').read_text().replace("np.load(H/'native-expectations.npz')", "np.load(H.with_name('coast-fracture-v001')/'native-expectations.npz')").replace("sha(H/'native-expectations.npz')", "sha(H.with_name('coast-fracture-v001')/'native-expectations.npz')").replace('T_CoastShelf01_Bathymetry','T_CoastShelf03_Bathymetry').replace('native-verified apron','native-verified fractured shelf03');(H/'prepare-atlas.py').write_text(s,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA71 —');s=s[:i]+'''**AAA72 in progress — actual fractured shelf column depth.**
Previous c3407601 was PROGRESS. Fresh inventory has no owner. Reuse exact shelf03;
derive depth from its verified triangles and retained production atlas. Inspect actual
entrance/coast before deciding whether optical integration improves. No cliff edit.

'''+s[i:];p.write_text(s,encoding='utf-8')
g=R/'gates/mcp/aaa72-coast-column-native-1';g.mkdir();s=(R/'gates/mcp/aaa71-coast-fracture-native-1/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa71-coast-fracture-native-1','aaa72-coast-column-native-1').replace('e3b6d750365262415e65fdd7cf0238b244d574bd',b['parent']).replace('scratch/aaa71','scratch/aaa72');(g/'launch.ps1').write_text(s,encoding='utf-8')

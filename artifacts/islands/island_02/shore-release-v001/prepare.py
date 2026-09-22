from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('shore-delivery-v002');B=H.with_name('canopy-distance-delivery-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
assert not (H/'baseline.json').exists()
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert b['parent']=='a62ca73d56cca10654bdab74c40ea0e5a407869d';b['previous_turn']='AAA144 integrated candidate qualified; production save/package next'
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
assets={**b['saved']['packages'],**read(P/'candidate-packages.json')['packages'],**read(P/'lod-saved.json')['packages']}
for p,d in assets.items():assert sha(R/p)==d,p
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==b['saved'][key]
source=read(P/'source-manifest.json');assert sha(Path(source['source']))==source['sha256']
write(H/'baseline.json',b)
write(H/'preservation-prepromotion.json',dict(result='INTEGRATED_PRESERVATION_PASS',packages=assets,unrelated=19,external=31,selectors=2,source=source['sha256'],prior_audit=dict(path=str(P/'preservation.json'),sha256=sha(P/'preservation.json')),whole_goal_accepted=False))
for name in ['candidate-native.py','water-native.py','group.json','source-manifest.json','export-manifest.json','water-inspection.json','water-manifest.json','depth-balance-manifest.json','stone-mapping.json','native-fidelity-review.json','color-fidelity.json','views.json']:
 shutil.copyfile(P/name,H/name)
t=(P/'launch-owned.ps1').read_text().replace('aaa144-shore-integration-native','aaa145-shore-release-native').replace('aaa143-shore-edge-native-1','aaa144-shore-integration-native-2');(H/'launch-owned.ps1').write_text(t,encoding='utf-8')
for name in ['build-owned.ps1','capture-runtime.ps1','prepare-runtime.py','summarize-runtime.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','select-build.py','verify-selection.py']:
 t=(B/name).read_text(encoding='utf-8').replace('new-island-canopy-distance-1','new-island-shore-release-1').replace('aaa138-canopy','aaa145-shore');(H/name).write_text(t,encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';t=p.read_bytes();old=b"    if mode.startswith('SHORE_DELIVERY2_'):";assert t.count(old)==1 and b'SHORE_RELEASE1_' not in t
p.write_bytes(t.replace(old,b"    if mode.startswith('SHORE_RELEASE1_'):\r\n        sub='shore-release-v001';mode=mode.removeprefix('SHORE_RELEASE1_')\r\n    elif mode.startswith('SHORE_DELIVERY2_'):"))
print('Baseline exact; unique production stage and router prepared.')

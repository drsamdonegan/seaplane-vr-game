from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');pins=read(H/'protected-before.json');content=R/'unreal/SeaplaneVR/Content'
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for key,file in [('map_sha256','L_IslandJourney_V1.umap'),('built_data_sha256','L_IslandJourney_V1_BuiltData.uasset')]:assert sha(content/'SeaplaneVR/Maps'/file)==b['saved'][key]
a=read(H/'assets-verified-19752.json');z=read(H/'assets-verified-17552.json');assert a['packages']==z['packages'] and a['candidates']==z['candidates']==4
for p,d in z['packages'].items():assert sha(content/p)==d,p
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -in @('blender','UnrealEditor') } | Select-Object -ExpandProperty Id"],text=True).strip()
source=read(H/'source-manifest.json');assert sha(Path(source['source']))==source['source_sha256'];assert sha(Path(b['saved']['source_file']))==b['saved']['source_sha256']
r=dict(result='APRON_TRIAL_PRESERVATION_PASS',protected=len(pins),external=len(b['external_files']),selectors=len(b['selectors']),trial_packages=len(z['packages']),candidates=4,fresh_pid=17552,all_owners_released=True,production_map_unchanged=True,whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2));print(r)

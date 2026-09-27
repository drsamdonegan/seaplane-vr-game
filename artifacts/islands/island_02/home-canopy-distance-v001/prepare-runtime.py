"""Packaged scenery review only; no aircraft inputs or performance campaign."""
from pathlib import Path
import json,gzip,hashlib,math,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
B=R/'gates/journey-package/build-home-canopy-distance-1';package=read(B/'package.json');assert package['result']=='PASS'
manifest=read(H/'saved-manifest.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==manifest['map_sha256']
for p,digest in manifest['packages'].items():assert sha(R/p)==digest
world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));assets={'/Game/SeaplaneVR/Maps/L_IslandJourney_V1'}
for a in world['actors'].values():
 for c in a['components'].values():
  if c.get('mesh'):assets.add(c['mesh'].split('.')[0])
  assets.update(x.split('.')[0] for x in c.get('materials',[]) if x)
for name in ['M_HomeWater03','MI_HomeWater03','T_HomeLagoon03']:
 assets.add('/Game/SeaplaneVR/Islands/HomeCanopy_V1/'+name)
# Source proxy meshes were copied into each candidate's LOD2; they are editor
# authoring inputs, not runtime references. Require all 54 delivered assets.
runtime_assets=[p for p in manifest['packages'] if '/SM_HomeFarCrown_' not in p]
assert len(runtime_assets)==54
assets.update('/Game/'+p.split('/Content/')[1][:-7] for p in runtime_assets)
required={('SeaplaneVR/Content/'+p[6:] if p.startswith('/Game/') else 'Engine/Content/'+p[8:])+('.umap' if '/Maps/' in p else '.uasset') for p in assets if p.startswith(('/Game/','/Engine/'))}
cooked={Path(r['path']).relative_to(Path(package['cooked_root'])).as_posix():r for r in package['cooked']}
assert required<=set(cooked),sorted(required-set(cooked))
(H/'cook-verification.json').write_text(json.dumps(dict(result='CURRENT_SCENERY_COOKED',map_sha256=manifest['map_sha256'],direct_assets=len(required),required=sorted(required),package_sha256=sha(B/'package.json')),indent=2))
RUN='runtime-aaa204-scenery-1';out=R/'gates/journey-package'/RUN;store=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/RUN
assert not out.exists() and not store.exists();store.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{store}' | Out-Null"],check=True)
(out/'Binaries').mkdir();(out/'Frames').mkdir();views=read(H/'views.json');commands=['log LogCsvProfiler Warning'];records=[]
def at(f,c):commands.append('DEFER '*f+c)
at(60,'ToggleDebugCamera');at(80,'ke DebugCameraController ToggleDisplay')
for i,name in enumerate(['home_distant','home_transition','home_midrange','home_glade','small_aerial','small_beach']):
 v=views[name];p=v['position_cm'];d=[v['target_cm'][j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 cmd='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);frame=100+i*130
 at(frame,cmd);at(frame+110,'SHOT filename='+(out/'Frames'/(name+'.png')).as_posix()+' -nosuffix')
 records.append(dict(name=name,position_cm=p,rotation=rot,command=cmd,shot_frame=frame+110))
at(900,'QUIT');(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(run=RUN,views=records,package=str(B/'package.json'),package_sha256=sha(B/'package.json'),archive=package['archive'],scope='Six native packaged environment views after the home distant woodland integration. No flight tests, aircraft inputs, performance or headset qualification.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2));(H/'runtime-plan.json').write_text(json.dumps(plan,indent=2))
print('Prepared scenery review:',RUN,'direct assets:',len(required))

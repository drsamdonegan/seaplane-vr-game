from pathlib import Path
import json,hashlib,subprocess,datetime
H=Path(__file__).absolute().parent;R=H.parents[3];P=H.with_name('home-cliff-join-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'slot-acquired.json').exists()
assert subprocess.check_output(['pwsh','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
release=R/'artifacts/aircraft/warbird-v001/head-fit-native-release.json';rel=read(release);assert rel['result']=='RELEASED' and not rel['native_processes'] and rel['pending_native_calls']==0
for row in [rel['review_receipt'],rel['preserved']['journey_h230'],rel['preserved']['package_receipt']]:assert sha(Path(row['path']))==row['sha256']
delivery=read(P/'delivery.json');saved=read(P/'saved-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==delivery['map_sha256']
for row in delivery['selectors']:assert sha(Path(row['file']))==row['sha256']
for p,d in saved['packages'].items():assert sha(R/p)==d
source=read(P/'wall-source-manifest.json');assert sha(Path(source['source']))==source['sha256']
for name in ['world-after.json.gz','views.json','blender-call.py','capture.py','native-batch.py','close-blender.ps1','.gitattributes','.gitignore']:
 data=(P/name).read_bytes()
 if name.endswith('.py'):data=data.replace(b'aaa230',b'aaa231').replace(b'CLIFF_JOIN1',b'FOREST_EDGE1')
 (H/('world-baseline.json.gz' if name=='world-after.json.gz' else name)).write_bytes(data)
(H/'.gitignore').write_text((H/'.gitignore').read_text().rstrip()+'\nprotected-build-logs/\n')
(H/'dispatcher-before.py').write_bytes((R/'scripts/game/new_island_rock_patch_native.py').read_bytes())
(H/'launch-editor.ps1').write_text((P/'launch-editor.ps1').read_text().replace('H230','H231'))
protected={p:sha(R/p) for p in read(P/'protected-current.json')};(H/'protected-current.json').write_text(json.dumps(protected,indent=2))
(H/'before.json').write_text(json.dumps(dict(baseline='H230',map_sha256=delivery['map_sha256'],dispatcher_sha256=sha(H/'dispatcher-before.py'),source_sha256=source['sha256']),indent=2))
(H/'slot-acquired.json').write_text(json.dumps(dict(result='ACQUIRED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),release=str(release),release_sha256=sha(release),scope='H231 finite source/native forest-edge composition study and delivery if accepted',baseline='H230',native_processes_before=0,protected_files=len(protected)),indent=2))
block='''**AAA231 ACTIVE — natural larger-island forest edge.**
H231 = artifacts/islands/island_02/home-forest-edge-v001 (D-backed).
Aircraft head-fit04 explicit release inspected; fresh native/build survey and shared
index empty. H230 map, source, package and both normal launcher selections verified.
H231 owns one finite source/native forest-edge comparison and possible delivery.
Inspect accepted compact-island shrubs and low plants, then fit one small irregular
edge composition to the current source ground. Preserve cliff/water geometry and
the wooded canopy. No broad clearing, blanket scatter or flight tests. Actual close
and coast views decide acceptance. H231/NEXT.md owns continuation. H230 stays playable
until a replacement is saved and packaged successfully.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');assert '**AAA231 ACTIVE' not in s;p.write_text(s.replace('**AAA230 DELIVERED',block+'**AAA230 DELIVERED',1),encoding='utf-8')
(H/'NEXT.md').write_text('# H231 active forest-edge composition\n\n'+block+'Next: fresh native asset/scene inspection, matched forest-edge cameras and shrub geometry export. No native process launched yet.\n',encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text();p.write_text(s.replace('H230 home-cliff-join-v001 is DELIVERED.','LIVE H231 home-forest-edge-v001 takes priority; read NEXT.md and top GAME-STATE.\nAircraft head-fit04 release acquired for one finite forest-edge art batch.\n\nH230 home-cliff-join-v001 is DELIVERED.',1))
print('H231 acquired; H230 exact. Native asset inspection next.')

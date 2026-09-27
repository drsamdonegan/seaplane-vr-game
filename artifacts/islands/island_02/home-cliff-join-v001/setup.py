from pathlib import Path
import json,hashlib,subprocess,datetime,gzip
H=Path(__file__).absolute().parent;R=H.parents[3];P=H.with_name('home-cliff-structure-v001');B=H.with_name('home-coast-buttresses-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert subprocess.check_output(['pwsh','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
release=R/'artifacts/aircraft/warbird-v001/induction-outlets-native-release.json';assert read(release)['result']=='RELEASED';d=read(P/'delivery.json');saved=read(P/'saved-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==d['map_sha256']
for row in d['selectors']:assert sha(Path(row['file']))==row['sha256']
for p,digest in saved['packages'].items():assert sha(R/p)==digest
for name in ['world-after.json.gz','views.json','blender-call.py','capture.py','native-batch.py','close-blender.ps1','.gitattributes','.gitignore']:
 target='world-baseline.json.gz' if name=='world-after.json.gz' else name
 data=(P/name).read_bytes()
 if name.endswith('.py'):data=data.replace(b'aaa229',b'aaa230').replace(b'CLIFF_STRUCTURE1',b'CLIFF_JOIN1')
 (H/target).write_bytes(data)
(H/'dispatcher-before.py').write_bytes((R/'scripts/game/new_island_rock_patch_native.py').read_bytes())
(H/'launch-editor.ps1').write_text((P/'launch-editor.ps1').read_text().replace('H229','H230'))
protected={p:sha(R/p) for p in read(P/'protected-current.json')};(H/'protected-current.json').write_text(json.dumps(protected,indent=2))
(H/'before.json').write_text(json.dumps(dict(baseline='H229',map_sha256=d['map_sha256'],dispatcher_sha256=sha(H/'dispatcher-before.py')),indent=2))
world=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));bindings=read(P/'bindings.json')
for b in bindings:
 c=world['actors'][b['actor']]['components'][b['component']];b.update(mesh=c['mesh'],transform=c['world_transform'],materials=c['materials'])
(H/'bindings.json').write_text(json.dumps(bindings,indent=2));(H/'slot-acquired.json').write_text(json.dumps(dict(result='ACQUIRED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),release=str(release),release_sha256=sha(release),scope='H230 finite joined-cliff section source/native comparison and delivery if accepted',baseline='H229',native_processes_before=0,protected_files=len(protected)),indent=2))
block='''**AAA230 ACTIVE — join the larger island cliff strata more naturally.**
H230 = artifacts/islands/island_02/home-cliff-join-v001 (D-backed).
Explicit aircraft induction-outlets release inspected; fresh native/build survey
and shared index empty. H229 map, source and both normal launchers verified.
H230 owns one finite source/native joined-section comparison and possible delivery.
Start from H229's upper cliff and the retained lower coast; treat their visible
horizontal meeting zone coherently. Preserve soil, planted ground, waterline and
all scene dressing. Actual close/coast comparisons decide acceptance. No flight tests.
H230/NEXT.md owns continuation. H229 remains playable until delivery is verified.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');assert '**AAA230 ACTIVE' not in text;text=text.replace('**AAA229 DELIVERED',block+'**AAA229 DELIVERED',1);p.write_text(text,encoding='utf-8')
(H/'NEXT.md').write_text('# H230 active joined cliff study\n\n'+block+'Inspect upper/lower shared boundary and reference images, then prepare one joined section in source. No native editor or Blender launched yet.\n',encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');s=s.replace('H229 home-cliff-structure-v001 is DELIVERED.','LIVE H230 home-cliff-join-v001 takes priority. Read its NEXT.md and top GAME-STATE.\nAircraft induction-outlets release acquired for one finite joined-cliff art batch.\n\nH229 home-cliff-structure-v001 is DELIVERED.',1);p.write_text(s,encoding='utf-8');print('H230 acquired from explicit aircraft release; H229 baseline verified.')

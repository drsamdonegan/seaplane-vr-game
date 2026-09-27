from pathlib import Path
import hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert subprocess.run(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],capture_output=True,text=True).stdout.strip()=='0'
before=json.loads((H/'before.json').read_text());dispatcher='scripts/game/new_island_rock_patch_native.py';backup=H/'dispatcher.before.py';assert sha(backup)==before['files'][dispatcher]
(R/dispatcher).write_bytes(backup.read_bytes());assert sha(R/dispatcher)==before['files'][dispatcher]
p=H/'geometry-native.py';s=p.read_text();assert 'OWNER=24216' in s;p.write_text(s.replace('OWNER=24216','OWNER=None'))
for path,digest in before['files'].items():
 if path.endswith('.umap'):continue
 assert sha(R/path)==digest,path
manifest=json.loads((H/'saved-manifest.json').read_text())
for path,digest in manifest['packages'].items():assert sha(R/path)==digest
(H/'prebuild.json').write_text(json.dumps(dict(result='SAVED_SCENE_READY_TO_PACKAGE',dispatcher_restored=True,owner=None,unrelated_exact=True,flight_tests=False),indent=2))
print('Dispatcher restored, owners closed, source/native assets exact')

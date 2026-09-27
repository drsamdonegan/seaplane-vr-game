from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).absolute().parent;R=H.parents[3];P=H.with_name('home-wooded-relief-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'editor-exit.json')==dict(pid=4960,exit_code=0)
assert subprocess.check_output(['pwsh','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
assert read(H/'aaa229-close-saved.json')['result']=='SAVED_CLIFF_STRUCTURE_SESSION_CLOSED'
source=read(H/'wall-source-manifest.json');saved=read(H/'saved-manifest.json');assert sha(Path(source['source']))==source['sha256'] and sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
for p,digest in saved['packages'].items():assert sha(R/p)==digest
for p,digest in read(H/'protected-current.json').items():assert sha(R/p)==digest,p
before=read(H/'before.json');assert sha(H/'dispatcher-before.py')==before['dispatcher_sha256'];shutil.copyfile(H/'dispatcher-before.py',R/'scripts/game/new_island_rock_patch_native.py')
proof=read(H/'visual-review.json');proof['saved_views_reviewed']=[dict(file=n,sha256=sha(H/n)) for n in ['saved02-buttress_coast.png','saved02-small_aerial.png','saved02-small_beach.png']];(H/'visual-review.json').write_text(json.dumps(proof,indent=2))
(H/'launch-runtime.ps1').write_text((P/'launch-runtime.ps1').read_text().replace('aaa227','aaa229'))
(H/'prebuild.json').write_text(json.dumps(dict(result='SAVED_SCENERY_READY_TO_PACKAGE',map_sha256=saved['map_sha256'],source_sha256=source['sha256'],native_processes=0,protected_files_exact=56,dispatcher_restored=True,flight_tests=False),indent=2));print('Saved cliff scenery ready for packaging.')

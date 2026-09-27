"""Prepare a cook only after the owned editor has saved, closed and passed static checks."""
from pathlib import Path
import json,hashlib,shutil,subprocess
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'aaa231-close-saved.json')['result']=='SAVED_FOREST_EDGE_SESSION_CLOSED'
assert read(H/'editor-exit.json')==dict(pid=read(H/'editor-owner.json')['pid'],exit_code=0)
assert subprocess.check_output(['pwsh','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
protected=read(H/'protected-current.json')
for p,d in protected.items():assert sha(R/p)==d,p
backup=H/'protected-build-logs';backup.mkdir(exist_ok=False)
for name in ['CookerOpenOrder.log','EditorOpenOrder.log']:shutil.copyfile(R/'unreal/SeaplaneVR/Build/Windows/FileOpenOrder'/name,backup/name)
original=H/'dispatcher-before.py';assert sha(original)==read(H/'before.json')['dispatcher_sha256'];current=R/'scripts/game/new_island_rock_patch_native.py';assert 'FOREST_EDGE1_' in current.read_text();shutil.copyfile(original,current);assert sha(current)==sha(original)
(H/'ready-to-package.json').write_text(json.dumps(dict(result='CLEAN_SAVED_NATIVE_READY_TO_COOK',protected_files_exact=len(protected),dispatcher_restored=True,flight_tests=False),indent=2)+'\n');print('Saved native closed; dispatcher restored; protected files exact.')

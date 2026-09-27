"""Install a bounded preview only after explicit native handoff and fresh survey."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert (H/'slot-acquired.json').exists(),'Explicit handoff required'
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool','dotnet' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(H/'before.json')['map_sha256'],'Journey changed: inspect and explicitly rebase before preview'
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text(encoding='utf-8');backup=H/'dispatcher-before.py';assert not backup.exists() and 'CANOPY_COMPOSE2_' not in s
backup.write_bytes(p.read_bytes());needle='def main(N,mode,run_id):\n';assert s.count(needle)==1
s=s.replace(needle,needle+"    if mode.startswith('CANOPY_COMPOSE2_'):\n        spec=i.spec_from_file_location('_canopy_compose2',N.ROOT/'artifacts/islands/island_02/home-canopy-composition-v002/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('CANOPY_COMPOSE2_'),run_id)\n")
p.write_text(s,encoding='utf-8');before=read(H/'before.json');before['dispatcher_sha256']=sha(backup);(H/'before.json').write_text(json.dumps(before,indent=2));print('H224 dispatcher installed; restore after native closure.')

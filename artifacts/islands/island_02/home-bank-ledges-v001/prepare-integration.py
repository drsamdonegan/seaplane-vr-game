"""Install H223's temporary dispatcher only after explicit native handoff."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
proof=json.loads((H/'before.json').read_text())
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256']
active=subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],text=True).strip()
assert active=='0' and (H/'slot-acquired.json').exists()
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text(encoding='utf-8');backup=H/'dispatcher-before.py'
assert not backup.exists() and 'BANK_LEDGES1_' not in s
assert sha(p)=='c05a869108d6489f66df457ed075565c65ece44cbd0d7cf8dbf07b4fbf5318d9'
backup.write_bytes(p.read_bytes());needle='def main(N,mode,run_id):\n';assert s.count(needle)==1
s=s.replace(needle,needle+"    if mode.startswith('BANK_LEDGES1_'):\n        spec=i.spec_from_file_location('_bank_ledges',N.ROOT/'artifacts/islands/island_02/home-bank-ledges-v001/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('BANK_LEDGES1_'),run_id)\n")
p.write_text(s,encoding='utf-8');proof['dispatcher_sha256']=sha(backup);proof['native_slot']='H223 bounded source and native art preview';(H/'before.json').write_text(json.dumps(proof,indent=2))
print('H223 dispatcher installed; restore after editor closure.')

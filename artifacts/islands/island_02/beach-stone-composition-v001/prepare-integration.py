"""Install this revision's temporary dispatcher after native-slot handoff."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
proof=json.loads((H/'before.json').read_text())
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256']
active=subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],text=True).strip()
assert active=='0','Native process still owns the slot'
assert (H/'slot-acquired.json').exists(),'Record the explicit handoff before integration'
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text(encoding='utf-8');backup=H/'dispatcher-before.py';assert not backup.exists() and 'BEACH_STONES1_' not in s
backup.write_bytes(p.read_bytes());needle='def main(N,mode,run_id):\n';assert s.count(needle)==1
s=s.replace(needle,needle+"    if mode.startswith('BEACH_STONES1_'):\n        spec=i.spec_from_file_location('_beach_stones',N.ROOT/'artifacts/islands/island_02/beach-stone-composition-v001/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('BEACH_STONES1_'),run_id)\n")
s=s.replace(needle,needle+"    if mode.startswith('BANK_COLUMN1_'):\n        spec=i.spec_from_file_location('_bank_column',N.ROOT/'artifacts/islands/island_02/home-bank-column-v001/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('BANK_COLUMN1_'),run_id)\n")
p.write_text(s,encoding='utf-8');proof['dispatcher_sha256']=sha(backup);proof['native_slot']='H221 owns the native source/editor window';(H/'before.json').write_text(json.dumps(proof,indent=2))
print('H221 dispatcher installed; restore dispatcher-before.py after editor closure.')

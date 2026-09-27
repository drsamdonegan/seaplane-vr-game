from pathlib import Path
import datetime,hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=R/'artifacts/islands/island_02/departure-model-v001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((H.with_name('departure-readiness-v001')/'before.json').read_text())
paths=set(old['files'])
paths.update(subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines())
paths.add('unreal/SeaplaneVR/Content/SeaplaneVR/Aircraft/Reference_V1/DA_ReferenceAircraft.uasset')
for p in (R/'unreal/SeaplaneVR/Source/SeaplaneVR').rglob('Seaplane*.cpp'):
    if '/Flight/' in p.as_posix():paths.add(p.relative_to(R).as_posix())
for p in (R/'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight').glob('*.h'):paths.add(p.relative_to(R).as_posix())
r=dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files={p:sha(R/p) for p in sorted(paths)},external_selector=sha(Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json')))
assert not (H/'before.json').exists()
(H/'before.json').write_text(json.dumps(r,indent=2)+'\n')
(H/'GAME-STATE.before.md').write_bytes((R/'docs/goals/GAME-STATE.md').read_bytes())
source=R/'gates/mcp/straight-nose-import-1'
key='SeaplaneVR/Aircraft/Reference_V1/DA_ReferenceAircraft.uasset'
assert sha(R/'unreal/SeaplaneVR/Content'/key)==json.loads((source/'packages.json').read_text())[key]
(H/'aircraft-data.json').write_bytes((source/'data-after.json').read_bytes())
(H/'data-provenance.json').write_text(json.dumps(dict(asset=key,asset_sha256=sha(R/'unreal/SeaplaneVR/Content'/key),readback=str(source/'data-after.json'),readback_sha256=sha(source/'data-after.json'),receipt_sha256=sha(source/'result.json'),package_manifest_sha256=sha(source/'packages.json'),scope='Saved native readback bound to byte-identical current DataAsset. No live-state, solver or route claim.'),indent=2)+'\n')
print('Saved current-data identity and',len(paths),'protected inputs')

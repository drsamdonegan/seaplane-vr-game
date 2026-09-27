from pathlib import Path
import datetime,hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((H.with_name('departure-model-v001')/'before.json').read_text())
assert all(sha(R/p)==h for p,h in old['files'].items() if p!='docs/goals/GAME-STATE.md')
paths=set(old['files']);paths.update(subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines())
assert not (H/'before.json').exists()
r=dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files={p:sha(R/p) for p in sorted(paths)},external_selector=sha(Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json')))
(H/'before.json').write_text(json.dumps(r,indent=2)+'\n')
(H/'GAME-STATE.before.md').write_bytes((R/'docs/goals/GAME-STATE.md').read_bytes())
(H/'dispatcher.before.py').write_bytes((R/'scripts/game/new_island_rock_patch_native.py').read_bytes())
print('Protected',len(paths),'files; previous turn PROGRESS:'+r['head'][:9])

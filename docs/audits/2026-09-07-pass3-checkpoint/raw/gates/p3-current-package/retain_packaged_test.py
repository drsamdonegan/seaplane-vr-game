"""Copy completed Gauntlet producer files before another run replaces them."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

root = Path(os.path.abspath('.'))
scope = root / 'gates/p3-current-package' / sys.argv[1]
test = sys.argv[2]
engine = Path('C:/Program Files/Epic Games/UE_5.8')
source = engine / 'GauntletTemp/Logs' / f'UE.TargetAutomation(RunTest={test})_(Win64_Development_Client)'
assert source.is_dir(), source
assert not (scope / 'producer-manifest.json').exists()
rows = []
def copy_file(p, relative):
    assert '..' not in relative.parts and not relative.is_absolute()
    target = scope / 'producers' / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    assert not target.exists(), target
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    shutil.copy2(p, target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == digest
    rows.append(dict(original=str(p), path=target.relative_to(scope).as_posix(), sha256=digest, bytes=p.stat().st_size))
for p in source.rglob('*'):
    if p.is_file(): copy_file(p, Path('gauntlet') / p.relative_to(source))
for role in ('LocalDevice0', 'LocalDevice1'):
    logs = engine / f'GauntletTemp/DeviceCache/Win64/{role}/UserDir/Saved/Logs'
    for p in logs.glob('*.log'): copy_file(p, Path('device') / role / p.name)
trajectory = root / 'gates/journey-package/build-p3-berth-checkpoint-1/gates/flight_smoke.csv'
if test == 'SeaplaneVR.Flight.Smoke' and trajectory.is_file(): copy_file(trajectory, Path('flight_smoke.csv'))
(scope / 'producer-manifest.json').write_text(json.dumps(dict(test=test, product_accepted=False, files=rows), indent=2)+'\n', encoding='utf-8')
print(json.dumps(dict(files=len(rows), bytes=sum(r['bytes'] for r in rows), scope=str(scope))))

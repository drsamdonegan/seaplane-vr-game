"""Retain this explicit campaign and host review; no engine or source mutation."""
from pathlib import Path
import hashlib
import json
import shutil

root = Path(__file__).absolute().parents[2]
destination = root / 'docs/audits/2026-09-06-current-campaigns'
destination.mkdir(exist_ok=True)
(destination / '.gitattributes').write_text('**/* -text\n', encoding='utf-8')
campaign_dir = root / 'gates/journey-client/chaos-rendered-p3-20260906/cycle-1'
native_dir = root / 'unreal/SeaplaneVR/Saved/Automation/FlightChaosJourney/chaos-rendered-p3-20260906-c1'
manifest = json.loads((campaign_dir / 'manifest.json').read_text(encoding='utf-8-sig'))
files = set()
for folder in (campaign_dir, native_dir, Path(__file__).parent):
    files.update(p for p in folder.rglob('*') if p.is_file())
for row in manifest['inputs']:
    p = Path(row['path']).absolute()
    if p.is_relative_to(root) and p.suffix.lower() not in ('.uasset', '.umap', '.ubulk', '.uexp', '.exe'):
        files.add(p)
for name in ('client_campaign_evidence.json', 'current_client_campaigns_selftest.ps1',
             'client_campaign_gate_selftest.ps1', 'campaign_build_provenance_selftest.py',
             'run_gates.ps1', 'test_coverage.py'):
    files.add(root / 'scripts/game' / name)
rows = []
for source in sorted(files):
    relative = source.absolute().relative_to(root).as_posix()
    target = destination / 'raw' / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise ValueError('Never overwrite retained evidence: ' + str(target))
    shutil.copy2(source, target)
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert target.read_bytes() == raw
    rows.append({'source': relative, 'archive': 'raw/' + relative, 'bytes': len(raw), 'sha256': digest})
index = {'schema_version': 1, 'scope': 'Pass3.A explicit current campaign evidence and rendered Chaos client',
         'whole_game_acceptance': False, 'payloads': rows, 'total_bytes': sum(r['bytes'] for r in rows),
         'limits': ['Original native launch manifest binds all Content packages; binary Content is not duplicated here.',
                    'Recovery raw producers are already retained in the recovery audit.',
                    'Host gate report reused current native receipts; no full engine suite rerun.']}
(destination / 'manifest.json').write_text(json.dumps(index, indent=2)+'\n', encoding='utf-8')
print(json.dumps({'archive': str(destination), 'files': len(rows), 'bytes': index['total_bytes'], 'verified': True}))

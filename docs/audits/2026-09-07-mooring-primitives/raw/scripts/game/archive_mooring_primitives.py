"""Retain the native mooring primitive/inertia checkpoint without advancing Content."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT = Path(__file__).absolute().parents[2]
SCOPE = ROOT / 'gates/p3-return-mooring'
AUDIT = ROOT / 'docs/audits/2026-09-07-mooring-primitives'
BASELINE = 'docs/audits/2026-09-07-keel-pressure/baseline.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, value):
    path.write_bytes((json.dumps(value, indent=2) + '\n').encode('utf-8'))


def main():
    # These inputs are terminal. Never copy a still-running producer's stdout.
    assert read(SCOPE / 'editor-close-1.json')['exited']
    assert read(SCOPE / 'editor-close-1.json')['clean']
    broad = read(ROOT / 'gates/editor_tests/editor.json')
    assert broad['result'] == 'PASS' and broad['inputs_unchanged']
    assert broad['process']['id'] == 4680 and broad['process']['exit_code'] == 0
    assert sha(ROOT / 'gates/test_build_provenance.json') == '39f660d7b7ce11163cfbddff7dc627e8a2d7deb8ecfa433faee7225096afa623'
    live = read(ROOT / 'gates/mcp/p3-return-mooring-live-1/result.json')
    assert live['result'] == 'VERIFIED' and not live['live']['native_inertia_conditioning_enabled']
    assert read(ROOT / 'gates/mcp/p3-return-mooring-data-1/result.json')['result'] == 'VERIFIED'
    content = ROOT / 'unreal/SeaplaneVR/Content'
    actual = {p.relative_to(content).as_posix(): sha(p) for p in content.rglob('*')
              if p.is_file() and p.suffix in {'.uasset', '.umap', '.uexp', '.ubulk'}}
    assert actual == read(ROOT / BASELINE)['content_after']
    unrelated = read(SCOPE / 'unrelated-before.json')
    assert all(sha(ROOT / p) == h for p, h in unrelated.items())
    AUDIT.mkdir(exist_ok=False)
    (AUDIT / '.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\nraw/** -whitespace\n')
    suffixes = {'.json', '.py', '.ps1', '.cpp', '.h', '.log'}
    paths = set()
    for directory in [SCOPE, *sorted((ROOT / 'gates/mcp').glob('p3-return-mooring-*'))]:
        paths.update(p for p in directory.rglob('*') if p.is_file()
                     and p.suffix in suffixes and '__pycache__' not in p.parts)
    for p in ('gates/editor_tests/editor.json', 'gates/test_build_provenance.json',
              'scripts/game/logs/editor_tests/editor.stdout.log', 'scripts/game/logs/editor_tests/editor.stderr.log',
              'unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json'):
        paths.add(ROOT / p)
    active = ['scripts/game/archive_mooring_primitives.py', 'scripts/game/audit_aircraft_balance.py',
              'scripts/game/audit_gangway_pose_fixture.py', 'scripts/game/client_campaign_evidence.json',
              'scripts/game/mass_properties/unreal_mass.py',
              'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py', BASELINE]
    active += ['unreal/SeaplaneVR/Source/' + p for p in (
        'SeaplaneVR/Public/Flight/SeaplaneMassProperties.h',
        'SeaplaneVR/Public/Flight/SeaplaneAircraftBodyComponent.h',
        'SeaplaneVR/Private/Flight/SeaplaneAircraftBodyComponent.cpp',
        'SeaplaneVR/Public/Journey/SeaplaneMooringPhysics.h',
        'SeaplaneVR/Private/Journey/SeaplaneMooringPhysics.cpp',
        'SeaplaneVRTests/Private/Journey/SeaplaneMooringPhysicsTest.h',
        'SeaplaneVRTests/Private/Journey/SeaplaneMooringPolicyTest.cpp',
        'SeaplaneVR/Private/Journey/SeaplaneJourneyAircraft.cpp',
        'SeaplaneVR/Private/Journey/RecoveryWorldSubsystem.cpp')]
    paths.update(ROOT / p for p in active)
    rows = []
    for path in sorted(paths):
        relative = path.relative_to(ROOT)  # Keep lexical Saved junction paths.
        dest = AUDIT / 'raw' / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        assert sha(path) == sha(dest)
        rows.append(dict(path=dest.relative_to(AUDIT).as_posix(), source=relative.as_posix(),
                         sha256=sha(path), bytes=path.stat().st_size))
    write(AUDIT / 'payloads.json', dict(schema='retained-mooring-primitives-v1', payloads=rows,
        active_sources={p: sha(ROOT / p) for p in active}, content_baseline=BASELINE,
        omitted='Rebuildable object/linker/DLL outputs and duplicated report web UI; build/source/binary hashes retained.',
        whole_game_acceptance=False))
    write(AUDIT / 'verification.json', dict(result='PASS', payloads=len(rows),
        bytes=sum(r['bytes'] for r in rows), active_sources=len(active), content_packages=len(actual),
        unrelated_preserved=len(unrelated), git_index_verified=False))
    print(json.dumps(read(AUDIT / 'verification.json'), indent=2))


if __name__ == '__main__':
    main()

"""Retain the completed Pass 3 package/audit checkpoint without promoting its gates."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess

ROOT = Path(os.path.abspath(Path(__file__).parent / '../..'))
SCOPE = ROOT / 'gates/p3-current-package'
AUDIT = ROOT / 'docs/audits/2026-09-07-pass3-checkpoint'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    assert not (AUDIT / 'payloads.json').exists(), 'Do not overwrite a retained checkpoint'
    assert read(SCOPE / 'editor-close-1.json')['exited'] is True
    assert read(SCOPE / 'package-verification.json')['result'] == 'PASS'
    assert (SCOPE / 'full-suite-1/completion.json').is_file()
    paths = {p for p in SCOPE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    package = ROOT / 'gates/journey-package/build-p3-berth-checkpoint-1'
    paths.update(p for p in package.iterdir() if p.is_file())
    source_roots = ('unreal/SeaplaneVR/Source',
                    'unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source')
    active_sources = {}
    for folder in source_roots:
        for p in (ROOT / folder).rglob('*'):
            if p.is_file():
                paths.add(p)
                active_sources[p.relative_to(ROOT).as_posix()] = sha(p)
    for relative in (
        'scripts/game/capture_pass3_views.ps1', 'scripts/game/launch.ps1',
        'scripts/game/runtime_target.ps1', 'scripts/game/required_tests.json',
        'scripts/game/required_client_campaigns.json', 'scripts/game/run_gates.ps1',
        'scripts/game/run_test_coverage.ps1', 'scripts/game/run_editor_tests.ps1',
        'scripts/game/run_flight_test.ps1', 'scripts/game/test_coverage.py',
        'scripts/game/test_evidence_common.ps1', 'scripts/game/build_journey_package.ps1',
        'scripts/game/journey_package_check.py',
        'unreal/SeaplaneVR/BuildScripts/RunPackagedTests.ps1',
        'unreal/SeaplaneVR/BuildScripts/PackageWin64.ps1',
        'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
        'gates/env.json', 'gates/test_coverage.json', 'gates/test_build_provenance.json'):
        paths.add(ROOT / relative)
    for relative in ('gates/editor_tests/editor.json',
                     'gates/client_tests/flight_smoke.json',
                     'gates/client_tests/input_pass0_replay.json',
                     'gates/client_tests/smoke_chaos_lifetime.json'):
        receipt = ROOT / relative
        paths.add(receipt)
        for key in ('report', 'log', 'stderr_log', 'trajectory'):
            binding = read(receipt).get(key)
            if binding:
                p = Path(os.path.abspath(binding['path']))
                assert sha(p) == binding['sha256'].lower(), p
                paths.add(p)
    for name in ('p3-exit-review-before-1', 'p3-exit-review-after-1'):
        paths.update(p for p in (ROOT / 'gates/mcp' / name).rglob('*') if p.is_file())
    rows = []
    for source in sorted(paths):
        source = Path(os.path.abspath(source))  # Preserve the Saved offload junction lexically.
        relative = source.relative_to(ROOT)
        assert '..' not in relative.parts and not relative.is_absolute(), relative
        target = AUDIT / 'raw' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = sha(source)
        assert not target.exists() or sha(target) == digest, target
        shutil.copy2(source, target)
        assert sha(target) == digest
        rows.append(dict(path=target.relative_to(AUDIT).as_posix(), sha256=digest,
                         bytes=source.stat().st_size))
    content_baseline = 'docs/audits/2026-09-07-keel-pressure/baseline.json'
    content = ROOT / 'unreal/SeaplaneVR/Content'
    current = {p.relative_to(content).as_posix(): sha(p) for p in content.rglob('*')
               if p.is_file() and p.suffix in ('.uasset', '.umap', '.uexp', '.ubulk')}
    assert current == read(ROOT / content_baseline)['content_after']
    assert all(sha(ROOT / p) == h for p, h in read(SCOPE / 'unrelated-before.json').items())
    report = read(SCOPE / 'full-suite-1/latest.json')
    counts = {state: sum(r['state'] == state for r in report['gates'])
              for state in ('PASS', 'FAIL', 'SKIP')}
    value = dict(schema='pass3-unfinished-checkpoint-v1', product_accepted=False,
                 entry_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                 content_baseline=content_baseline, active_sources=active_sources,
                 counts=counts, payloads=rows)
    (AUDIT / 'payloads.json').write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
    result = dict(result='PASS', scope='archive_integrity_only', whole_game_acceptance=False,
                  payloads=len(rows), bytes=sum(r['bytes'] for r in rows),
                  active_sources=len(active_sources), content_packages=len(current),
                  content_unchanged=True, six_unrelated_changes_preserved=True,
                  counts=counts, git_index_verified=False)
    (AUDIT / 'verification.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()

"""Retain the Pass 2 aggregate and its native producers before another audit.

This archives evidence only. Failed/skipped gates and historical campaign receipts
keep their scope; copying them cannot grant current product acceptance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cycle', type=int, choices=(1, 2, 3), required=True)
    cycle = parser.parse_args().cycle
    RUN = ROOT / ('gates/pass2-full-20260906' + (f'-c{cycle}' if cycle > 1 else ''))
    OUT = ROOT / f'docs/audits/2026-09-06-pass2-exit/full-suite/cycle-{cycle}'
    if (OUT / 'manifest.json').exists():
        raise SystemExit('Refusing to overwrite the retained Pass 2 archive')
    completion = json.loads((RUN / 'completion.json').read_text(encoding='utf-8-sig'))
    report = json.loads((RUN / 'latest.json').read_text(encoding='utf-8-sig'))
    paths = {p for p in RUN.rglob('*') if p.is_file()}
    paths.update(ROOT / p for p in (
        'gates/env.json', 'gates/test_coverage.json', 'gates/test_build_provenance.json',
        'scripts/game/required_tests.json', 'scripts/game/required_client_campaigns.json',
        'scripts/game/run_gates.ps1', 'scripts/game/run_test_coverage.ps1',
        'scripts/game/run_editor_tests.ps1', 'scripts/game/run_flight_test.ps1',
        'scripts/game/test_coverage.py', 'scripts/game/test_evidence_common.ps1',
        'scripts/game/test_coverage_selftest.py'))
    paths.update(p for p in (ROOT / 'unreal/SeaplaneVR/Source').rglob('*') if p.is_file())
    for relative in (
        'gates/editor_tests/editor.json', 'gates/client_tests/flight_smoke.json',
        'gates/client_tests/input_pass0_replay.json', 'gates/client_tests/smoke_chaos_lifetime.json'):
        receipt = ROOT / relative
        paths.add(receipt)
        record = json.loads(receipt.read_text(encoding='utf-8-sig'))
        for key in ('report', 'log', 'stderr_log', 'trajectory'):
            binding = record.get(key)
            if binding:
                source = Path(binding['path'])
                if digest(source) != binding['sha256'].lower():
                    raise SystemExit(f'Producer binding changed: {source}')
                paths.add(source)
    manifest = []
    for source in sorted(paths):
        if not source.is_file():
            raise SystemExit(f'Missing evidence: {source}')
        # Saved is an existing offload junction. Preserve the recorded checkout path
        # while reading/hash-checking its target; no delete or move is performed.
        relative = source.absolute().relative_to(ROOT)
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        sha = digest(source)
        if target.exists() and digest(target) != sha:
            raise SystemExit(f'Existing partial archive differs: {target}')
        shutil.copy2(source, target)
        if digest(target) != sha:
            raise SystemExit(f'Archive copy differs: {source}')
        manifest.append({'path': relative.as_posix(), 'sha256': sha, 'bytes': source.stat().st_size})
    counts = {s: sum(r['state'] == s for r in report['gates']) for s in ('PASS', 'FAIL', 'SKIP')}
    value = {'schema': 'pass2-full-suite-archive-v1', 'source_root': str(ROOT),
             'entry_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
             'product_accepted': False, 'counts': counts, 'completion': completion, 'files': manifest}
    (OUT / 'manifest.json').write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'files': len(manifest), 'bytes': sum(r['bytes'] for r in manifest),
                      'counts': counts, 'archive': str(OUT)}))


if __name__ == '__main__':
    main()

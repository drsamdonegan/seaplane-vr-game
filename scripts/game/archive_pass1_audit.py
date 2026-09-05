"""Preserve the completed 6 September full-suite evidence before another run."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audits/2026-09-06-pass1-exit/full-suite'


def main():
    if (OUT / 'manifest.json').exists():
        raise SystemExit('Refusing to overwrite the retained full-suite archive')
    paths = set((ROOT / 'gates/pass1-full-20260906').rglob('*'))
    paths.update(ROOT / p for p in (
        'gates/test_coverage.json', 'gates/test_build_provenance.json',
        'scripts/game/required_tests.json', 'scripts/game/required_client_campaigns.json',
        'scripts/game/run_gates.ps1',
        'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Flight/FlightSmokeTest.cpp'))
    for relative in ('gates/editor_tests/editor.json', 'gates/client_tests/flight_smoke.json',
                     'gates/client_tests/input_pass0_replay.json', 'gates/client_tests/smoke_chaos_lifetime.json'):
        receipt = ROOT / relative
        paths.add(receipt)
        record = json.loads(receipt.read_text(encoding='utf-8-sig'))
        for key in ('report', 'log', 'stderr_log', 'trajectory'):
            binding = record.get(key)
            if binding:
                source = Path(binding['path'])
                if hashlib.sha256(source.read_bytes()).hexdigest() != binding['sha256'].lower():
                    raise SystemExit(f'Producer binding changed: {source}')
                paths.add(source)
    manifest = []
    for source in sorted(paths):
        if not source.is_file():
            if source.suffix:
                raise SystemExit(f'Missing evidence: {source}')
            continue
        relative = source.absolute().relative_to(ROOT)
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise SystemExit(f'Existing partial archive differs: {target}')
        shutil.copy2(source, target)
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise SystemExit(f'Archive copy differs: {source}')
        manifest.append({'path': relative.as_posix(), 'sha256': digest, 'bytes': source.stat().st_size})
    (OUT / 'manifest.json').write_text(json.dumps({'schema': 'pass1-full-suite-archive-v1',
        'source_root': str(ROOT), 'product_accepted': False, 'files': manifest}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'files': len(manifest), 'archive': str(OUT)}))


if __name__ == '__main__':
    main()

"""Revalidate the exact retained build receipt used by a native campaign.

Only the receipt's read location changes. Canonical manifest, complete build inputs
and product paths/hashes use the existing strict validator unchanged. Nothing is
written or re-stamped, and the copy must match the native launch's original hash.
"""
import argparse
import copy
from datetime import datetime
import json
from pathlib import Path
import test_coverage as coverage


def validate(root: Path, receipt: Path, expected_sha: str, not_after: str) -> dict:
    manifest, engine = coverage._load_canonical_build_context(root, root / 'scripts/game/required_tests.json')
    relative = receipt.absolute().relative_to(root).as_posix()
    if coverage.sha256(receipt).lower() != expected_sha.lower():
        raise ValueError('Retained receipt differs from the native launch hash')
    read_manifest = copy.deepcopy(manifest)
    read_manifest['common_inputs']['build_provenance'] = {'root': 'game', 'path': relative}
    errors = []
    stamp = coverage.validate_build_provenance(root, engine, read_manifest, errors)
    if errors or stamp is None:
        raise ValueError('; '.join(errors) or 'No build receipt')
    generated = datetime.fromisoformat(stamp['generated_utc'].replace('Z', '+00:00'))
    launched = datetime.fromisoformat(not_after.replace('Z', '+00:00'))
    if generated.tzinfo is None or launched.tzinfo is None or generated > launched:
        raise ValueError('Build receipt must predate the native launch with explicit time zones')
    return {'result': 'PASS', 'scope': 'original-build-receipt-current-inputs-and-products',
            'receipt': str(receipt), 'sha256': coverage.sha256(receipt), 'written': False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--game-root', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--expected-sha', required=True)
    parser.add_argument('--not-after', required=True)
    args = parser.parse_args()
    try:
        result = validate(args.game_root.absolute(), args.receipt.absolute(), args.expected_sha, args.not_after)
    except (ValueError, OSError, coverage.CoverageConfigError) as error:
        print(json.dumps({'result': 'UNVERIFIED', 'reason': str(error), 'written': False}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

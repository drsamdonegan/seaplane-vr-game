"""Host controls against current build inputs; never starts an engine or edits a product."""
import copy
import json
from pathlib import Path
import tempfile
import campaign_build_provenance as campaign


def main():
    root = Path(__file__).absolute().parents[2]
    original = root / 'docs/audits/2026-09-06-recovery/raw/gates/test_build_provenance.json'
    expected = '46b4601e2b1e523e1c693742db30249cc6cbeab3d29bee2f90c10a005752e88b'
    launched = '2026-09-06T01:12:04.7744104Z'
    assert campaign.validate(root, original, expected, launched)['written'] is False
    checks = ['original-retained-receipt-current-products']
    data = json.loads(original.read_text(encoding='utf-8-sig'))
    with tempfile.NamedTemporaryFile(prefix='campaign-proof-control-', suffix='.json',
                                     dir=root / 'gates', delete=False) as stream:
        temporary = Path(stream.name)
    try:
        for mutation in ('wrong-launch-hash', 'changed-source-hash', 'changed-product-hash',
                         'omitted-source', 'future-receipt', 'launch-without-zone'):
            sample = copy.deepcopy(data)
            if mutation == 'changed-source-hash':
                sample['inputs']['source_inventory'][0]['sha256'] = '0' * 64
            elif mutation == 'changed-product-hash':
                sample['products']['runtime_module']['sha256'] = '0' * 64
            elif mutation == 'omitted-source':
                sample['inputs']['source_inventory'].pop()
            elif mutation == 'future-receipt':
                sample['generated_utc'] = '2026-09-06T01:12:05+00:00'
            temporary.write_text(json.dumps(sample), encoding='utf-8')
            sha = '0' * 64 if mutation == 'wrong-launch-hash' else campaign.coverage.sha256(temporary)
            limit = launched.rstrip('Z') if mutation == 'launch-without-zone' else launched
            try:
                campaign.validate(root, temporary, sha, limit)
            except ValueError as error:
                checks.append({'mutation': mutation, 'refusal': str(error)})
            else:
                raise AssertionError('Accepted invalid original build evidence: ' + mutation)
    finally:
        # One file created here, never a source/product or recursive deletion.
        temporary.unlink(missing_ok=True)
    assert campaign.coverage.sha256(original) == expected
    print(json.dumps({'result': 'PASS', 'checks': checks, 'engines_started': 0,
                      'source_and_products_modified': False}, indent=2))


if __name__ == '__main__':
    main()

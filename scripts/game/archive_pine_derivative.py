"""Retain the complete pine experiment after all owned editors have closed."""
from pathlib import Path
import hashlib, json, zipfile

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT/'docs/audits/2026-09-07-pine-derivative'


def main():
    archive = DEST/'raw.zip'
    assert not archive.exists(), 'Preserve the previous evidence archive'
    paths = set((ROOT/'gates/environment-pine-derivative').rglob('*'))
    for folder in (ROOT/'gates/mcp').glob('ef10-pine-*'):
        paths.update(folder.rglob('*'))
    for version in ('v1', 'v3'):
        paths.update((ROOT/('artifacts/environment/pine-derivative-'+version)).rglob('*'))
    paths.update(ROOT/'scripts/game'/name for name in (
        'pine_foliage_cards.py', 'bake_pine_card_atlas.py', 'author_pine_derivative.py',
        'environment_pine_derivative.py', 'environment_pine_derivative.json',
        'capture_environment_views.ps1', 'archive_pine_derivative.py', 'verify_pine_atlas.py', 'game_tunables.json'))
    rows = []
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for source in sorted(p for p in paths if p.is_file()):
            data = source.read_bytes()
            relative = source.relative_to(ROOT).as_posix()
            z.writestr(relative, data)
            rows.append({'path': relative, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    with zipfile.ZipFile(archive) as z:
        assert len(z.infolist()) == len(rows)
        for row in rows:
            data = z.read(row['path'])
            assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']
    result = {'result': 'PINE_RAW_ARCHIVE_VERIFIED', 'payloads': rows, 'count': len(rows),
              'bytes': sum(r['bytes'] for r in rows), 'archive_sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}
    (DEST/'raw-manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'payloads'}))


if __name__ == '__main__':
    main()

"""Fetch the five explicitly selected CC0 texture assets; never execute remote code."""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / 'assets/environment/pine-detail-v1/source'
FILES = [
    'pine_tree_01_twig_diff_4k.png',
    'pine_tree_01_twig_alpha_4k.png',
    'pine_tree_01_twig_nor_gl_4k.png',
    'pine_tree_01_bark_diff_4k.png',
    'pine_tree_01_bark_nor_gl_4k.png',
]
BASE = 'https://dl.polyhaven.org/file/ph-assets/Models/png/4k/pine_tree_01/'

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    manifest = {
        'asset': 'Pine Tree 01', 'asset_page': 'https://polyhaven.com/a/pine_tree_01',
        'license': 'CC0-1.0', 'license_source': 'https://polyhaven.com/license',
        'authors': {'modeling': 'Rico Cilliers', 'photography': 'Rob Tuytel'},
        'purpose': 'Texture inputs for a Blender MCP authored umbrella-pine pilot. No downloaded model or executable code.',
        'files': [],
    }
    for name in FILES:
        target = DEST / name
        assert not target.exists(), f'Retain existing source: {target}'
        request = urllib.request.Request(BASE + name, headers={'User-Agent': 'SeaplaneVR-AssetPreparation/1.0'})
        digest = hashlib.sha256()
        with urllib.request.urlopen(request, timeout=120) as response, target.open('xb') as stream:
            total = 0
            while block := response.read(1024 * 1024):
                total += len(block)
                assert total < 150_000_000, 'Unexpected source size'
                stream.write(block)
                digest.update(block)
        with target.open('rb') as stream:
            assert stream.read(8) == b'\x89PNG\r\n\x1a\n'
        manifest['files'].append({'path': target.relative_to(ROOT).as_posix(), 'url': BASE + name, 'bytes': total, 'sha256': digest.hexdigest()})
        print(name, total, digest.hexdigest(), flush=True)
    (DEST / 'provenance.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()

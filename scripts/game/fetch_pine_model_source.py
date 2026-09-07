"""Fetch the pinned CC0 Blender model and its declared 1K texture dependencies."""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / 'artifacts/environment/polyhaven-source/pine_tree_01'


def main():
    metadata = DEST / 'files.json'
    assert metadata.is_file(), 'Use the reviewed source file manifest committed beside the model'
    files = json.loads(metadata.read_text(encoding='utf-8'))
    asset = files['blend']['1k']['blend']
    DEST.mkdir(parents=True, exist_ok=True)
    manifest_path = DEST / 'provenance.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {
        'asset': 'pine_tree_01', 'page': 'https://polyhaven.com/a/pine_tree_01',
        'license': 'CC0-1.0', 'license_url': 'https://polyhaven.com/license',
        'authors': {'Rico Cilliers': 'Modeling', 'Rob Tuytel': 'Photography'},
        'scope': 'Complete source model inspection, distinct from the parked procedural twig pilot',
        'files': {},
    }
    items = {'pine_tree_01_1k.blend': asset, **asset['include']}
    for name, spec in items.items():
        path = DEST / name
        path.parent.mkdir(parents=True, exist_ok=True)
        assert path.resolve().is_relative_to(DEST.resolve())
        if name in manifest['files']:
            assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest['files'][name]['sha256']
            continue
        assert not path.exists(), 'Inspect any partial download before retrying'
        assert spec['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/')
        request = urllib.request.Request(spec['url'], headers={'User-Agent': 'SeaplaneVR-AssetPreparation/1.0'})
        sha = hashlib.sha256()
        md5 = hashlib.md5()
        size = 0
        with urllib.request.urlopen(request, timeout=120) as response, path.open('xb') as stream:
            while block := response.read(1024 * 1024):
                size += len(block)
                assert size <= spec['size'], 'Unexpected source length'
                stream.write(block)
                sha.update(block)
                md5.update(block)
        assert size == spec['size'] and md5.hexdigest() == spec['md5'], 'Source checksum mismatch'
        manifest['files'][name] = {'url': spec['url'], 'size': size, 'md5': md5.hexdigest(), 'sha256': sha.hexdigest()}
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
        print(name, size, 'verified', flush=True)


if __name__ == '__main__':
    main()

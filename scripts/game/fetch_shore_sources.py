"""Fetch pinned, checksum-verified CC0 coastal rock models for Blender MCP."""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[2]


def main():
    for asset, author in [('coast_rocks_05', 'Rob Tuytel'), ('boulder_01', 'Rico Cilliers')]:
        dest = ROOT / 'artifacts/environment/polyhaven-source' / asset
        dest.mkdir(parents=True, exist_ok=True)
        metadata = dest / 'files.json'
        reviewed = (ROOT / 'gates/shore-source' / (asset + '-files.json')).read_bytes()
        if metadata.exists():
            assert metadata.read_bytes() == reviewed
        else:
            metadata.write_bytes(reviewed)
        files = json.loads(reviewed)
        model = files['blend']['4k']['blend']
        items = {asset + '_4k.blend': model, **model['include']}
        # Native normal import uses the publisher's DirectX convention, no conversion.
        items['textures/' + asset + '_nor_dx_4k.exr'] = files['nor_dx']['4k']['exr']
        receipt = dest / 'provenance.json'
        r = json.loads(receipt.read_text()) if receipt.exists() else {
            'asset': asset, 'author': author, 'page': 'https://polyhaven.com/a/' + asset,
            'license': 'CC0-1.0', 'license_url': 'https://polyhaven.com/license', 'files': {}}
        for name, spec in items.items():
            path = dest / name
            assert path.resolve().is_relative_to(dest.resolve())
            path.parent.mkdir(parents=True, exist_ok=True)
            if name in r['files']:
                assert hashlib.sha256(path.read_bytes()).hexdigest() == r['files'][name]['sha256']
                continue
            assert not path.exists(), 'Inspect partial download before retrying: ' + str(path)
            assert spec['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/')
            request = urllib.request.Request(spec['url'], headers={'User-Agent': 'SeaplaneVR-AssetPreparation/1.0'})
            sha, md5, count = hashlib.sha256(), hashlib.md5(), 0
            with urllib.request.urlopen(request, timeout=120) as response, path.open('xb') as stream:
                while block := response.read(1048576):
                    count += len(block)
                    assert count <= spec['size']
                    stream.write(block)
                    sha.update(block)
                    md5.update(block)
            assert count == spec['size'] and md5.hexdigest() == spec['md5']
            r['files'][name] = {'url': spec['url'], 'size': count, 'md5': md5.hexdigest(), 'sha256': sha.hexdigest()}
            receipt.write_text(json.dumps(r, indent=2) + '\n')
            print(asset, name, count, 'verified', flush=True)


if __name__ == '__main__':
    main()

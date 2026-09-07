"""Fetch the reviewed CC0 grass source and declared 2K dependencies."""
from pathlib import Path
import hashlib, json, urllib.request

ROOT = Path(__file__).resolve().parents[2]


def main():
    asset = 'grass_medium_02'
    dest = ROOT / 'artifacts/environment/polyhaven-source' / asset
    dest.mkdir(parents=True, exist_ok=True)
    metadata = ROOT / 'gates/shore-source/grass_medium_02-files.json'
    (dest / 'files.json').write_bytes(metadata.read_bytes())
    files = json.loads(metadata.read_text())
    model = files['blend']['2k']['blend']
    items = {asset+'_2k.blend': model, **model['include']}
    items['textures/'+asset+'_nor_dx_2k.exr'] = files['nor_dx']['2k']['exr']
    receipt = dest / 'provenance.json'
    r = json.loads(receipt.read_text()) if receipt.exists() else {
        'asset': asset, 'author': 'Rico Cilliers', 'page': 'https://polyhaven.com/a/'+asset,
        'license': 'CC0-1.0', 'license_url': 'https://polyhaven.com/license', 'files': {}}
    for name, spec in items.items():
        path = dest / name
        assert path.resolve().is_relative_to(dest.resolve())
        path.parent.mkdir(parents=True, exist_ok=True)
        if name in r['files']:
            assert hashlib.sha256(path.read_bytes()).hexdigest() == r['files'][name]['sha256']
            continue
        assert not path.exists(), 'Inspect partial source before retrying'
        assert spec['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/')
        request = urllib.request.Request(spec['url'], headers={'User-Agent': 'SeaplaneVR-AssetPreparation/1.0'})
        with urllib.request.urlopen(request, timeout=90) as response:
            data = response.read()
        assert len(data) == spec['size'] and hashlib.md5(data).hexdigest() == spec['md5']
        path.write_bytes(data)
        r['files'][name] = {'url': spec['url'], 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'md5': spec['md5']}
        receipt.write_text(json.dumps(r, indent=2)+'\n')
        print(name, len(data), 'verified', flush=True)


if __name__ == '__main__':
    main()

"""Fetch reviewed CC0 source models with publisher length and MD5 verification."""
from pathlib import Path
import hashlib, json, urllib.request

ROOT = Path(__file__).resolve().parents[2]


def main():
    for asset in ('shrub_04', 'fern_02'):
        out = ROOT / 'artifacts/environment/understory-source' / asset
        out.mkdir(parents=True, exist_ok=True)
        meta = ROOT / 'gates/understory-source' / (asset + '-files.json')
        files = json.loads(meta.read_text(encoding='utf-8'))
        model = files['blend']['2k']['blend']
        items = {asset + '_2k.blend': model, **model['include']}
        for role in ('nor_dx', 'arm'):
            items['textures/' + asset + '_' + role + '_2k.png'] = files[role]['2k']['png']
        receipt = out / 'provenance.json'
        r = json.loads(receipt.read_text()) if receipt.exists() else dict(
            asset=asset, page='https://polyhaven.com/a/' + asset,
            authors=['Rico Cilliers'] if asset == 'shrub_04' else ['Rico Cilliers', 'Rob Tuytel'],
            license='CC0-1.0', license_url='https://polyhaven.com/license', files={})
        for name, spec in items.items():
            p = out / name
            assert p.resolve().is_relative_to(out.resolve())
            p.parent.mkdir(parents=True, exist_ok=True)
            if name in r['files']:
                assert hashlib.sha256(p.read_bytes()).hexdigest() == r['files'][name]['sha256']
                continue
            assert not p.exists(), 'Inspect partial download before retry'
            assert spec['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/')
            req = urllib.request.Request(spec['url'], headers={'User-Agent': 'SeaplaneVR-AssetPreparation/1.0'})
            with urllib.request.urlopen(req, timeout=45) as response:
                data = response.read()
            assert len(data) == spec['size'] and hashlib.md5(data).hexdigest() == spec['md5']
            p.write_bytes(data)
            r['files'][name] = dict(bytes=len(data), md5=spec['md5'], url=spec['url'], sha256=hashlib.sha256(data).hexdigest())
            receipt.write_text(json.dumps(r, indent=2) + '\n')
            print(asset, name, len(data), 'verified', flush=True)


if __name__ == '__main__':
    main()

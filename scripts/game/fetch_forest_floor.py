"""Fetch published CC0 surface maps, preserving provider hashes and provenance."""
from pathlib import Path
import hashlib, json, urllib.request
ROOT=Path(__file__).resolve().parents[2]
def main():
    asset='forest_leaves_03'
    out=ROOT/'artifacts/environment/forest-floor-source'/asset
    out.mkdir(parents=True,exist_ok=True)
    metadata=ROOT/'gates/floor-source/files.json'
    files=json.loads(metadata.read_text(encoding='utf-8-sig'))
    info=json.loads((metadata.parent/'info.json').read_text(encoding='utf-8-sig'))
    provenance=out/'provenance.json'
    r=json.loads(provenance.read_text()) if provenance.exists() else dict(asset=asset,page='https://polyhaven.com/a/'+asset,license='CC0-1.0',license_url='https://polyhaven.com/license',authors=info['authors'],tile_metres=2.3,files={})
    for role in ['Diffuse','nor_gl','arm']:
        row=files[role]['4k']['png']; name=row['url'].rsplit('/',1)[-1]; path=out/name
        if name in r['files']:
            assert hashlib.sha256(path.read_bytes()).hexdigest()==r['files'][name]['sha256'];continue
        assert not path.exists() and row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/')
        with urllib.request.urlopen(urllib.request.Request(row['url'],headers={'User-Agent':'SeaplaneVR-AssetPreparation/1.0'}),timeout=60) as response:data=response.read()
        assert len(data)==row['size'] and hashlib.md5(data).hexdigest()==row['md5']
        path.write_bytes(data);r['files'][name]=dict(role=role,url=row['url'],bytes=len(data),md5=row['md5'],sha256=hashlib.sha256(data).hexdigest())
        provenance.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(name,len(data),flush=True)
    (out/'files.json').write_bytes(metadata.read_bytes());(out/'info.json').write_bytes((metadata.parent/'info.json').read_bytes())
if __name__=='__main__':main()

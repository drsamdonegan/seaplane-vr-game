"""Fetch the reviewed CC0 coastal gravel maps and retain publisher checksums."""
from pathlib import Path
import hashlib,json,urllib.request
ROOT=Path(__file__).resolve().parents[2]

def main():
    meta=ROOT/'gates/beach-detail/source'
    files=json.loads((meta/'coast_sand_03-files.json').read_text())
    info=json.loads((meta/'coast_sand_03-info.json').read_text())
    out=ROOT/'artifacts/environment/beach-detail-source';out.mkdir(parents=True,exist_ok=True)
    receipt=out/'provenance.json'
    r=json.loads(receipt.read_text()) if receipt.exists() else dict(asset='coast_sand_03',page='https://polyhaven.com/a/coast_sand_03',license='CC0-1.0',license_url='https://polyhaven.com/license',authors=info['authors'],tile_cm=300,files={})
    for role,kind in [('Diffuse','jpg'),('nor_dx','png'),('arm','png')]:
        spec=files[role]['4k'][kind];p=out/spec['url'].rsplit('/',1)[1]
        if p.name in r['files']:
            assert hashlib.sha256(p.read_bytes()).hexdigest()==r['files'][p.name]['sha256'];continue
        assert not p.exists()
        req=urllib.request.Request(spec['url'],headers={'User-Agent':'SeaplaneVR-AssetPreparation/1.0'})
        data=urllib.request.urlopen(req,timeout=45).read()
        assert len(data)==spec['size'] and hashlib.md5(data).hexdigest()==spec['md5']
        p.write_bytes(data);r['files'][p.name]=dict(role=role,**spec,sha256=hashlib.sha256(data).hexdigest())
        receipt.write_text(json.dumps(r,indent=2)+'\n');print(p.name,len(data),'verified',flush=True)

if __name__=='__main__':main()

"""Acquire one publisher-pinned CC0 beach scan for Blender MCP inspection."""
from pathlib import Path
import json,hashlib,urllib.request
ROOT=Path(__file__).resolve().parents[2]
def main():
    asset='sand_rocks_small_01';dest=ROOT/'artifacts/environment/polyhaven-source'/asset
    dest.mkdir(parents=True,exist_ok=True)
    metadata=(ROOT/'gates/beach-scatter'/f'{asset}-files.json').read_bytes()
    p=dest/'files.json'
    if p.exists():assert p.read_bytes()==metadata
    else:p.write_bytes(metadata)
    spec=json.loads(metadata);model=spec['blend']['4k']['blend'];items={f'{asset}_4k.blend':model,**model['include']}
    items[f'textures/{asset}_nor_dx_4k.exr']=spec['nor_dx']['4k']['exr']
    provenance=dest/'provenance.json'
    result=json.loads(provenance.read_text()) if provenance.exists() else dict(asset=asset,page='https://polyhaven.com/a/'+asset,authors=['Rob Tuytel','Rico Cilliers'],license='CC0-1.0',license_url='https://polyhaven.com/license',review_status='SOURCE_UNINSPECTED',files={})
    for name,row in items.items():
        path=dest/name;assert path.resolve().is_relative_to(dest.resolve())
        if name in result['files']:
            assert hashlib.sha256(path.read_bytes()).hexdigest()==result['files'][name]['sha256'];continue
        assert not path.exists(),'Inspect partial download before retrying'
        assert row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/')
        path.parent.mkdir(parents=True,exist_ok=True);count=0;md5=hashlib.md5();sha=hashlib.sha256()
        request=urllib.request.Request(row['url'],headers={'User-Agent':'SeaplaneVR-AssetPreparation/1.0'})
        with urllib.request.urlopen(request,timeout=120) as response,path.open('xb') as out:
            while block:=response.read(1048576):
                count+=len(block);assert count<=row['size'];out.write(block);md5.update(block);sha.update(block)
        assert count==row['size'] and md5.hexdigest()==row['md5']
        result['files'][name]=dict(url=row['url'],size=count,md5=md5.hexdigest(),sha256=sha.hexdigest())
        provenance.write_text(json.dumps(result,indent=2)+'\n');print(name,count,'verified',flush=True)
if __name__=='__main__':main()

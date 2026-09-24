"""Fetch exactly three selected CC0 material maps, checking public API sizes and hashes."""
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,shutil
OUT=Path(__file__).parent
files=json.loads((OUT/'files.json').read_text());info=json.loads((OUT/'info.json').read_text())
def fetch(item):
    role,key,fmt=item;row=files[key]['2k'][fmt];url=row['url'];name=Path(urlparse(url).path).name;p=OUT/name
    assert urlparse(url).hostname=='dl.polyhaven.org' and not p.exists()
    with urlopen(Request(url,headers={'User-Agent':'SeaplaneVR-Authoring/1.0'}),timeout=120) as response,p.open('xb') as stream:shutil.copyfileobj(response,stream)
    with p.open('rb') as stream:md5=hashlib.file_digest(stream,'md5').hexdigest()
    with p.open('rb') as stream:sha=hashlib.file_digest(stream,'sha256').hexdigest()
    assert p.stat().st_size==row['size'] and md5==row['md5']
    return name,dict(role=role,url=url,bytes=row['size'],md5=md5,sha256=sha)
with ThreadPoolExecutor(max_workers=3) as pool:records=dict(pool.map(fetch,[('Base','Diffuse','jpg'),('Normal','nor_dx','png'),('ARM','arm','png'),('Height','Displacement','png')]))
report=dict(asset='clean_pebbles',source='https://polyhaven.com/a/clean_pebbles',license='CC0',license_url='https://polyhaven.com/license',authors=info['authors'],physical_dimensions_mm=info['dimensions'],tile_cm=200,files=records)
(OUT/'provenance.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(result='FOUR_CC0_PEBBLE_MAPS_VERIFIED',files=len(records),bytes=sum(r['bytes'] for r in records.values()),tile_cm=200)))

"""Fetch unchanged licensed visible-sky source assets and retain publisher manifests."""
from pathlib import Path
import urllib.request,json,hashlib
from PIL import Image
H=Path(__file__).parent
def fetch(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SeaplaneVR source asset research'}),timeout=45) as r:return r.read()
for asset in ('kloofendal_38d_partly_cloudy_puresky','sunflowers_puresky'):
 p=H/'sources'/asset;p.mkdir(parents=True,exist_ok=False);raw=fetch('https://api.polyhaven.com/files/'+asset);(p/'files.json').write_bytes(raw);d=json.loads(raw);found=[]
 def walk(x,keys=()):
  if isinstance(x,dict):
   if isinstance(x.get('url'),str) and x['url'].endswith('.jpg') and 'Tonemapped' in x['url']:found.append((keys,x))
   for k,v in x.items():walk(v,keys+(k,))
 walk(d);assert len(found)==1,found;keys,record=found[0];url=record['url'];assert url.startswith('https://dl.polyhaven.org/');b=fetch(url);digest=hashlib.sha256(b).hexdigest();assert hashlib.md5(b).hexdigest()==record['md5'];out=p/(asset+'.jpg');out.write_bytes(b)
 with Image.open(out) as im:size=list(im.size);assert size==[8192,4096]
 manifest=dict(asset=asset,source_page='https://polyhaven.com/a/'+asset,license='CC0-1.0',license_url='https://polyhaven.com/license',source_manifest='https://api.polyhaven.com/files/'+asset,download_url=url,sha256=digest,md5=record['md5'],bytes=len(b),dimensions=size,usage='Unmodified tone-mapped JPG for visible sky review; not HDR scene illumination',authors=['Greg Zaal (original)','Jarod Guest (sky edits)'] if asset.startswith('kloof') else ['Sergej Majboroda (original)','Jarod Guest (sky edits)'])
 (p/'provenance.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest),flush=True)

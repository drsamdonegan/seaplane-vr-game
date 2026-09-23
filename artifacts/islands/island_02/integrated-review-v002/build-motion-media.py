"""Create review media from unmodified native captures; no generated scene pixels."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,zipfile,sys
H=Path(__file__).parent;R=H.parents[3];kind=sys.argv[1];assert kind in ('approach','orbit');run=R/'gates/journey-package'/('runtime-aaa162-'+kind+'-motion-'+('2' if kind=='approach' else '1'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
v=json.loads((H/(kind+'-motion-verified.json')).read_text());assert v['result']=='PACKAGED_LOW_GLIDE_VERIFIED';frames=[]
for i in range(121):
 p=run/f'glide{i:03}.png';assert sha(p)==v['shots'][p.name]['sha256']
 with Image.open(p) as im:frames.append(im.convert('RGB').resize((800,450),Image.Resampling.LANCZOS))
# One palette avoids per-frame palette changes in the diagnostic GIF.
samples=Image.new('RGB',(800,450*5))
for j,i in enumerate([0,30,60,90,120]):samples.paste(frames[i],(0,j*450))
palette=samples.quantize(colors=256);frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
durations=[max(10,int(round(s*100)*10)) for s in v['native_camera_gaps_seconds']]+[500]
gif=H/(kind+'-preview.gif');frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=False,disposal=2)
with Image.open(gif) as im:assert im.n_frames==121 and im.size==(800,450)
sheets=[];indices=list(range(0,121,5))
for start in range(0,len(indices),20):
 batch=indices[start:start+20];sheet=Image.new('RGB',(1600,((len(batch)+3)//4)*250),(24,26,29));draw=ImageDraw.Draw(sheet)
 for j,i in enumerate(batch):
  x=(j%4)*400;y=(j//4)*250
  with Image.open(run/f'glide{i:03}.png') as im:sheet.paste(im.resize((400,225),Image.Resampling.LANCZOS),(x,y))
  draw.text((x+5,y+228),f'Native glide {i:03}',fill='white')
 name=f'{kind}-sheet-{start//20+1}.jpg';sheet.save(H/name,quality=93);sheets.append(dict(path=name,indices=batch,sha256=sha(H/name)))
raw=[p for p in run.rglob('*') if p.is_file()];archive=H/(kind+'-raw-evidence.zip');assert not archive.exists();manifest=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in raw:
  name=p.relative_to(run).as_posix();digest=sha(p);z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED);assert sha(p)==digest;manifest.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in manifest:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
r=dict(result='NATIVE_REVIEW_MEDIA_ARCHIVED_VERIFIED',gif=dict(path=gif.name,sha256=sha(gif),frames=121,size=[800,450],durations_ms=durations,scope='All121native images, resized and256colour quantized with one shared palette. Durations follow camera-command intervals rounded10ms, a proxy for captured-image intervals; screenshots occur2deferred frames later. No interpolation. Not continuous/full-frame-rate video. Native green CSV frame counter retained.'),sheets=sheets,archive=dict(path=archive.name,sha256=sha(archive),files=manifest))
(H/(kind+'-review-media.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(result=r['result'],raw_files=len(raw),gif_frames=121,archive_bytes=archive.stat().st_size)))

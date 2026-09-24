"""Repackage actual native images for review; never synthesize scene content."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,zipfile
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-aaa153-motion-1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
verified=json.loads((H/'motion-verified.json').read_text())
assert verified['result']=='RETAINED_POSES_AND_IMAGES_VERIFIED_FROM_FAILED_RUN'
manifest={}
for group,count in [('orbit',121),('traverse',181)]:
 frames=[]
 for i in range(count):
  p=run/f'{group}{i:03}.png';assert sha(p)==verified['shots'][p.name]
  with Image.open(p) as im:frames.append(im.convert('RGB').resize((800,450),Image.Resampling.LANCZOS).quantize(colors=256))
 out=H/f'{group}-diagnostic.gif'
 frames[0].save(out,save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=False,disposal=2)
 with Image.open(out) as im:assert im.n_frames==count and im.size==(800,450)
 manifest[out.name]=dict(sha256=sha(out),frames=count,size=[800,450],frame_duration_ms=100,scope='Native sampled images only, resized and GIF quantized. Fixed10fps review playback, not realtime simulation timing. No interpolation or generated frames. Original1600x900PNGs in raw-evidence.zip.')
 # Summary sheets sample every fifth pose; originals stay available for detail.
 names=[f'{group}{i:03}' for i in range(0,count,5)]
 for start in range(0,len(names),20):
  batch=names[start:start+20];sheet=Image.new('RGB',(1600,4*250),(24,26,29));draw=ImageDraw.Draw(sheet)
  for j,name in enumerate(batch):
   x=(j%4)*400;y=(j//4)*250
   with Image.open(run/(name+'.png')) as im:sheet.paste(im.resize((400,225),Image.Resampling.LANCZOS),(x,y))
   draw.text((x+5,y+228),name,fill='white')
  # Five rows at most; use all actual rows, including fifth row.
  if len(batch)>16:
   enlarged=Image.new('RGB',(1600,1250),(24,26,29));enlarged.paste(sheet,(0,0));sheet=enlarged;draw=ImageDraw.Draw(sheet)
   for j in range(16,len(batch)):
    name=batch[j];x=(j%4)*400;y=(j//4)*250
    with Image.open(run/(name+'.png')) as im:sheet.paste(im.resize((400,225),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+5,y+228),name,fill='white')
  sheet.save(H/f'{group}-sheet-{start//20+1}.jpg',quality=92)
 print(group,'encoded',flush=True)
raw=[]
for p in run.rglob('*'):
 if p.is_file() and (p.parent==run or p.suffix=='.csv' or p.name=='commands.txt'):
  raw.append((p,p.relative_to(run).as_posix()))
archive=H/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in raw:z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for p,name in raw:
  with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(p)
manifest['raw-evidence.zip']=dict(sha256=sha(archive),files={name:sha(p) for p,name in raw})
(H/'review-media.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Media and archive verified',len(raw),flush=True)

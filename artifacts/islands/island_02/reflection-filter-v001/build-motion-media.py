"""Derived review GIFs preserve actual sample timing; originals retained separately."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib
H=Path(__file__).parent;root=Path('D:/SeaplaneVR-Authoring/new-island/art-native');summary={}
for variant in ['original','filter01']:
 p=root/('aaa154-'+variant+'-motion-1');receipt=json.loads((p/'result.json').read_text());rows=json.loads((p/'capture-times.json').read_text());assert receipt['result']=='REFLECTION_FILTER_MOTION_RESTORED' and len(rows)==120
 frames=[];durations=[]
 for i,row in enumerate(rows):
  f=p/(row['name']+'.png');assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
  with Image.open(f) as im:
   size=im.size;frames.append(im.resize((1019,394),Image.Resampling.LANCZOS).convert('RGB').quantize(colors=256))
  d=(rows[i+1]['request_host_seconds']-row['request_host_seconds']) if i+1<len(rows) else .32
  durations.append(max(10,round(d*100)*10))
 assert size==(2038,788)
 out=H/(variant+'-glide.gif');frames[0].save(out,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2,optimize=False)
 with Image.open(out) as im:assert im.n_frames==120 and im.size==(1019,394)
 selected=list(range(0,120,10))+[119];sheet=Image.new('RGB',(1600,4*185),(24,26,29));draw=ImageDraw.Draw(sheet)
 for j,i in enumerate(selected):
  x=j%4*400;y=j//4*185
  with Image.open(p/f'native-{i:03}.png') as im:sheet.paste(im.resize((400,155),Image.Resampling.LANCZOS),(x,y))
  draw.text((x+5,y+160),f'{variant} {i:03}',fill='white')
 sheet.save(H/(variant+'-motion-sheet.jpg'),quality=93)
 summary[variant]=dict(file=out.name,frames=120,source_size=list(size),preview_size=[1019,394],sha256=hashlib.sha256(out.read_bytes()).hexdigest(),duration_ms=sum(durations),limits='120 actual native samples; half-size256colourGIF, request-to-request intervals rounded to10ms. No generated/interpolated frames. Sample gaps remain; not full-frame-rate footage.')
(H/'motion-media.json').write_text(json.dumps(summary,indent=2)+'\n');print('Both120frameGIFs verified.')

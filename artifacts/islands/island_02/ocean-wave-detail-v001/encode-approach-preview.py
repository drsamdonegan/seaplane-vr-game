"""Encode actual native samples as a GIF without synthesizing frames or retouching."""
from pathlib import Path
import json,hashlib
from PIL import Image
H=Path(__file__).parent
root=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa131-approach-motion-1')
rows=json.loads((root/'capture-times.json').read_text());images=[]
for row in rows:
    p=root/(row['name']+'.png');assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    im=Image.open(p).convert('RGB');im.thumbnail((1280,1280),Image.Resampling.LANCZOS);images.append(im)
w,h=images[0].size
samples=[im.resize((256,max(1,round(h*256/w)))) for im in images[::6]]
sheet=Image.new('RGB',(samples[0].width,samples[0].height*len(samples)))
for i,im in enumerate(samples):sheet.paste(im,(0,i*im.height))
palette=sheet.quantize(colors=256)
frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
times=[row['complete_host_seconds'] for row in rows]
durations=[max(10,round((b-a)*100)*10) for a,b in zip(times,times[1:])];durations.append(durations[-1])
out=H/'approach-preview.gif';assert not out.exists(),'Do not overwrite a retained preview'
frames[0].save(out,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=False,disposal=1)
assert Image.open(out).n_frames==len(rows)
print(json.dumps(dict(frames=len(rows),duration_ms=sum(durations),sha256=hashlib.sha256(out.read_bytes()).hexdigest())))

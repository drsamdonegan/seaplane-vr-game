"""Verify native sampled poses and build a timing-preserving preview; no synthetic frames."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,math
H=Path(__file__).parent;S=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa158-facet-motion-1')
def read(p):return json.loads(p.read_text())
r=read(S/'result.json');rows=read(S/'capture-times.json');assert r['result']=='WATER_FACET_MOTION_RESTORED' and not r['restore_errors'];assert len(rows)==51
a=[244868,324224,240];b=[244932,324176,240];d=[y-x for x,y in zip(a,b)];d2=sum(x*x for x in d);fractions=[];errors=[];frames=[]
for row in rows:
 p=S/(row['name']+'.png');assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'];v=[row['cameraLocation'][k] for k in ['x','y','z']];f=sum((x-y)*z for x,y,z in zip(v,a,d))/d2;fractions.append(f);errors.append(math.dist(v,[x+f*y for x,y in zip(a,d)]));assert row['cameraFOV']==90
 with Image.open(p) as im:assert im.size==(2038,788);frames.append(im.resize((1019,394),Image.Resampling.LANCZOS).convert('RGB'))
assert max(errors)<.02 and min(fractions)<=0 and max(fractions)>=1 and all(y+1e-6>=x for x,y in zip(fractions,fractions[1:]))
atlas=Image.new('RGB',(256*9,100*6))
for j,im in enumerate(frames):atlas.paste(im.resize((256,100)),((j%9)*256,(j//9)*100))
palette=atlas.quantize(colors=256);frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
gaps=[rows[j+1]['request_host_seconds']-rows[j]['request_host_seconds'] for j in range(len(rows)-1)];durations=[max(10,round(t*100)*10) for t in gaps]+[350]
gif=H/'facet-glint-preview.gif';frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=2,optimize=False)
with Image.open(gif) as im:assert im.n_frames==51
sheet=Image.new('RGB',(1600,3*185),(24,26,29));draw=ImageDraw.Draw(sheet);selected=list(range(0,51,5))
for j,index in enumerate(selected):
 with Image.open(S/f'native-{index:03}.png') as im:sheet.paste(im.resize((400,155),Image.Resampling.LANCZOS),((j%4)*400,(j//4)*185))
 draw.text(((j%4)*400+4,(j//4)*185+158),f'Sample {index:03}',fill='white')
sheet.save(H/'facet-motion-sheet.jpg',quality=93)
result=dict(result='SAMPLED_FACET_GLIDE_VERIFIED',images=51,native_size=[2038,788],preview_size=[1019,394],moving_seconds=12,actual_fraction_range=[min(fractions),max(fractions)],maximum_cross_track_error_cm=max(errors),maximum_capture_request_gap_seconds=max(gaps),native_elapsed_seconds=r['elapsed_seconds'],gif_sha256=hashlib.sha256(gif.read_bytes()).hexdigest(),gif_duration_ms=sum(durations),sheet_indices=selected,scope='Actual0.8m native editor glide; all51sample images retained. GIF uses one palette and request-interval proxy timing. Sampled motion, not full-frame or stereo/performance evidence.',whole_goal_accepted=False)
(H/'motion-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

"""Verify every captured native pose; retain an unretouched sequential review sheet."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from PIL import Image,ImageDraw
H=Path(__file__).parent
x=json.loads((H/'motion-receipt.json').read_text());raw=Path(x['raw']);r=x['result'];assert r['result']=='ARCH_SHADER1_MOTION_RESTORED' and r['restore_errors']==[]
def world(p):return np.array([234000+80*p[0]+60*p[1],312000-60*p[0]+80*p[1],100*p[2]])
a=world(r['start_local_m']);b=world(r['end_local_m']);d=b-a;aim=world([18,94,-4]);fractions=[];errors=[];rot_errors=[];camera_times=[]
frames=x['frames'];cols=4;cell=(510,221);sheet=Image.new('RGB',(cell[0]*cols,cell[1]*math.ceil(len(frames)/cols)),(20,24,27));draw=ImageDraw.Draw(sheet)
for i,row in enumerate(frames):
 p=raw/(row['name']+'.png');assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 v=np.array([row['cameraLocation'][k] for k in ('x','y','z')]);f=float(np.dot(v-a,d)/np.dot(d,d));fractions.append(f);errors.append(float(np.linalg.norm(v-(a+d*f))))
 look=aim-v;expected=[math.degrees(math.atan2(look[2],math.hypot(*look[:2]))),math.degrees(math.atan2(look[1],look[0])),0];actual=[row['cameraRotation'][k] for k in ('pitch','yaw','roll')];rot_errors.append(max(abs((u-v+180)%360-180) for u,v in zip(actual,expected)))
 assert abs(row['cameraFOV']-90)<.001
 im=Image.open(p);assert im.size==(2038,788);im=im.convert('RGB');im.thumbnail((510,197),Image.Resampling.LANCZOS);xx=(i%cols)*cell[0];yy=(i//cols)*cell[1];sheet.paste(im,(xx,yy));draw.text((xx+5,yy+201),f'{i:02d} | path {f:.3f}',fill=(235,235,235))
 camera_times.append(3+min(1,max(0,f))*12)
assert max(errors)<.04 and max(rot_errors)<.001
assert min(fractions)>-.0001 and max(fractions)<1.0001 and all(y>=z-.00001 for z,y in zip(fractions,fractions[1:]))
assert min(fractions)<.01 and max(fractions)>.99
samples=r['samples'];assert len(samples)>100 and all(y['seconds']>z['seconds'] for z,y in zip(samples,samples[1:])) and all(y['fraction']>=z['fraction'] for z,y in zip(samples,samples[1:]))
sheet.save(H/'motion-sheet.jpg',quality=93)
images=[]
for row in frames:
 im=Image.open(raw/(row['name']+'.png')).convert('RGB');im.thumbnail((1019,394),Image.Resampling.LANCZOS);images.append(im)
palette=sheet.resize((1020,1105)).quantize(colors=256)
images=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
durations=[max(20,round((frames[min(i+1,len(frames)-1)]['request_host_seconds']-row['request_host_seconds'])*1000)) for i,row in enumerate(frames)];durations[-1]=500
images[0].save(H/'arch-water-motion.gif',save_all=True,append_images=images[1:],duration=durations,loop=0,optimize=False)
proof=dict(result='ALL_NATIVE_MOTION_POSES_VERIFIED',frames=len(frames),callback_samples=len(samples),max_line_error_cm=max(errors),max_rotation_error_deg=max(rot_errors),fraction_range=[min(fractions),max(fractions)],camera_moving_span_seconds=max(camera_times)-min(camera_times),maximum_camera_sample_gap_seconds=max(np.diff(camera_times)),sheet='motion-sheet.jpg',preview='arch-water-motion.gif',scope='All original captures retained; sheet thumbnails and GIF are presentation copies, no generated/interpolated frames. Every captured camera lies on the intended line and aims at the fixed target. Frame sampling is sparse and not a continuous-video/stereo/gameplay or stutter-free proof.',whole_goal_accepted=False)
(H/'motion-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))

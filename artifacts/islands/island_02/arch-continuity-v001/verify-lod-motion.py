"""Inspect retained native motion and ABAB timing; no scene mutation."""
from pathlib import Path
import json,hashlib,csv,shutil
import numpy as np
from PIL import Image,ImageDraw
H=Path(__file__).parent;R=H.parents[3];D=Path('D:/SeaplaneVR-Authoring/new-island/art-native');M=D/'aaa168-three-lod-arch-motion'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n')
motion=read(M/'result.json');assert motion['result']=='ARCH_CONTINUITY1_MOTION_RESTORED' and motion['error'] is None and motion['restore_errors']==[]
frames=read(M/'capture-times.json');assert len(frames)>=30
samples=motion['samples'];start=np.array(samples[0]['position_cm']);end=np.array(samples[-1]['position_cm']);direction=end-start;assert abs(np.linalg.norm(direction)-4000)<.05
fracs=[];errors=[];dt=[]
for i,f in enumerate(frames):
 p=M/(f['name']+'.png');assert sha(p)==f['sha256'];assert read(M/(f['name']+'.json'))==f
 with Image.open(p) as im:assert im.size==(2038,788)
 pos=np.array([f['cameraLocation'][k] for k in ('x','y','z')]);a=np.dot(pos-start,direction)/np.dot(direction,direction);fracs.append(float(a));errors.append(float(np.linalg.norm(pos-(start+a*direction))));assert f['cameraFOV']==90
 assert f['cameraRotation']['roll']==0
 if i:dt.append(f['request_host_seconds']-frames[i-1]['request_host_seconds']);assert dt[-1]>0
assert min(fracs)>=-.00001 and max(fracs)<=1.00001 and np.diff(fracs).min()>=-.00001 and max(errors)<.02
assert len({s['engine_frame'] for s in samples})==len(samples)
write('lod-motion-verification.json',dict(result='MOTION_FRAMES_POSE_HASH_VERIFIED',frames=len(frames),samples=len(samples),first_fraction=fracs[0],last_fraction=fracs[-1],path_m=40,maximum_off_path_cm=max(errors),request_span_seconds=frames[-1]['request_host_seconds']-frames[0]['request_host_seconds'],maximum_request_gap_seconds=max(dt),median_request_gap_seconds=float(np.median(dt)),restored=True,scope='Actual monoscopic editor captures on a camera path. Screenshot sampling is not continuous video, aircraft taxi, collision, stereo or performance acceptance.'))
sheet=Image.new('RGB',(1020,4*222),(24,24,24));draw=ImageDraw.Draw(sheet);chosen=np.linspace(0,len(frames)-1,8).round().astype(int).tolist()
for row,i in enumerate(chosen):
 x=(row%2)*510;y=(row//2)*222
 with Image.open(M/f'native-{i:03d}.png') as im:sheet.paste(im.resize((509,197),Image.Resampling.LANCZOS),(x,y+25))
 draw.text((x+8,y+6),f"native-{i:03d} | host {frames[i]['request_host_seconds']:.3f}s | path {fracs[i]:.4f}",fill=(255,255,255))
sheet.save(H/'lod-motion-contact.png')
print(json.dumps(read(H/"lod-motion-verification.json")))

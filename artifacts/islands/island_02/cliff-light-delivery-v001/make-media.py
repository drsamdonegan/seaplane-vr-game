"""Encode native frames for review and retain a pixel-exact compact movie master."""
from pathlib import Path
import json,hashlib,subprocess,sys
from PIL import Image,ImageDraw
sys.path.insert(0,'D:/SeaplaneVR-Authoring/new-island/video-tools')
import imageio_ffmpeg
H=Path(__file__).parent;kind='packaged-motion';proof=json.loads((H/(kind+'-verified.json')).read_text());assert proof['result']=='CONSECUTIVE_PACKAGED_MOTION_VERIFIED';ffmpeg=imageio_ffmpeg.get_ffmpeg_exe();frames=proof['frames'];root=Path(frames[0]['path']).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
master=H/(kind+'-native-lossless.mkv');preview=H/(kind+'-review.mp4');assert not master.exists() and not preview.exists()
commands=[]
for output,start,count,options in [(master,0,len(frames),['-c:v','libx264rgb','-crf','0','-preset','fast','-pix_fmt','rgb24']),(preview,proof['first_motion_frame'],proof['motion_frames'],['-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart'])]:
 command=[ffmpeg,'-hide_banner','-loglevel','warning','-n','-framerate','30','-start_number',str(start),'-i',str(root/'Frame%05d.png'),'-frames:v',str(count),*options,str(output)];commands.append(command)
 with (H/(output.stem+'-encode.log')).open('wb') as log:subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
# Decode every lossless frame; compare all RGB bytes to the original native PNG.
preview_count,preview_seconds=imageio_ffmpeg.count_frames_and_secs(str(preview));assert preview_count==proof['motion_frames'] and abs(preview_seconds-proof['motion_frames']/30)<.001
command=[ffmpeg,'-hide_banner','-loglevel','error','-i',str(master),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'];commands.append(command);proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE);pixel_proof=[];size=1600*900*3
for row in frames:
 p=Path(row['path']);assert sha(p)==row['sha256'];chunks=[];remaining=size
 while remaining:
  chunk=proc.stdout.read(remaining);assert chunk,'Truncated lossless decode';chunks.append(chunk);remaining-=len(chunk)
 raw=b''.join(chunks)
 with Image.open(p) as im:expected=im.convert('RGB').tobytes()
 assert raw==expected,row['index'];pixel_proof.append(dict(index=row['index'],sha256_rgb=hashlib.sha256(raw).hexdigest()))
assert not proc.stdout.read(1);error=proc.stderr.read();assert proc.wait()==0,error
# Contact sheets for visual inspection; full original frames remain available.
indices=list(range(proof['first_motion_frame'],proof['last_motion_frame']+1,30));indices.append(proof['last_motion_frame']);indices=sorted(set(indices));sheets=[]
for offset in range(0,len(indices),12):
 batch=indices[offset:offset+12];sheet=Image.new('RGB',(1600,250*((len(batch)+3)//4)),(24,26,29));draw=ImageDraw.Draw(sheet)
 for j,i in enumerate(batch):
  x=j%4*400;y=j//4*250
  with Image.open(Path(frames[i]['path'])) as im:sheet.paste(im.resize((400,225),Image.Resampling.LANCZOS),(x,y))
  draw.text((x+6,y+228),'Native frame '+str(i)+' / '+format((i-proof['first_motion_frame'])/30,'.1f')+'s',fill='white')
 p=H/(kind+'-sheet-'+str(offset//12+1)+'.jpg');sheet.save(p,quality=94);sheets.append(dict(path=p.name,indices=batch,sha256=sha(p)))
r=dict(result='ALL_NATIVE_RGB_FRAMES_LOSSLESS_VERIFIED',master=dict(path=str(master),frames=len(frames),bytes=master.stat().st_size,sha256=sha(master)),review=dict(path=str(preview),frames=proof['motion_frames'],fps=30,seconds=proof['motion_frames']/30,sha256=sha(preview),scope='Native consecutive frames encoded H264/YUV420p for convenient playback. No generated imagery, interpolated frames, speed remapping or grading. Fixed-timestep offline camera, not real-time input-driven gameplay.'),pixel_proof=pixel_proof,sheets=sheets,commands=commands,ffmpeg_sha256=sha(Path(ffmpeg)),original_pngs_retained=True)
(H/(kind+'-media.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('pixel_proof','commands')}))

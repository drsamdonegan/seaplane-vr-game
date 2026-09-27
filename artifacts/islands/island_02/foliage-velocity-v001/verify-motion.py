"""Verify every adjacent rendered pose and encode ungraded native viewing copies."""
from pathlib import Path
import csv,hashlib,json,math,re,subprocess
from PIL import Image
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
OUT=R/'gates/journey-package/runtime-aaa191-velocity-motion-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(OUT/'review-plan.json');result=read(OUT/'result.json')
assert result['exit_code']==0 and result['result']=='PACKAGED_DIAGNOSTIC_EXITED'
for p,s in plan['protected'].items():assert sha(Path(p))==s,p
for name,s in plan['commands'].items():assert sha(OUT/'Binaries'/name)==s,name
log=(OUT/'game.log').read_text(errors='replace')
calls=[s for s in log.splitlines() if "Called 'SetInitialLocationAndRotation " in s]
assert len(calls)==724
settings=re.findall(r'\]\s*r\.Velocity\.EnableVertexDeformation = "([^"]+)"',log)
assert settings==['2','2','2','2','2','0','0','0','0','2','2'],settings
ffmpeg=Path('D:/SeaplaneVR-Authoring/new-island/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe')
assert ffmpeg.is_file();records=[]
for part,phase in enumerate(plan['phases']):
    name=phase['name'];poses=phase['poses'];assert len(poses)==180
    for line,q in zip(calls[part*181:(part+1)*181],[poses[0]]+poses):
        assert q['camera_command'].removeprefix('ke DebugCameraController ') in line and '(1 succeeded)' in line
    src=OUT/'User/Saved/Profiling/CSV'/phase['csv']
    with src.open(newline='',encoding='utf-8-sig') as f:raw=list(csv.reader(f))
    assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2];rows=raw[1:-2];assert len(rows)==210
    cols=[header.index('View/'+k) for k in ['PosX','PosY','PosZ','ForwardX','ForwardY','ForwardZ']]
    matched=[];maxposition=0;maxforward=0
    for row in rows:
        v=[float(row[j]) for j in cols]
        i=min(range(180),key=lambda i:sum((v[j]-poses[i]['position_cm'][j])**2 for j in range(3)))
        q=poses[i];err=max(abs(v[j]-q['position_cm'][j]) for j in range(3));assert err<.02;maxposition=max(maxposition,err)
        pitch,yaw,_=map(math.radians,q['rotation_deg'])
        direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
        err=max(abs(v[j+3]-direction[j]) for j in range(3));assert err<.001;maxforward=max(maxforward,err);matched.append(i)
    assert matched==[0]*5+list(range(180))+[179]*25,(name,matched[:12],matched[-28:])
    images=sorted((OUT/'Frames'/name).glob('Frame*.png'));assert len(images)==180
    frames=[]
    for i,p in enumerate(images):
        assert p.name==f'Frame{i:05d}.png'
        with Image.open(p) as im: assert im.size==(1600,900);im.verify()
        lines=(OUT/'Binaries'/f'{name}-{i:04d}.txt').read_text().splitlines()
        assert lines[:2]==[poses[i]['camera_command'],poses[i]['screenshot_command']]
        frames.append(dict(index=i,path=str(p),sha256=sha(p)))
    output=H/(name+'.mp4')
    if not output.exists():
        cmd=[str(ffmpeg),'-hide_banner','-nostdin','-framerate','30','-i',str(OUT/'Frames'/name/'Frame%05d.png'),'-frames:v','180','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
        with (H/(name+'-encode.log')).open('wb') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
    md5=H/(name+'.framemd5')
    if not md5.exists():subprocess.run([str(ffmpeg),'-v','error','-nostdin','-i',str(output),'-map','0:v:0','-f','framemd5',str(md5)],check=True)
    assert len([s for s in md5.read_text().splitlines() if s and not s.startswith('#')])==180
    records.append(dict(name=name,setting=phase['setting'],frames=frames,csv_sha256=sha(src),
        adjacent_camera_sequence_exact=True,maximum_position_error_cm=maxposition,maximum_forward_error=maxforward,
        video=output.name,video_sha256=sha(output),frames_count=180,seconds=6,fps=30))
    print(name,'180 actual adjacent camera frames, 180 decoded video frames')
proof=dict(result='BOTH_ISLANDS_CONSECUTIVE_MOTION_VERIFIED',exit_code=result['exit_code'],
    setting_sequence=settings,clips=records,scope=plan['scope'],
    video_scope='Ungraded H264 viewing copies from native consecutive PNGs. No generated images or interpolation. Raw PNGs remain in the D-backed runtime gate. Visual review recorded separately; no headset or played-flight acceptance.')
(H/'motion-verification.json').write_text(json.dumps(proof,indent=2)+'\n')

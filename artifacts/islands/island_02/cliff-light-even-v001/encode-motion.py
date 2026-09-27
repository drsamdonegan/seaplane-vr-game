"""Encode only the verified consecutive native frames, with no interpolation or grading."""
from pathlib import Path
import subprocess,json,hashlib
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-aaa181-even-motion-1'
proof=json.loads((H/'packaged-motion-verified.json').read_text());assert proof['per_frame_csv_sequence_exact'] and proof['motion_frames']==180
ffmpeg=Path('D:/SeaplaneVR-Authoring/new-island/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe');assert ffmpeg.is_file()
output=H/'softer-cliff-light.mp4';assert not output.exists()
command=[str(ffmpeg),'-hide_banner','-nostdin','-framerate','30','-i',str(run/'Frames/Frame%05d.png'),'-frames:v','180','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
with (H/'motion-encode.log').open('wb') as log:subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
decoded=H/'motion-decoded.framemd5'
subprocess.run([str(ffmpeg),'-v','error','-nostdin','-i',str(output),'-map','0:v:0','-f','framemd5',str(decoded)],check=True)
rows=[x for x in decoded.read_text().splitlines() if x and not x.startswith('#')];assert len(rows)==180
receipt=dict(native_frames=180,decoded_video_frames=180,fps=30,seconds=6,output=str(output),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),scope='H264 viewing copy of verified native 1600x900 frames. No generated/interpolated imagery, retiming or grading. Original PNGs retained as lossless evidence. Offline fixed timestep, not live headset performance.')
(H/'motion-media.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))

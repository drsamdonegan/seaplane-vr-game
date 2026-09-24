from pathlib import Path
import json,hashlib
from PIL import Image
H=Path(__file__).parent;A=Path('C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-19-beach-scatter');run=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa21-beach-candidate-motion-1')
r=json.loads((run/'result.json').read_text());assert r['result']=='BEACH_SCATTER1_MOTION_RESTORED' and not r['restore_errors'];times=json.loads((run/'capture-times.json').read_text());images=[Image.open(run/(x['name']+'.png')).convert('RGB') for x in times];durations=[round(1000*(b['complete_host_seconds']-a['complete_host_seconds'])) for a,b in zip(times,times[1:])]+[250];target=A/'beach-candidate-motion.webp';images[0].save(target,save_all=True,append_images=images[1:],duration=durations,loop=0,lossless=True,method=4)
with Image.open(target) as animation:
 assert animation.n_frames==len(images)
 for i,original in enumerate(images):animation.seek(i);assert animation.convert('RGB').tobytes()==original.tobytes();assert animation.info['duration']==durations[i]
proof=dict(result='BEACH_SCATTER1_MOTION_EXPORT_VERIFIED',file=target.name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),frames=len(images),size=images[0].size,duration_ms=sum(durations),native_pixels_and_durations_exact=True,viewed_samples=[3,13,23,33,41],scope='Sparse actual native mono frames. Only named samples inspected, not full-rate played/headset footage.')
(A/'final-motion.json').write_text(json.dumps(proof,indent=2));print(json.dumps(proof))

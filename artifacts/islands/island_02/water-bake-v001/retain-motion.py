"""Retain unmodified native RGB frames and actual sample intervals as lossless WebP."""
from pathlib import Path
import json,hashlib
from PIL import Image
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');A=R/'docs/audits/new-island/2026-09-19-water-bake';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');rows=[]
for kind in ['baseline','candidate']:
 run=B/('aaa18-bake-motion-'+kind+'-1');record=json.loads((run/'result.json').read_text());assert record['result']=='WATER_BAKE1_MOTION_RESTORED' and not record['restore_errors'];times=json.loads((run/'capture-times.json').read_text());images=[Image.open(run/(x['name']+'.png')).convert('RGB') for x in times];durations=[round(1000*(b['complete_host_seconds']-a['complete_host_seconds'])) for a,b in zip(times,times[1:])]+[250];target=A/('water-'+kind+'-motion.webp');images[0].save(target,save_all=True,append_images=images[1:],duration=durations,loop=0,lossless=True,method=4)
 with Image.open(target) as animation:
  assert animation.n_frames==len(images)
  for i,original in enumerate(images):
   animation.seek(i);assert animation.convert('RGB').tobytes()==original.tobytes();assert animation.info['duration']==durations[i]
 rows.append(dict(kind=kind,file=target.name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),frames=len(images),size=images[0].size,duration_ms=sum(durations),native_pixels_and_durations_exact=True))
(A/'motion.json').write_text(json.dumps(dict(result='WATER_BAKE1_MOTION_EXPORT_VERIFIED',videos=rows,viewed_samples={'baseline':[0,20,44],'candidate':[0,20,39]},scope='Native monoscopic editor camera frames, about 3fps at captured timing. Only named samples visually inspected. No obvious parallax discontinuity in those samples; not a full-rate motion/flicker, gameplay or VR pass.'),indent=2));print(json.dumps(rows))

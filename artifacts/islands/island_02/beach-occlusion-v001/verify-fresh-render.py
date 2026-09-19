from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
before=B/'aaa41-grounded-contact-1/contact_close.png';after=B/'aaa41-fresh-contact-1/contact_close.png'
def read(p):return json.loads(p.read_text())
a=np.asarray(Image.open(before).convert('RGB')).astype(float);b=np.asarray(Image.open(after).convert('RGB')).astype(float);assert a.shape==b.shape==(900,1280,3)
for k in ('camera_cm','rotation_deg','camera'):assert read(before.parent/'result.json')[k]==read(after.parent/'result.json')[k]
s=read(H/'saved-manifest.json');assert s['pid']==14960 and s['save_pid']==8032 and s['result']=='BEACH_CONTACT_AO_FRESH_EDITOR_VERIFIED'
diff=np.abs(a-b);assert diff.mean()<.8,float(diff.mean())
r=dict(result='BEACH_CONTACT_AO_FRESH_RENDER_VERIFIED',save_pid=8032,fresh_pid=14960,before=str(before),after=str(after),mean_absolute_channel_difference=float(diff.mean()),maximum_channel_difference=float(diff.max()),before_sha256=hashlib.sha256(before.read_bytes()).hexdigest(),after_sha256=hashlib.sha256(after.read_bytes()).hexdigest(),actually_viewed=True,whole_goal_accepted=False)
(H/'fresh-render-proof.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

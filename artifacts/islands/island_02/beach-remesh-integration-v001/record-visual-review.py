"""Retain captured evidence and the integrated art decision without altering source frames."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;root=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
views=[]
for stage in ('before','after'):
 for key in ('close','profile','float'):
  p=root/f'aaa129-{stage}-{key}-1'/f'shore_{key}.png';dest=H/f'{stage}-{key}.png';assert not dest.exists();shutil.copyfile(p,dest);views.append(dict(file=dest.name,sha256=sha(dest),source=str(p)))
motions=[]
for kind in ('shore','wall'):
 run=root/f'aaa129-{kind}-motion-1';r=json.loads((run/'result.json').read_text());assert r['result']=='BEACH_REMESH1_MOTION_RESTORED' and not r['restore_errors'];rows=json.loads((run/'capture-times.json').read_text())
 for row in rows:assert sha(run/(row['name']+'.png'))==row['sha256']
 motions.append(dict(kind=kind,source=str(run),frames=len(rows),first_seconds=rows[0]['complete_host_seconds'],last_seconds=rows[-1]['complete_host_seconds'],inspected_frames=[0,20,40] if kind=='shore' else [0,19,39],scope=r['scope']))
 text=(H.with_name('shore-review-v001')/'encode-preview.py').read_text().replace('aaa109-caustic-flow-1',f'aaa129-{kind}-motion-1').replace('cliff-caustics-preview.gif',f'{kind}-preview.gif')
 helper=H/f'encode-{kind}-preview.py';helper.write_text(text);exec(compile(text,str(helper),'exec'),{'__file__':str(helper)})
r=dict(decision='retain_working_revision',whole_goal_accepted=False,stills=views,motion=motions,
 gains=['Smoother curved beach-to-water surface in matched close, profile and float views.','Broader readable sand bed, with adjusted stones meeting the surface.','Sampled native sequence shows moving water and changing cliff light; no discontinuity observed in inspected frames.'],
 remaining=['Shallower water reads greener than previous cyan; retain as an integrated palette review item.','Near-jetty bank still has a visible steep section; do not claim a uniformly shallow landing beach.','Cliff and overall AAA visual acceptance, played flight/taxi/boarding and stereo performance remain separate.'],
 decision_scope='Retain this geometry/atlas/contact revision for a production checkpoint after cost and save/reopen checks. This is not final user or AAA acceptance.')
(H/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')

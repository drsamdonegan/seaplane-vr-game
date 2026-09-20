"""Record only the three actual packaged PNGs inspected in this art pass."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');run=R/'gates/journey-package/runtime-beach-tufts-review-1'
rows=[]
for name in ('contact_close','grass_mid','bowl_waterline'):
 p=run/(name+'.png');rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
r=dict(result='PACKAGED_BEACH_TUFTS_VISUALLY_REVIEWED',actually_viewed=rows,observations={
 'contact_close':'Retained fuller basal blade clump is present beside the grounded pebbles. Fine seedhead edges still alias; pale shaded sand and cliff foot remain consistent with the editor revision.',
 'grass_mid':'Existing clump placements stay sparse on the open beach; the short copies add body without creating an overgrown carpet. This is a modest local improvement, not final vegetation acceptance.',
 'bowl_waterline':'Compact enclosed lagoon, wooded rim, pale beach, tent, barrel jetty and turquoise water remain present. This distant view does not establish close grass quality or solve the open water-reflection issue.'},
 scope='Three actual 1600x900 packaged mono images inspected. Camera-proof images captured but not separately visually reviewed. No normal played arrival, firing/AI encounter, headset or final AAA acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])

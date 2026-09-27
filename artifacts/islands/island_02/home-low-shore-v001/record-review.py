"""Record only images personally inspected during this stage."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent
names=['home_shore_wide','home_low_above','home_low_oblique','home_water','home_aerial','small_beach','small_aerial'];rows=[]
for name in names:
 p=H/('final-'+name+'.png');rows.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
r=dict(reviewed=True,native_accepted_for_delivery=True,native_views_reviewed=rows,packaged_review_pending=True,packaged_views_reviewed=[],scope='Incremental approval of thicker home lower rock profile from seven personally inspected final native views. Both island compositions retain their current appearance.',remaining=['Angular upper shelf outline and smooth bank-to-cliff blends remain','Broader both-island art, motion, performance and user review remain incomplete'],flight_tests=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(r,indent=2));print('Seven final native views recorded')

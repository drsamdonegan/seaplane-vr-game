"""Record the six actual packaged images personally inspected in this turn."""
from pathlib import Path
import json,hashlib
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proof=json.loads((H/'runtime-verification.json').read_text());assert proof['result']=='PACKAGED_SCENERY_CAPTURED' and proof['exit_code']==0 and proof['camera_calls']==6
review=json.loads((H/'visual-review.json').read_text());assert review['packaged_review_pending'];rows=[]
for p in proof['views']:
 name='delivered-'+Path(p['file']).name;assert sha(H/name)==p['sha256'];rows.append(dict(file=name,sha256=p['sha256']))
review.update(packaged_review_pending=False,packaged_views_reviewed=rows,packaged_review_by='Codex actual-image inspection',packaged_observation='Revised upper-cliff relief persists in the packaged close and coast views. Wooded rise, shoreline water and smaller island aerial/beach appearance retain the accepted composition. Scoped improvement accepted for delivery; remaining transition/forest-edge limitations stay on the art queue.',whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2));print('Six packaged views reviewed; scoped art delivery accepted.')

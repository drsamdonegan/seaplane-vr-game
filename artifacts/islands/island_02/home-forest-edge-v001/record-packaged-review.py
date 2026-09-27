"""Record the six actual packaged images personally inspected after runtime exit 0."""
from pathlib import Path
import json,hashlib
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
runtime=json.loads((H/'runtime-verification.json').read_text());assert runtime['exit_code']==0 and runtime['camera_calls']==6
p=H/'visual-review.json';r=json.loads(p.read_text());assert r['native_accepted_for_delivery'] and r['packaged_review_pending']
rows=[]
for v in runtime['views']:
 name='delivered-'+v['name']+'.png';assert sha(H/name)==v['sha256'];rows.append(dict(file=name,sha256=v['sha256']))
r.update(packaged_review_pending=False,packaged_views_reviewed=rows,packaged_findings=['Low irregular shrubs soften the larger-island outer forest floor. Mature canopy and open gaps remain.','Larger-island coast and aerial retain accepted limestone relief, wooded rise and coastal water.','Smaller lagoon, arch, beach, clear water and short barrel jetty remain intact.'],whole_goal_accepted=False,flight_tests=False)
p.write_text(json.dumps(r,indent=2)+'\n');print('Six actual packaged views reviewed; scoped improvement accepted, NI-AAA incomplete.')

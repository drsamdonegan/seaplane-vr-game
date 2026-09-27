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
r.update(packaged_review_pending=False,packaged_views_reviewed=rows,packaged_findings=['Larger-island close/coast views preserve the softened continuous cliff join. Short dark crevices and a smoother upper face remain visible; no new large tears or hanging rock forms observed.','Wooded rise, eastern crest, foliage composition and clear coastal water remain coherent in the wider views. Uniform forest-edge trunk band remains a priority.','Home aerial retains lagoon, broad wooded silhouette and cyan coastal shelf. Small aerial retains compact enclosed lagoon, rock arch and offshore rocks; small beach retains limestone, sand, clear shallows, tent and barrel jetty.'],whole_goal_accepted=False,flight_tests=False)
p.write_text(json.dumps(r,indent=2)+'\n');print('Six actual packaged views reviewed; scoped improvement accepted, NI-AAA incomplete.')

"""Run only after personally reviewing all six actual package images."""
from pathlib import Path
import json,hashlib
H=Path(__file__).absolute().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
runtime=json.loads((H/'runtime-verification.json').read_text());assert runtime['exit_code']==0 and runtime['camera_calls']==6;p=H/'visual-review.json';r=json.loads(p.read_text());assert r['native_accepted_for_delivery'] and r['packaged_review_pending'];rows=[]
for v in runtime['views']:
 name='delivered-'+v['name']+'.png';assert sha(H/name)==v['sha256'];rows.append(dict(file=name,sha256=v['sha256']))
r.update(packaged_review_pending=False,packaged_views_reviewed=rows,packaged_findings=['The larger-island forest-edge views retain bark and foliage shading with the large protruding soil charts removed. Thin soil ledges and small remnants remain queued.','The home beach roots remain grounded and the larger island aerial silhouette and water are preserved.','The smaller island lagoon, arch, beach and jetty retain the accepted environment.'],persisted_view_note='Initial persisted editor shots had incomplete bark texture streaming and are not used for surface-quality acceptance. Six loaded native root-clean images and six packaged images own the visual review.',whole_goal_accepted=False,flight_tests=False);p.write_text(json.dumps(r,indent=2)+'\n');print('Actual packaged scenery reviewed; scoped correction accepted, whole goal incomplete.')

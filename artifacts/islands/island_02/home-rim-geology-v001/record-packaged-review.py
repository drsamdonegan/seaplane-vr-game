"""Run only after personally inspecting all six delivered scenery images."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
p=H/'visual-review.json';review=json.loads(p.read_text())
proof=json.loads((H/'runtime-verification.json').read_text())
assert proof['result']=='PACKAGED_SCENERY_CAPTURED' and proof['exit_code']==0
names=['rim_coast','root_outer_wide','home_water','home_aerial','small_aerial','small_beach']
assert {v['name'] for v in proof['views']}==set(names)
rows=[]
for name in names:
 file='delivered-'+name+'.png';digest=hashlib.sha256((H/file).read_bytes()).hexdigest()
 assert digest==next(v['sha256'] for v in proof['views'] if v['name']==name)
 rows.append(dict(file=file,sha256=digest))
review.update(packaged_review_pending=False,packaged_views_reviewed=rows,
 packaged_observations=[
  'The rebuilt upper home coast and continuous wooded rim persist in the packaged scene; the large inflated folds are reduced.',
  'The affected trees are now on the wooded crest. Local angular soil/stone facets and rather uniform bedding still need art refinement.',
  'Home waterline and aerial composition retain the current limestone, planting, beach and sea.',
  'Compact island arch, wooded rim, lagoon, barrel jetty and camp remain intact.',
  'The remaining angular shore transitions need further work; this is not whole-goal visual acceptance.'
 ])
p.write_text(json.dumps(review,indent=2)+'\n')
print('Recorded six personally inspected packaged scenery views.')

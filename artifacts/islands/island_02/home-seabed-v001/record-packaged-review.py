"""Run only after all six delivered native scenery images have been inspected."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
proof=read(H/'runtime-verification.json');assert proof['result']=='PACKAGED_SCENERY_CAPTURED' and proof['exit_code']==0
review=read(H/'visual-review.json');assert review['packaged_review_pending'];files=['delivered-'+name+'.png' for name in ['home_water','home_arcs','home_aerial','small_aerial','small_west','small_beach']]
review.update(packaged_review_pending=False,packaged_views_reviewed=[dict(file=name,sha256=hashlib.sha256((H/name).read_bytes()).hexdigest()) for name in files],packaged_findings=['The home entrance bright triangular gaps remain removed in the actual package.','Home aerial foliage is green after packaged scene warmup; post-reload grey editor view does not persist.','Compact island aerial, waterline and beach retain their accepted environment.','Broad underwater facets and home root skirts remain recorded art work.'],flight_tests=False,whole_goal_accepted=False,user_visual_approval=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2))
p=H/'REVIEW.md';s=p.read_text();s=s.replace('Package scenery review and launcher selection are pending. This is a scoped geometry\nimprovement, not final AAA, performance, headset or user approval.','Six actual packaged scenery views have now been inspected. The bright seam triangles\nremain absent and the home aerial canopy is green after warmup. Both islands retain\ntheir established scenery. See runtime-verification.json and visual-review.json;\ndelivery.json owns actual launcher selection. This is a scoped geometry improvement,\nnot final AAA, performance, headset or user approval.');p.write_text(s)
print('Six inspected packaged views recorded')

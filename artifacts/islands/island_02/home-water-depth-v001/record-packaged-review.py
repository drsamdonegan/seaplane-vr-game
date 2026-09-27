"""Run only after viewing all six delivered images."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
proof=read(H/'runtime-verification.json');assert proof['result']=='PACKAGED_SCENERY_CAPTURED' and proof['exit_code']==0
review=read(H/'visual-review.json');assert review['packaged_review_pending']
files=['delivered-'+name+'.png' for name in ['home_water','home_arcs','home_aerial','small_aerial','small_west','small_beach']]
review.update(packaged_review_pending=False,packaged_views_reviewed=[dict(file=name,sha256=hashlib.sha256((H/name).read_bytes()).hexdigest()) for name in files],packaged_findings=['The sharp offshore colour polygon remains absent in the actual package; the home entrance has a continuous turquoise-to-blue transition.','Home aerial woods, cliff relief and beach scenery retain the existing treatment.','Compact island aerial, waterline and beach retain their accepted environment.','Home tree-root skirts remain the next art priority.'],flight_tests=False,whole_goal_accepted=False,user_visual_approval=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2))
p=H/'REVIEW.md';s=p.read_text(encoding='utf-8');s=s.replace('Packaged evidence is added after its actual review.','Six actual packaged scenery images have now been inspected; the offshore polygon\nremains absent and both islands retain their established scenery. Delivery.json owns\nthe verified launcher selection.');p.write_text(s,encoding='utf-8')
print('Six inspected packaged views recorded')

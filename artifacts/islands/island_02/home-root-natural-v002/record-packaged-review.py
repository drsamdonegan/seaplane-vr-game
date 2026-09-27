"""Run after personally viewing all six delivered PNGs."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
proof=read(H/'runtime-verification.json');assert proof['result']=='PACKAGED_SCENERY_CAPTURED' and proof['exit_code']==0
review=read(H/'visual-review.json');assert review['packaged_review_pending'];names=['root_slope','root_ledge_wide','root_rim','home_aerial','small_aerial','small_beach']
review.update(packaged_review_pending=False,packaged_views_reviewed=[dict(file='delivered-'+n+'.png',sha256=hashlib.sha256((H/('delivered-'+n+'.png')).read_bytes()).hexdigest()) for n in names],packaged_findings=['The woodland slope root no longer has the pale soil platform.','The two former floating cliff trees sit on the upper wooded ledge, and the corrected outer tree sits on visible rim soil.','Both aerial views retain their woodland, pale cliffs and turquoise water composition.','The compact beach retains its tent, short barrel jetty and clear shallows. Its angular water boundary remains outside this planting pass.'],flight_tests=False,whole_goal_accepted=False,user_visual_approval=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2));p=H/'REVIEW.md';s=p.read_text(encoding='utf-8').replace('Packaged evidence is added after its actual review.','Six actual packaged scenery images have now been inspected. The reviewed root\nimprovements are visible in the built game, and both islands retain their established\nappearance. Delivery.json records the selected build.');p.write_text(s,encoding='utf-8');print('Six inspected packaged scenery images recorded')

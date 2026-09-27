"""Run only after inspecting all six actual packaged scenery images."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
proof=read(H/'runtime-verification.json');assert proof['result']=='PACKAGED_SCENERY_CAPTURED' and proof['exit_code']==0
review=read(H/'visual-review.json');assert review['packaged_review_pending']
names=['root_close','root_beach','home_glade_close','home_aerial','small_aerial','small_beach']
review.update(packaged_review_pending=False,packaged_views_reviewed=[dict(file='delivered-'+n+'.png',sha256=hashlib.sha256((H/('delivered-'+n+'.png')).read_bytes()).hexdigest()) for n in names],packaged_findings=['The reviewed woodland foreground root and beach tree meet their terrain without the old pale scanned-soil platforms.','The glade retains its canopy and rocks with fewer bright artificial root bases; unresolved platforms remain farther into the woods.','Both island aerials retain the established woodland, limestone and turquoise water appearance.','The compact beach retains its tent, short floating barrel jetty and shoreline dressing. Existing angular shore/water transitions remain for a later art pass.'],flight_tests=False,whole_goal_accepted=False,user_visual_approval=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2))
p=H/'REVIEW.md';s=p.read_text();s=s.replace('Packaged evidence is added after its actual review.','Six actual packaged scenery images have now been inspected. The root improvements\nare visible in the built game. Both island aerials and the compact beach retain\ntheir established appearance. Delivery.json records the selected build.');p.write_text(s)
print('Six inspected packaged scenery views recorded')

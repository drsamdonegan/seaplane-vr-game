"""Record only captures actually inspected by the agent."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent
files=['before-home_arcs.png','join-candidate-home_arcs.png','join-candidate-home_aerial.png','lod-candidate-home_arcs.png','lod-candidate-home_water.png','lod-candidate-small_beach.png','persisted-home_arcs.png','persisted-home_water.png','persisted-home_aerial.png','persisted-small_beach.png']
review=dict(reviewed=True,scope='Agent visual review of native scenery for a bounded submerged geometry repair',native_views_reviewed=[dict(file=p,sha256=hashlib.sha256((H/p).read_bytes()).hexdigest()) for p in files],findings=['Bright entrance seam triangles removed in matched close native views.','Original cliffs, clear turquoise water, beach and compact scenery remain intact.','Broad underwater colour facets remain; recorded separately in NEXT-ART.md.','Immediate post-reload home aerial has grey foliage; package warmup review must confirm restored colour.'],packaged_review_pending=True,packaged_views_reviewed=[],flight_tests=False,whole_goal_accepted=False,user_visual_approval=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2))
print('Ten actual native captures recorded; packaged review pending')

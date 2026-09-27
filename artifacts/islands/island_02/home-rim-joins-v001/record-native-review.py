"""Record views personally inspected during the H215 native review."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
names=[
 'final-root_outer_wide.png','final-rim_water.png','final-rim_coast.png',
 'final-rim_top.png','final-home_aerial.png','final-home_water.png',
 'persisted-rim_coast.png','persisted-root_outer_wide.png',
 'persisted-small_aerial.png','persisted-small_beach.png']
rows=[dict(file=n,sha256=hashlib.sha256((H/n).read_bytes()).hexdigest()) for n in names]
review=dict(reviewed=True,packaged_review_pending=True,native_views_reviewed=rows,
 packaged_views_reviewed=[],
 accepted_increment='More continuous shading across the existing home plateau/coast perimeter; geometry and materials are retained.',
 observations=[
  'The shared edge reads more continuously in the waterline and coast views.',
  'The rounded upper cliff lobes and thin dark creases remain visible at close range; this increment does not finish the upper coast sculpt.',
  'Trees are green in the persisted coast and rim views; temporary pale preview foliage is not present in those saved-scene views.',
  'Home aerial and lagoon scenery retain the existing composition.',
  'Compact island arch, wooded rim, lagoon, beach and barrel jetty remain intact.',
  'Angular beach/water boundaries are still visible and remain an art priority.'
 ],flight_tests=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
print('Recorded ten personally inspected native views. Packaged review remains pending.')

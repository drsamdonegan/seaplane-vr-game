"""Record the six packaged images personally inspected in this stage."""
from pathlib import Path
import hashlib
import json

H = Path(__file__).parent
path = H / 'visual-review.json'
review = json.loads(path.read_text())
names = ('home_shore_wide', 'home_low_above', 'home_water', 'home_aerial',
         'small_aerial', 'small_beach')
review['packaged_views_reviewed'] = [
    dict(file=f'delivered-{name}.png', sha256=hashlib.sha256(
        (H / f'delivered-{name}.png').read_bytes()).hexdigest())
    for name in names
]
review['packaged_review_pending'] = False
review['packaged_accepted_for_incremental_delivery'] = True
review['packaged_observations'] = [
    'Fuller submerged home rock foot is present; angular upper bank outline remains.',
    'Both islands retain their current lagoon, woodland and coast composition.',
    'Compact beach/jetty and clear shallow water remain intact.',
    'Several small home-bank plants visible in editor are absent in runtime. The prior H217 delivered-home_shore_wide view was opened and shows the same absence. Cause remains unqualified; this is not an H218 placement change.',
]
review['remaining'].append('Investigate existing editor/runtime visibility difference for small home-bank plants without duplicating their placements')
path.write_text(json.dumps(review, indent=2) + '\n')
print('Six packaged images reviewed; broader art goal remains open.')

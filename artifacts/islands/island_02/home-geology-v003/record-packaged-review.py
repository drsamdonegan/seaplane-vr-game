"""Record the six packaged PNGs actually inspected after scenery capture."""
from pathlib import Path
import json
H=Path(__file__).parent
p=H/'visual-review.json'
review=json.loads(p.read_text())
capture=json.loads((H/'runtime-verification.json').read_text())
assert capture['result']=='PACKAGED_SCENERY_CAPTURED' and len(capture['views'])==6
review.update(
    result='NATIVE_AND_PACKAGED_COAST_INCREMENT_REVIEWED',
    packaged_review_pending=False,
    packaged_views_reviewed=[dict(name=r['name'],file='delivered-'+r['name']+'.png',sha256=r['sha256']) for r in capture['views']],
    packaged_findings=[
        'The rebuilt lower eastern coast retains the reviewed finer limestone layers; no open shoreline gap is visible in the medium or close view.',
        'Upper coast folds remain bulky and locally pinched; the home lagoon wall also retains coarse repeated forms. Neither is final AAA acceptance.',
        'The larger island retains varied dense canopy and turquoise shallows in the aerial view. Its distant canopy still disappears in the small-island aerial background.',
        'Small-island aerial and beach views retain limestone, canopy, clear shallows, camp and barrel jetty. This revision did not change their source assets.',
        'The home water-level view retains ripples and lagoon reflections. Further reference-led improvement remains in the art queue.'
    ],
    full_AAA_accepted=False,
    user_visual_approval=False,
    flight_tests=False,
    performance_qualified=False,
)
p.write_text(json.dumps(review,indent=2)+'\n')
print('Six actual packaged views reviewed; whole art goal remains incomplete.')

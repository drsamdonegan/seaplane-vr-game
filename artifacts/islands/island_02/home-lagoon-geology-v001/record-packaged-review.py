"""Record the six packaged PNGs actually inspected after scenery capture."""
from pathlib import Path
import json
H=Path(__file__).parent;p=H/'visual-review.json'
review=json.loads(p.read_text());capture=json.loads((H/'runtime-verification.json').read_text())
assert capture['result']=='PACKAGED_SCENERY_CAPTURED' and len(capture['views'])==6
review.update(result='NATIVE_AND_PACKAGED_LAGOON_INCREMENT_REVIEWED',packaged_review_pending=False,
    packaged_views_reviewed=[dict(name=r['name'],file='delivered-'+r['name']+'.png',sha256=r['sha256']) for r in capture['views']],
    packaged_findings=[
        'The home water and garden views retain the finer ledges behind the jetty, with continuous visible shoreline and clear shallow water.',
        'The unchanged home beach wall retains oversized folds and thin stretched upper features. These are a next art priority, not final AAA acceptance.',
        'The home aerial retains dense green canopy and turquoise margins; its canopy disappears at the much longer distance in the smaller-island aerial background.',
        'The small-island aerial and beach retain the compact wooded lagoon, pale limestone, clear shallows, tent and barrel jetty. Their source assets were unchanged.',
        'Some repeated rock/canopy patterns and broad transition bands remain on the larger island. Continue reference-led art refinement.'
    ],full_AAA_accepted=False,user_visual_approval=False,flight_tests=False,performance_qualified=False)
p.write_text(json.dumps(review,indent=2)+'\n')
print('Six actual packaged views reviewed; full art goal remains active.')

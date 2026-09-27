"""Record findings after inspecting all six delivered native captures."""
from pathlib import Path
import hashlib
import json

H = Path(__file__).parent
runtime = json.loads((H / 'runtime-verification.json').read_text(encoding='utf-8'))
assert runtime['result'] == 'PACKAGED_SCENERY_CAPTURED'
assert runtime['exit_code'] == 0 and len(runtime['views']) == 6
review = json.loads((H / 'visual-review.json').read_text(encoding='utf-8'))
views = []
for row in runtime['views']:
    file = 'delivered-' + row['name'] + '.png'
    with (H / file).open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    assert digest == row['sha256']
    views.append(dict(name=row['name'], file=file, sha256=digest))
review.update(
    result='SAVED_AND_PACKAGED_THREE_WALL_INCREMENT_REVIEWED',
    packaged_review_pending=False,
    packaged_views_reviewed=views,
    packaged_findings=[
        'Home back and entry views show finer broken horizontal ledges, replacing coarse rounded forms on the three delivered walls.',
        'Smooth vertical joining bands remain conspicuous. The right-entry view also shows inherited thin upper rock fins and the coarse Beach02A wall, which remains held.',
        'The packaged canopy has green cutout leaves; the earlier grey opaque-card capture was a texture warmup artifact. Some thin or speckled planting and abrupt rock-to-canopy transitions still need art work.',
        'Home beach retains pale sand, scattered stones and turquoise water, but the shore slope, water edge and plant placement need more natural transitions.',
        'The small-island views retain the wooded rim, enclosed lagoon, layered limestone, beach, tent and barrel jetty. These views do not establish full AAA acceptance.',
        'The home island is visibly bare at the distance shown in small_aerial. A useful distant canopy silhouette remains necessary.',
        'Home water remains turquoise with ripples and reflections. Refresh its captured scenery reflection after the remaining geology changes.'
    ],
    full_AAA_accepted=False,
    user_visual_approval=False,
    flight_tests=False,
    performance_qualified=False,
)
(H / 'visual-review.json').write_text(json.dumps(review, indent=2) + '\n', encoding='utf-8')
print('Six delivered scenery images inspected and findings recorded.')

"""Record native views actually inspected during canonical integration."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
DATA=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def images(reopened=False):
    views=[('aerial','whole_island.png'),('wide','whole_lagoon.png')]
    if not reopened:views += [('flank','shore_flank.png'),('arch','arch_passage.png'),('home','home_water.png')]
    rows=[]
    for view,file in views:
        name=('reopened-' if reopened else '')+view;run='aaa02-shape-retain-'+name+'-1';p=DATA/run/file
        assert read(p.parent/'result.json')['result']=='CAPTURE_REQUESTED'
        rows.append(dict(run=run,path=str(p),audit=name+'.png',sha256=sha(p),viewed=True))
    return rows
if sys.argv[1]=='integration':
    assert read(DATA/'aaa02-shape-retain-check-1/result.json')['result']=='V34_CHECK_PASS'
    p=HERE/'integration-review.json';assert not p.exists()
    p.write_text(json.dumps(dict(decision='RETAIN_QUALIFIED_LAGOON_SHAPE_CANOPY_DEPTH',images=images(),
      qualified_shape_review_sha256=sha(HERE.with_name('lagoon-shape-v002')/'visual-review.json'),
      qualified_depth_review_sha256=sha(HERE.with_name('lagoon-shape-depth-v001')/'visual-review.json'),
      findings=['Aerial composition, headland, full tree crowns and water read match the qualified candidate.','Wide/flank views preserve qualified relief and clear water; pale ground/shore band and repetitive cliff fragments remain unfinished.','Arch passage is visibly open and retains its connected rock sides.','Home scene and water read remain consistent with the warmed baseline.','Thin bright vertical streaks at outer coast are also visible in the previously qualified aerial; pre-existing artifact requires diagnosis, not hidden by framing.'],
      full_AAA_complete=False,moving_or_performance_approval=False),indent=2)+'\n')
else:
    assert sys.argv[1]=='reopened' and read(HERE/'retention.json')['result']=='V34_C25_SAVED_REOPENED'
    p=HERE/'reopened-review.json';assert not p.exists()
    p.write_text(json.dumps(dict(result='REOPENED_COMPOSITION_VISUALLY_PRESERVED',images=images(True),finding='Reopened aerial and lagoon preserve the reviewed terrain, fuller canopy and water. Outstanding pale ground, shore band, repetitive geology and outer coast streaks remain recorded.',full_AAA_complete=False),indent=2)+'\n')
print(p.name+' saved')

from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files=['before-home_transition.png','compiled-home_transition.png','before-home_far_side.png','compiled-home_far_side.png','compiled-home_distant.png','compiled-home_midrange.png','compiled-home_water.png','persisted-home_transition.png','persisted-home_glade.png']
review=dict(result='SAVED_NATIVE_HOME_CANOPY_REVIEWED',reviewed=True,views=[dict(file=n,sha256=sha(H/n)) for n in files],
    findings=['Offshore comparison pairs replace a bare brown top with a dense, varied green skyline.',
        'The reopened transition view retains the far woodland; the reopened glade retains individual leaves, branches, varied tree heights and exposed ground.',
        'The compiled lagoon-water view keeps pale limestone relief, turquoise shallows and near trees. Broad smooth cliff seams and planting/shore transitions remain visible art work.',
        'The shader-stage compilation failure was corrected before acceptance; all eighteen new materials compile without errors.'],
    packaged_review_pending=True,whole_goal_accepted=False,flight_tests=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');a=text.index('Native editor9240 ACTIVE');b=text.index('Full NI-AAA remains active',a)
text=text[:a]+'''Native editor9240 closed exit0; waiter95895 complete.
All18native variants saved as72new assets. The map reopened exact677actors;
only18home tree mesh/cull bindings change. Original close/middle render buffers,
material slots, bounds, collision settings and source18asset bytes remain exact.
Map SHA f45542c4abcbb8a502174fb00b5acdc24ae33582e9dc555ff3bef1aafff3c44e.
All18far materials compile clean after moving crown normals to VertexInterpolator
VS/PS; direct PreSkinnedPosition pixel use failed earlier. No global cvars changed.
Offshore before/after pairs and persisted transition/glade views actually reviewed.
Each far crown12triangles; middle8116. Atlas2048x1024, six source-derived views.
Native helper OWNER=None and temporary dispatcher restored exact.
Build home-canopy-distance-1 ACTIVE, wrapper waiter69566. First proposed build name
home-canopy-beauty-1 already existed; its guard stopped before work, archive preserved.
Both launchers still select H203 home-lagoon-beauty-4 until current package review.
NEXT: complete build, prepare-runtime.py, launch-runtime.ps1, review six actual
scenery images, restore generated logs, select delivery and scoped commit.
No flight tests. New source and native asset folders are D-backed.
''' +text[b:];p.write_text(text,encoding='utf-8')
print('Native visual findings and current delivery checkpoint recorded.')

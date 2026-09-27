from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v002')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert json.loads((H/'editor-exit.json').read_text(encoding='utf-8-sig'))['exit_code']==0
dispatcher=R/'scripts/game/new_island_rock_patch_native.py'
assert "sub='home-lagoon-geology-v003'" in dispatcher.read_text(encoding='utf-8')
dispatcher.write_bytes((H/'dispatcher.before.py').read_bytes())
assert sha(dispatcher)==json.loads((H/'before.json').read_text())['files']['scripts/game/new_island_rock_patch_native.py']
native=H/'native.py';native.write_text(native.read_text(encoding='utf-8').replace('OWNER=15728','OWNER=None'),encoding='utf-8')
for name in ['prepare-runtime.py','finish-delivery.py','select-delivery.py','launch-runtime.ps1','restore-build-logs.ps1','audit-closure.py','stage-scoped.py']:
    text=(P/name).read_text(encoding='utf-8').replace('home-lagoon-geology-v002','home-lagoon-geology-v003').replace('aaa202','aaa203').replace('home-lagoon-beauty-3','home-lagoon-beauty-4')
    if name=='select-delivery.py':text=text.replace('home-lagoon-beauty-2','home-lagoon-beauty-3')
    if name=='prepare-runtime.py':
        text=text.replace("['home_back','home_entry','home_right_entry','home_beach','small_aerial','small_beach']","['home_beach_wall','home_water','home_back','home_right_entry','small_aerial','small_beach']")
        text=text.replace('after rear and entrance home-lagoon limestone changes; Beach02A study remains held','after beach-side home-lagoon limestone and shared backing integration')
    (H/name).write_text(text,encoding='utf-8')
review=dict(result='SAVED_NATIVE_BEACH_WALL_INCREMENT_REVIEWED',reviewed=True,packaged_review_pending=True,
    findings=['Beach-side central surface now has finer fractured ledges, consistent with the surrounding revised walls.',
    'Broad smooth joins, old upper crest forms and abrupt planting transitions remain visible and need further art work.',
    'The first clay right-entry camera did not frame Beach02A; a focused clay pair and matched native before/preview/persisted views were actually inspected.',
    'The attempted close camera was inside the terrain and is excluded from visual evidence. The correctly framed beach-wall and water views are the valid comparisons.'],
    native_views=[dict(file=name,sha256=sha(H/name)) for name in ['before-home_beach_wall.png','preview-home_beach_wall.png','preview-home_water.png','persisted-home_beach_wall.png','persisted-home_water.png']],
    full_AAA_accepted=False,user_visual_approval=False,flight_tests=False,performance_qualified=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2),encoding='utf-8')
ignore=H/'.gitignore';ignore.write_text(ignore.read_text(encoding='utf-8').rstrip()+'\n*-before-prune.fbx\n*-before-prune.npz\n',encoding='utf-8')
print('Native owners closed, dispatcher restored; delivery helpers prepared for home-lagoon-beauty-4.')

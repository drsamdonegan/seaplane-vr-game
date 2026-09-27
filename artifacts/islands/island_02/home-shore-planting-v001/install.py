from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('home-canopy-distance-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'editor-owner.json')['pid']==5576
before=read(P/'before.json');saved=read(P/'saved-manifest.json');closed=read(P/'closure-audit.json')
for p,d in saved['packages'].items():assert sha(R/p)==d,p
for p in before['files']:
    if p.endswith('.umap'):before['files'][p]=saved['map_sha256']
    elif p=='tools/psvr2/.local/machine.json':before['files'][p]=closed['selectors'][0]['sha256']
    assert sha(R/p)==before['files'][p],p
before.update(previous_turn='PROGRESS',head='8d55a97d16c1b04d851bd374c2740daa3accb0e8',previous_progress='8d55a97',scope='Natural home beach planting using the accepted compact island palette.')
(H/'before.json').write_text(json.dumps(before,indent=2))
p=R/'scripts/game/new_island_rock_patch_native.py';assert p.read_bytes()==(H/'dispatcher.before.py').read_bytes()
text=p.read_text();needle="    if mode.startswith('DISTANT_BRANCH1_'):";assert needle in text
text=text.replace(needle,"    if mode.startswith('HOME_SHORE_PLANTING1_'):\n        sub='home-shore-planting-v001';mode=mode.removeprefix('HOME_SHORE_PLANTING1_')\n    elif mode.startswith('DISTANT_BRANCH1_'):",1)
text=text.replace("sub/'native-pilot.py'","sub/('native.py' if sub=='home-shore-planting-v001' else 'native-pilot.py')");p.write_text(text)
(H/'capture.py').write_text((P/'capture.py').read_text().replace('HOME_CANOPY_DISTANCE1_','HOME_SHORE_PLANTING1_').replace('aaa204-','aaa205-'))
(H/'views.json').write_bytes((P/'views.json').read_bytes())
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');note='''**AAA205 LIVE — home shore planting.**
Previous turn PROGRESS:8d55a97d16c1b04d851bd374c2740daa3accb0e8.
H205=artifacts/islands/island_02/home-shore-planting-v001 (D-backed).
Native editor5576 ACTIVE, waiter56132. Helper OWNER5576; temporary dispatcher
installed, original saved at H205/dispatcher.before.py. No scene edits yet.
NEXT: inspect current home grass against compact beach tufts, capture fresh beach
views, improve a focused patch and expand only after visual review. Preserve bare
beach/rock openings from references. Delivered map/build still H204:
home-canopy-distance-1 selected by both launchers. NI-AAA active; no flight tests.

''';assert '**AAA205 LIVE' not in text;p.write_text(text.replace('**AAA204 DELIVERED',note+'**AAA204 DELIVERED',1),encoding='utf-8')
print('H205 inspection helper and live checkpoint installed.')

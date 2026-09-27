from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v003')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'editor-owner.json')['pid']==19028
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='cc43a49e24796bd3caf78b54f9da5699c1495437'
audit=read(P/'closure-audit.json');saved=read(P/'saved-manifest.json');before=read(P/'before.json')
for p,d in saved['packages'].items():assert sha(R/p)==d
for p in before['files']:
    if p.endswith('.umap'):before['files'][p]=saved['map_sha256']
    elif p=='tools/psvr2/.local/machine.json':before['files'][p]=audit['selectors'][0]['sha256']
    assert sha(R/p)==before['files'][p],p
before.update(head='cc43a49e24796bd3caf78b54f9da5699c1495437',previous_progress='cc43a49',scope='Home distant canopy appearance; preserve close foliage and compact island.')
(H/'before.json').write_text(json.dumps(before,indent=2))
p=R/'scripts/game/new_island_rock_patch_native.py';assert p.read_bytes()==(H/'dispatcher.before.py').read_bytes()
text=p.read_text(encoding='utf-8');needle="    if mode.startswith('DISTANT_BRANCH1_'):"
assert needle in text
text=text.replace(needle,"    if mode.startswith('HOME_CANOPY_DISTANCE1_'):\n        sub='home-canopy-distance-v001';mode=mode.removeprefix('HOME_CANOPY_DISTANCE1_')\n    elif mode.startswith('DISTANT_BRANCH1_'):",1)
text=text.replace("sub/'native-pilot.py'","sub/('native.py' if sub=='home-canopy-distance-v001' else 'native-pilot.py')")
p.write_text(text,encoding='utf-8')
cap=(P/'capture.py').read_text().replace('HOME_LAGOON3_','HOME_CANOPY_DISTANCE1_').replace('aaa203-','aaa204-')
(H/'capture.py').write_text(cap)
(H/'.gitignore').write_text('__pycache__/\n*.log\n*.blend1\n')
print('Owned H204 inspection helper installed; prior increment classified PROGRESS.')

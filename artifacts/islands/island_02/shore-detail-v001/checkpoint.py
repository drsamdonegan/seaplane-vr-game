"""Archive this bounded art pass and stage only its declared source/assets/docs."""
from pathlib import Path
import hashlib,json,shutil,zipfile,subprocess,ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
DATA=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-shore-detail'
HERE=Path(__file__).parent
CONTROL=DATA/'aaa04-shore-detail-native-1'

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

record=json.loads((HERE/'retention.json').read_text())
assert json.loads((CONTROL/'closed-readback.json').read_text())['owners']==[]
assert json.loads((CONTROL/'closed-readback.json').read_text())['listeners']==[]
assert json.loads((DATA/'art-native/aaa04-shore-retention-audit-1/result.json').read_text())['result']=='SHORE_AUDIT_PASS'
assert json.loads((DATA/'art-native/aaa04-shore-lagoon-audit-2/result.json').read_text())['result']=='LAGOON_AUDIT_PASS'
pins=json.loads((ROOT/'docs/audits/new-island/2026-09-15-cliff-local-study/manifest.json').read_text())['retained_pins']
map_path='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert pins[map_path]==record['previous_map_sha256'];pins[map_path]=record['map_sha256']
for relative,digest in pins.items():assert sha(ROOT/relative)==digest,relative
for relative,digest in record['asset_packages'].items():assert sha(ROOT/'unreal/SeaplaneVR/Content'/relative)==digest
for name,source in {
    'before-beach.png':'aaa04-shore-before-close-1/shore_close.png',
    'retained-beach.png':'aaa04-shore-beach-mask-close-1/shore_close.png',
    'retained-inner.png':'aaa04-shore-beach-mask-inner-1/inner_wall.png',
    'retained-aerial.png':'aaa04-shore-retained-aerial-1/whole_island.png'
}.items():shutil.copy2(DATA/'art-native'/source,OUT/name)
shutil.copy2(DATA/'art-native/aaa04-shore-final-cost-1/cost-summary.json',OUT/'cost-summary.json')
raw={}
def include(folder,label):
    for p in folder.rglob('*'):
        if p.is_file() and not p.name.startswith('checkpoint-'):raw[label+'/'+p.relative_to(folder).as_posix()]=p
include(CONTROL,'native-controller')
include(DATA/'aaa03-cliff-donor-patch-1','donor-controller')
for request in CONTROL.glob('*-request.json'):
    req=json.loads(request.read_text());run=req.get('arguments',{}).get('arguments',{}).get('run_id')
    if run and (DATA/'art-native'/run).is_dir():include(DATA/'art-native'/run,'art-native/'+run)
include(DATA/'native/aaa04-shore-close-1','native-close')
csv_root=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'
for pattern in ('aaa04-shore-cost-1-*.csv','aaa04-shore-final-cost-1-*.csv'):
    for p in csv_root.glob(pattern):raw['cost-csv/'+p.name]=p
if not (OUT/'raw.zip').exists():
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for key,p in sorted(raw.items()):z.write(p,key)
with zipfile.ZipFile(OUT/'raw.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(raw)
source_roots=[ROOT/'artifacts/islands/island_02'/name for name in ('cliff-patch-v001','shore-detail-v001','damp-beach-sand-source')]
source_files=[]
for folder in source_roots:
    for p in sorted(folder.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            source_files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
manifest=dict(result='FINE_BEACH_DETAIL_RETAINED_ALL_822_NATURAL_PLANTS_PRESERVED',retained_pins=pins,source_files=source_files,asset_packages=record['asset_packages'],raw=dict(files=len(raw),bytes=(OUT/'raw.zip').stat().st_size,sha256=sha(OUT/'raw.zip')),full_AAA_complete=False,owner_closed=True)
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
paths=['.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','scripts/game/new_island_lagoon.json','scripts/game/new_island_lagoon_native.py',map_path]
for folder in source_roots+[OUT,ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShoreDetail_V1']:
    paths.extend(p.relative_to(ROOT).as_posix() for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
paths=sorted(set(paths));(CONTROL/'checkpoint-paths.json').write_text(json.dumps(paths,indent=2)+'\n');(CONTROL/'checkpoint-pathspec.nul').write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(CONTROL/'checkpoint-pathspec.nul'),'--pathspec-file-nul'],cwd=ROOT,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0')
assert set(staged)<=set(paths),set(staged)-set(paths)
(CONTROL/'checkpoint-staged.json').write_text(json.dumps(dict(files=len(staged),paths=staged,pins=pins),indent=2)+'\n')
print(json.dumps(dict(result='SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),map_sha256=record['map_sha256'])))

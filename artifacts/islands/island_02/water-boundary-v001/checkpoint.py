"""Archive exact native receipts and stage only this material-continuity checkpoint."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/water-boundary-v001';OUT=ROOT/'docs/audits/new-island/2026-09-15-substrate-continuity';CONTROL=DATA/'aaa04-water-boundary-native-1'
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
closed=json.loads((CONTROL/'closed-readback.json').read_text());assert closed['owners']==[] and closed['listeners']==[]
for run,result in [('aaa04-water-boundary-lagoon-audit-1','LAGOON_AUDIT_PASS'),('aaa04-water-boundary-retention-audit-1','SUBSTRATE_AUDIT_PASS')]:
    assert json.loads((DATA/'art-native'/run/'result.json').read_text())['result']==result
retention=json.loads((HERE/'retention.json').read_text());pins=json.loads((ROOT/'docs/audits/new-island/2026-09-15-shore-detail/manifest.json').read_text())['retained_pins']
map_path='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';assert pins[map_path]==retention['previous_map_sha256'];pins[map_path]=retention['map_sha256']
for relative,digest in pins.items():assert sha(ROOT/relative)==digest,relative
for name,source in {'before-boundary.png':'aaa04-water-boundary-baseline-1/boundary.png','corrected-boundary.png':'aaa04-water-boundary-continuous-substrate-1/boundary.png','retained-aerial.png':'aaa04-water-boundary-retained-aerial-1/whole_island.png','moving-beach.png':'aaa04-water-boundary-motion-2/native-012.png'}.items():shutil.copy2(DATA/'art-native'/source,OUT/name)
shutil.copy2(DATA/'art-native/aaa04-water-boundary-cost-2/cost-summary.json',OUT/'cost-summary.json')
raw={}
def include(folder,label):
    for path in folder.rglob('*'):
        if path.is_file() and not path.name.startswith('checkpoint-'):raw[label+'/'+path.relative_to(folder).as_posix()]=path
include(CONTROL,'controller')
for folder in sorted((DATA/'art-native').glob('aaa04-water-boundary-*')):
    if folder.is_dir():include(folder,'art-native/'+folder.name)
include(DATA/'native/aaa04-water-boundary-close-1','native-close')
assert not (OUT/'raw.zip').exists()
with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,path in sorted(raw.items()):z.write(path,name)
with zipfile.ZipFile(OUT/'raw.zip') as z:
    assert z.testzip() is None and set(z.namelist())==set(raw)
sources=[]
for path in sorted(HERE.rglob('*')):
    if path.is_file() and '__pycache__' not in path.parts:
        if path.suffix=='.py':ast.parse(path.read_text(encoding='utf-8-sig'))
        sources.append(dict(path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=sha(path)))
manifest=dict(result='SUBSTRATE_CONTINUITY_RETAINED_ALL_822_NATURAL_PLANTS_PRESERVED',retained_pins=pins,source_files=sources,raw=dict(files=len(raw),bytes=(OUT/'raw.zip').stat().st_size,sha256=sha(OUT/'raw.zip')),owner_closed=True,full_AAA_complete=False)
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
paths=['.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','scripts/game/new_island_lagoon_native.py','scripts/game/new_island_lagoon.json',map_path]
for folder in (HERE,OUT):paths.extend(path.relative_to(ROOT).as_posix() for path in folder.rglob('*') if path.is_file() and '__pycache__' not in path.parts)
paths=sorted(set(paths));(CONTROL/'checkpoint-paths.json').write_text(json.dumps(paths,indent=2)+'\n');(CONTROL/'checkpoint-pathspec.nul').write_bytes(b'\0'.join(x.encode() for x in paths)+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(CONTROL/'checkpoint-pathspec.nul'),'--pathspec-file-nul'],cwd=ROOT,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=set(paths)
(CONTROL/'checkpoint-staged.json').write_text(json.dumps(dict(paths=staged,pins=pins),indent=2)+'\n')
print(json.dumps(dict(result='SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),map_sha256=retention['map_sha256'])))

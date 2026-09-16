"""Archive a reviewed private shore candidate after the canonical scene is restored."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
DATA=Path('D:/SeaplaneVR-Authoring/new-island');C=ROOT/'gates/mcp/aaa04-shore-cove-native-1';S=C.with_name('aaa04-shore-cove-source-1')
OUT=ROOT/'docs/audits/new-island/2026-09-16-shoreline-cove'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,r):p.write_text(json.dumps(r,indent=2)+'\n')

assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
live=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"@{ owners=@(Get-Process -Name UnrealEditor,blender -ErrorAction SilentlyContinue | Select-Object Id,ProcessName); listeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue | Select-Object LocalPort,OwningProcess) } | ConvertTo-Json -Depth 4"],text=True))
assert not live['owners'] and not live['listeners']
closed=read(C/'closed-readback.json');assert not closed['owners'] and not closed['listeners']
assert read(DATA/'native/aaa04-cove-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
assert read(DATA/'art-native/aaa04-cove-restore-1/result.json')['result']=='SHORE_COVE_EXACT_WORLD_RESTORED'
review=read(H/'visual-review.json');assert review['reviewed_native_images'] and not review['canonical_retained']
base=read(H.with_name('ground-feather-v003')/'retained-packages.json');content=ROOT/'unreal/SeaplaneVR/Content'
actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
assert all(actual.get(k)==v for k,v in base.items())
added={k:v for k,v in actual.items() if k not in base}
expected=set()
for operation in ('import','depth-prepare','material-prepare','material2-prepare'):
    expected.update(read(DATA/('art-native/aaa04-cove-'+operation+'-1/result.json'))['new_packages'])
assert len(expected)==31 and set(added)==expected
assert all(k.startswith(('SeaplaneVR/Islands/Island02/ShorelineCove_V1/','SeaplaneVR/Islands/Island02/ShorelineCoveDepth_V1/','SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V1/','SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2/')) for k in added)
assert actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap']=='44979cc7a4d89646e0f89ff453a65d1c0e23273641f5a79d31f1cadd6477ce50'
m=read(H/'manifest.json');assert sha(H/'DriftwoodCove_ShorelineCove.blend')==m['source_sha256']
assert sha(H.with_name('canopy-v025')/'DriftwoodCove_Canopy.blend')==m['parent_sha256']
assert sha(H.with_name('massing-v034')/'DriftwoodCove_Massing.blend')=='0b9b34374a3cd55b82ebd79cf32c73e2cb50e82177f3f73c2e2db6645972b9ec'
raw={}
for folder in (C,S):
    for p in folder.iterdir():
        if p.is_file() and not p.name.startswith('checkpoint-') and p.name!='verify-head.py':raw['controllers/'+folder.name+'/'+p.name]=p
for folder in sorted((DATA/'art-native').glob('aaa04-cove-*')):
    for p in folder.rglob('*'):
        if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
for p in (DATA/'native/aaa04-cove-editor-close-1').rglob('*'):
    if p.is_file():raw['native-close/'+p.name]=p
target=OUT/'raw.zip';assert not target.exists()
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in sorted(raw.items()):z.write(p,name)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and set(z.namelist())==set(raw)
    for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
files={}
for folder in [H]+[content/'SeaplaneVR/Islands/Island02'/n for n in ('ShorelineCove_V1','ShorelineCoveDepth_V1','ShorelineCoveTransition_V1','ShorelineCoveTransition_V2')]:
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
write(OUT/'manifest.json',dict(result='SHORE_COVE_REVIEWED_CHECKPOINT_CANONICAL_RESTORED',source_sha256=m['source_sha256'],visual_review=review,files=files,raw=dict(files=len(raw),sha256=sha(target)),baseline_packages_exact=len(base),private_new_packages=added,all822_approved_plants_retained=True,full_AAA_complete=False,new_package=False))
paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file())
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=paths
write(C/'checkpoint-paths.json',staged);write(C/'checkpoint-staged.json',dict(files=len(staged),paths=staged,baseline_packages_exact=len(base),new_packages=len(added)))
print(json.dumps(dict(result='SHORE_COVE_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),baseline_packages_exact=len(base),private_new_packages=len(added))))

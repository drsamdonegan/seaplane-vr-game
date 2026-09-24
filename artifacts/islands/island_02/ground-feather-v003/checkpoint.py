"""Archive the closed retained ground revision and stage only its explicit scope."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent;DATA=Path('D:/SeaplaneVR-Authoring/new-island')
CONTROL=ROOT/'gates/mcp/aaa05-ground-shape-native-1';SC=ROOT/'gates/mcp/aaa05-ground-shape-source-1';OUT=ROOT/'docs/audits/new-island/2026-09-16-wooded-ground'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
closed=read(CONTROL/'closed-readback.json');assert not closed['owners'] and not closed['listeners']
assert read(DATA/'native/aaa05-ground-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (CONTROL/'editor.log').read_text()
assert read(DATA/'art-native/aaa05-ground-retain-audit-1/result.json')['result']=='GROUND_SURFACE_V9_AUDIT_PASS'
retained=read(HERE/'retention.json');assert retained['result']=='GROUND_SURFACE_V9_SAVED_REOPENED'
content=ROOT/'unreal/SeaplaneVR/Content';expected=read(HERE/'retained-packages.json')
actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')};assert actual==expected
assert actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap']==retained['map_sha256']
q=read(HERE/'config.json');assert sha(Path(q['source']))==q['source_sha256'];source=read(HERE/'manifest.json');assert sha(Path(source['source']))==source['source_sha256']
raw={}
for folder in (CONTROL,SC):
    for p in folder.iterdir():
        if p.is_file() and not p.name.startswith('checkpoint-') and p.name!='verify-head.py':raw['controllers/'+folder.name+'/'+p.name]=p
for folder in sorted((DATA/'art-native').glob('aaa05-ground-*')):
    if folder.name.startswith(('aaa05-ground-shape-','aaa05-ground-coverage-','aaa05-ground-retain-')):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
for p in (DATA/'native/aaa05-ground-editor-close-1').rglob('*'):
    if p.is_file():raw['native-close/'+p.name]=p
target=OUT/'raw.zip';assert not target.exists()
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in sorted(raw.items()):z.write(p,name)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and set(z.namelist())==set(raw)
    for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
files={}
for folder in [HERE]+[content/'SeaplaneVR/Islands/Island02'/x for x in ('GroundFeather_V3','GroundCoverage_V1','Surface_V9')]:
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
write(OUT/'manifest.json',dict(result='WOODED_GROUND_RETAINED_CHECKPOINT',retention=retained,files=files,raw=dict(files=len(raw),sha256=sha(target)),closed_packages_verified=len(actual),all822_approved_plants_retained=True,full_AAA_complete=False,new_package=False))
paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','scripts/game/new_island_surfaces.json','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'}
paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file())
spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True);subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=paths
write(CONTROL/'checkpoint-paths.json',staged);write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,retention=retained))
print(json.dumps(dict(result='WOODED_GROUND_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),closed_packages_verified=len(actual))))

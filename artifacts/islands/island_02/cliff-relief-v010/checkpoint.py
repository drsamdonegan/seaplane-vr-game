"""Archive a completed visual trial after exact production restoration and shutdown."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v009')
DATA=Path('D:/SeaplaneVR-Authoring/new-island');OUT=ROOT/'docs/audits/new-island/2026-09-16-fracture-exposures'
CONTROLS=[ROOT/'gates/mcp'/n for n in ('aaa03-cliff-relief-source-8','aaa03-cliff-relief-native-9','aaa03-cliff-relief-source-9','aaa03-cliff-relief-native-10')];C=CONTROLS[-1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
live=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"@{ owners=@(Get-Process -Name 'UnrealEditor*',blender,'SeaplaneVR*' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName); listeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue | Select-Object LocalPort,OwningProcess) } | ConvertTo-Json -Depth 4"],text=True))
assert not live['owners'] and not live['listeners']
for version,source_control,native_control in ((9,CONTROLS[0],CONTROLS[1]),(10,CONTROLS[2],CONTROLS[3])):
    source_close=read(source_control/'close-result.json')['structuredContent']['result']
    assert source_close['result']=='CLEAN_CLIFF_RELIEF_SOURCE_CLOSE' and source_close['dirty'] is False
    assert read(DATA/f'native/aaa03-relief{version}-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert 'LogExit: Exiting.' in (native_control/'editor.log').read_text()
    assert read(DATA/f'art-native/aaa03-relief{version}-restore-1/result.json')['result']=='CLIFF_RELIEF_EXACT_WORLD_RESTORED'
assert read(DATA/'native/aaa03-relief10-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
assert read(DATA/'art-native/aaa03-relief10-restore-1/result.json')['result']=='CLIFF_RELIEF_EXACT_WORLD_RESTORED'
assert read(DATA/'art-native/aaa03-relief10-check-1/result.json')['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
review=read(H/'visual-review.json');assert review['retained'] is False and review['full_AAA_complete'] is False
for suffix in ('cost-flank','cost-wide','motion'):
    receipt=read(DATA/f'art-native/aaa03-relief10-{suffix}-1/result.json')
    assert receipt['result']=='CLIFF_DIAGNOSTIC_PASS' and not receipt['restore_errors'] and receipt['error'] is None
assert len(review['motion']['viewed'])==3 and review['motion']['captured_frames']==53
content=ROOT/'unreal/SeaplaneVR/Content';actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
base=read(DATA/'art-native/aaa03-relief9-inspect-1/packages-before.json');assert all(actual.get(k)==v for k,v in base.items())
added={k:v for k,v in actual.items() if k not in base}
assert len(added)==12 and set(added)==set(read(DATA/'art-native/aaa03-relief9-import-1/result.json')['new_packages'])|set(read(DATA/'art-native/aaa03-relief10-import-1/result.json')['new_packages'])
for folder in (H,OLD):
    m=read(folder/'manifest.json');assert sha(Path(m['source']))==m['source_sha256']
assert sha(H.with_name('canopy-v026')/'DriftwoodCove_Canopy.blend')=='6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a'
assert sha(H.with_name('massing-v035')/'DriftwoodCove_Massing.blend')=='7dc7f3866de96e08e4d38410fba739c40ab0351b2010b4fc85f78585b8957d99'
raw={}
for folder in CONTROLS:
    for p in folder.iterdir():
        if p.is_file() and not p.name.startswith('checkpoint-') and p.name!='verify-head.py':raw['controllers/'+folder.name+'/'+p.name]=p
for pattern in ('aaa03-relief9-*','aaa03-relief10-*'):
    for folder in sorted((DATA/'art-native').glob(pattern)):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
for name in ('aaa03-relief9-editor-close-1','aaa03-relief10-editor-close-1'):
    for p in (DATA/'native'/name).rglob('*'):
        if p.is_file():raw['native-close/'+name+'/'+p.name]=p
target=OUT/'raw.zip';assert not target.exists()
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in sorted(raw.items()):z.write(p,name)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and set(z.namelist())==set(raw)
    for name,p in raw.items():
        with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(p)
files={}
for folder in (H,OLD,content/'SeaplaneVR/Islands/Island02/CliffRelief_V9',content/'SeaplaneVR/Islands/Island02/CliffRelief_V10'):
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
write(OUT/'manifest.json',dict(result='CLIFF_RELIEF_STUDY_CHECKPOINT',review=review,files=files,raw=dict(files=len(raw),sha256=sha(target)),all_previous_packages_exact=len(base),new_unbound_packages=added,all822_approved_plants_exact=True,full_AAA_complete=False,canonical_retained=False,new_playable_package=False))
paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file())
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=paths
write(C/'checkpoint-paths.json',staged);write(C/'checkpoint-staged.json',dict(files=len(staged),paths=staged,all_previous_packages_exact=len(base),new_unbound_packages=len(added)))
print(json.dumps(dict(result='CLIFF_RELIEF_STUDY_STAGED',files=len(staged),raw_files=len(raw),all_previous_packages_exact=len(base),new_unbound_packages=len(added))))

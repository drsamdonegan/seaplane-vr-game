"""Archive the complete retained shore revision after clean authoring shutdown."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;Q=H.with_name('shoreline-cove-v002');P=H.with_name('canopy-v026')
DATA=Path('D:/SeaplaneVR-Authoring/new-island');OUT=ROOT/'docs/audits/new-island/2026-09-16-shoreline-retained'
CONTROLS=[ROOT/'gates/mcp'/n for n in ('aaa04-shore-cove-native-2','aaa04-cove-retention-source-1','aaa04-cove-retention-native-1')];C=CONTROLS[-1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
live=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"@{ owners=@(Get-Process -Name 'UnrealEditor*',blender,'SeaplaneVR*' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName); listeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue | Select-Object LocalPort,OwningProcess) } | ConvertTo-Json -Depth 4"],text=True))
assert not live['owners'] and not live['listeners']
assert read(DATA/'native/aaa04-cove-retain-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (C/'editor.log').read_text()
assert read(DATA/'art-native/aaa04-cove-retain-audit-1/result.json')['result']=='V35_C26_RETENTION_AUDIT_PASS'
retained=read(H/'retention.json');assert retained['result']=='V35_C26_SAVED_REOPENED'
assert read(H/'reopened-review.json')['result']=='REOPENED_COMPACT_SHORE_VISUALLY_PRESERVED'
content=ROOT/'unreal/SeaplaneVR/Content';actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
assert actual==read(H/'retained-packages.json')
base=read(DATA/'art-native/aaa04-cove-retain-inspect-1/packages-before.json');mapkey='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert all(actual.get(k)==v for k,v in base.items() if k!=mapkey)
added={k:v for k,v in actual.items() if k not in base}
assert len(added)==22 and set(added)==set(read(DATA/'art-native/aaa04-cove-retain-import-1/result.json')['new_packages'])
assert actual[mapkey]==retained['map_sha256']
for folder in (H,P):
    m=read(folder/'manifest.json');assert sha(Path(m['source']))==m['source_sha256']
assert sha(H.with_name('massing-v034')/'DriftwoodCove_Massing.blend')=='0b9b34374a3cd55b82ebd79cf32c73e2cb50e82177f3f73c2e2db6645972b9ec'
assert sha(H.with_name('canopy-v025')/'DriftwoodCove_Canopy.blend')=='2c8366d30b597341eb7d6ef7d6122e5f4fdcb655f16ac74ea6387599be1dfbc6'
raw={}
for folder in CONTROLS:
    for p in folder.iterdir():
        if p.is_file() and not p.name.startswith('checkpoint-') and p.name!='verify-head.py':raw['controllers/'+folder.name+'/'+p.name]=p
for pattern in ('aaa04-cove2-*','aaa04-cove-retain-*'):
    for folder in sorted((DATA/'art-native').glob(pattern)):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
for name in ('aaa04-cove2-editor-close-1','aaa04-cove-retain-editor-close-1'):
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
for folder in (H,P,Q,content/'SeaplaneVR/Islands/Island02/Massing_V35'):
    for p in folder.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
        if p.suffix=='.json':read(p)
        files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
files['unreal/SeaplaneVR/Content/'+mapkey]=dict(sha256=actual[mapkey],bytes=(content/mapkey).stat().st_size)
write(OUT/'manifest.json',dict(result='COMPACT_SHORE_V35_C26_RETAINED_CHECKPOINT',retention=retained,qualification=read(Q/'qualification.json'),files=files,raw=dict(files=len(raw),sha256=sha(target)),previous_nonmap_packages_exact=len(base)-1,new_packages=added,all822_approved_plants_exact=True,full_AAA_complete=False,new_package=False))
selectors=read(H/'selector-baseline.json')
paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','scripts/game/new_island_shore_transition_native.py'}|{'scripts/game/'+n for n in selectors}
paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file())
spec=C/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=paths
write(C/'checkpoint-paths.json',staged);write(C/'checkpoint-staged.json',dict(files=len(staged),paths=staged,previous_nonmap_packages_exact=len(base)-1,new_packages=len(added)))
print(json.dumps(dict(result='V35_C26_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),previous_nonmap_packages_exact=len(base)-1,new_packages=len(added))))

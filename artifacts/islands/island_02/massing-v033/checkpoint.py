"""Archive the completed canonical retention and stage only its explicit files."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
from PIL import Image
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=Path(__file__).parent;CANOPY=HERE.parent/'canopy-v024'
CONTROL=DATA/'aaa02-inner-retention-native-1';SC=DATA/'aaa02-inner-retention-source-1'
OUT=ROOT/'docs/audits/new-island/2026-09-16-inner-fragments-retained'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    inventory=read(CONTROL/'exit-inventory.json');assert not inventory['owners'] and not inventory['listeners']
    source_closed=read(SC/'closed-readback.json');assert not source_closed['owners'] and not source_closed['listeners']
    close=read(DATA/'native/aaa02-retention-editor-close-1/result.json')
    assert close['pid']==15716 and close['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert 'LogExit: Exiting.' in (CONTROL/'editor.log').read_text()
    assert 'httpx.ReadError' in (CONTROL/'aaa02-retention-editor-close-1-client.log').read_text()
    retained=read(HERE/'retention.json');assert retained['result']=='V33_C24_SAVED_REOPENED'
    assert read(DATA/'art-native/aaa02-retention-audit-1/result.json')['result']=='V33_C24_RETENTION_AUDIT_PASS'
    content=ROOT/'unreal/SeaplaneVR/Content';packages=read(HERE/'retained-packages.json')
    actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
    assert actual==packages and actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap']==retained['map_sha256']
    for folder,key in ((HERE,'source_sha256'),(CANOPY,'canopy_source_sha256')):
        m=read(folder/'manifest.json');assert sha(Path(m['source']))==m['source_sha256']==retained[key]
    views={'close.png':'aaa02-retention-close-1/inner_wall.png','flank.png':'aaa02-retention-flank-1/shore_flank.png','aerial.png':'aaa02-retention-aerial-1/whole_island.png','reopened-close.png':'aaa02-retention-reopened-close-1/inner_wall.png'}
    images={}
    for label,name in views.items():
        source=DATA/'art-native'/name;target=OUT/label
        with Image.open(source) as im:assert im.size==(1280,900);im.verify()
        shutil.copy2(source,target);assert sha(source)==sha(target);images[label]=dict(origin=str(source),sha256=sha(target),viewed=True)
    closed=dict(result='AUTHORING_OWNERS_EXIT_VERIFIED',pid=15716,owners=[],listeners=[],normal_exit=True,closed_packages_verified=len(packages),map_sha256=retained['map_sha256'],source_sha256=retained['source_sha256'],canopy_source_sha256=retained['canopy_source_sha256'],transport='Expected HTTPReadError after native close receipt and normal exit.',full_AAA_complete=False,new_package=False)
    write(CONTROL/'closed-readback.json',closed);write(OUT/'completion.json',closed)
    raw={}
    for folder in (SC,CONTROL):
        for p in folder.iterdir():
            if p.is_file() and not p.name.startswith('checkpoint-'):raw['controllers/'+folder.name+'/'+p.name]=p
    for folder in sorted((DATA/'art-native').glob('aaa02-retention-*')):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
    for p in (DATA/'native/aaa02-retention-editor-close-1').rglob('*'):
        if p.is_file():raw['native-close/'+p.name]=p
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    for folder in (HERE,CANOPY,content/'SeaplaneVR/Islands/Island02/Massing_V33'):
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    selectors=['scripts/game/'+n for n in read(HERE/'selector-baseline.json')]
    write(OUT/'manifest.json',dict(result='V33_C24_RETENTION_CHECKPOINT',retention=retained,files=files,selectors={p:sha(ROOT/p) for p in selectors},images=images,raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip')),closed_packages_verified=len(packages),all822_plants_retained=True,full_AAA_complete=False,new_package=False))
    paths=set(files)|set(selectors)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file())
    spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=paths
    write(CONTROL/'checkpoint-paths.json',staged);write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,retention=retained))
    print(json.dumps(dict(result='V33_C24_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),closed_packages_verified=len(packages))))
if __name__=='__main__':main()

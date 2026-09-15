"""Archive completed shape/depth retention and stage its explicit files only."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
from PIL import Image
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=Path(__file__).parent;CANOPY=HERE.with_name('canopy-v025');DEPTH=HERE.with_name('lagoon-shape-depth-v001')
CONTROL=ROOT/'gates/mcp/aaa02-shape-retention-native-1';SC=ROOT/'gates/mcp/aaa02-shape-retention-source-1';DC=ROOT/'gates/mcp/aaa04-shape-depth-native-1'
OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-shape-retained';DO=OUT.with_name('2026-09-16-lagoon-shape-depth')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def archive(target,controllers,prefix,close_run):
    raw={}
    for folder in controllers:
        for p in folder.iterdir():
            if p.is_file() and not p.name.startswith('checkpoint-'):raw['controllers/'+folder.name+'/'+p.name]=p
    for folder in sorted((DATA/'art-native').glob(prefix+'*')):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
    for p in (DATA/'native'/close_run).rglob('*'):
        if p.is_file():raw['native-close/'+p.name]=p
    assert not target.exists()
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    return dict(files=len(raw),sha256=sha(target))
def main():
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    for folder in (CONTROL,SC,DC):
        closed=read(folder/'closed-readback.json');assert not closed['owners'] and not closed['listeners']
    for control,run in [(CONTROL,'aaa02-shape-retain-editor-close-1'),(DC,'aaa04-shape-depth-editor-close-1')]:
        assert read(DATA/'native'/run/'result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
        assert 'LogExit: Exiting.' in (control/'editor.log').read_text()
    retained=read(HERE/'retention.json');assert retained['result']=='V34_C25_SAVED_REOPENED'
    assert read(DATA/'art-native/aaa02-shape-retain-audit-1/result.json')['result']=='V34_C25_RETENTION_AUDIT_PASS'
    review=read(HERE/'integration-review.json');assert review['decision']=='RETAIN_QUALIFIED_LAGOON_SHAPE_CANOPY_DEPTH'
    content=ROOT/'unreal/SeaplaneVR/Content';packages=read(HERE/'retained-packages.json')
    actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
    assert actual==packages and actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap']==retained['map_sha256']
    for folder,key in ((HERE,'source_sha256'),(CANOPY,'canopy_source_sha256')):
        m=read(folder/'manifest.json');assert sha(Path(m['source']))==m['source_sha256']==retained[key]
    images={}
    views=review['images']+read(HERE/'reopened-review.json')['images']
    for row in views:
        assert row['viewed'];source=Path(row['path']);target=OUT/row['audit']
        with Image.open(source) as im:assert im.size==(1280,900);im.verify()
        assert sha(source)==row['sha256'];shutil.copy2(source,target);assert sha(target)==row['sha256']
        images[row['audit']]=row
    depth_review=read(DEPTH/'visual-review.json');assert len(depth_review['images'])==10
    for row in depth_review['images']:assert row['viewed'] and sha(DO/row['audit'])==row['sha256']==sha(Path(row['path']))
    depth_raw=archive(DO/'raw.zip',[DC],'aaa04-shape-depth-','aaa04-shape-depth-editor-close-1')
    retention_raw=archive(OUT/'raw.zip',[SC,CONTROL],'aaa02-shape-retain-','aaa02-shape-retain-editor-close-1')
    files={}
    for folder in (HERE,CANOPY,DEPTH,content/'SeaplaneVR/Islands/Island02/Massing_V34',content/'SeaplaneVR/Islands/Island02/LagoonShapeDepth_V1'):
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    selectors=['scripts/game/'+n for n in read(HERE/'selector-baseline.json')]
    write(DO/'manifest.json',dict(result='MATCHING_LAGOON_DEPTH_QUALIFIED_AND_RETAINED',review=depth_review,raw=depth_raw,retention=retained))
    write(OUT/'manifest.json',dict(result='V34_C25_LAGOON_SHAPE_RETENTION_CHECKPOINT',retention=retained,files=files,selectors={p:sha(ROOT/p) for p in selectors},images=images,raw=retention_raw,closed_packages_verified=len(packages),all822_approved_plants_retained=True,full_AAA_complete=False,new_package=False))
    paths=set(files)|set(selectors)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'}
    for folder in (OUT,DO):paths.update(p.relative_to(ROOT).as_posix() for p in folder.iterdir() if p.is_file())
    spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in sorted(paths))+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=paths
    write(CONTROL/'checkpoint-paths.json',staged);write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,retention=retained))
    print(json.dumps(dict(result='V34_C25_SCOPED_CHECKPOINT_STAGED',files=len(staged),depth_raw_files=depth_raw['files'],retention_raw_files=retention_raw['files'],closed_packages_verified=len(packages))))
if __name__=='__main__':main()

"""Archive and stage this one scoped shoreline study after explicit owner closure."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/shore-contact-v001'
CONTROL=DATA/'aaa04-shore-contact-native-1'
OUT=ROOT/'docs/audits/new-island/2026-09-15-shore-contact'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    review=json.loads((HERE/'visual-review.json').read_text())
    closed=json.loads((CONTROL/'closed-readback.json').read_text(encoding='utf-8-sig'))
    assert closed['result']=='EDITOR_OWNER_EXIT_VERIFIED' and not closed['owners']
    pins=review['retained_pins']
    for path,digest in pins.items():assert sha(ROOT/path)==digest,path
    for name,relative in review['images'].items():shutil.copy2(DATA/'art-native'/relative,OUT/name)
    raw={}
    def include(folder,label):
        for p in folder.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('checkpoint-'):
                raw[label+'/'+p.relative_to(folder).as_posix()]=p
    for controller in (CONTROL,DATA/'aaa04-shore-contact-source-1'):
        include(controller,controller.name)
    for req_path in CONTROL.glob('*-request.json'):
        req=json.loads(req_path.read_text(encoding='utf-8-sig'))
        run=req.get('arguments',{}).get('arguments',{}).get('run_id')
        if run:
            for kind in ('art-native','native'):
                if (DATA/kind/run).is_dir():include(DATA/kind/run,kind+'/'+run)
    if not (OUT/'raw.zip').exists():
        with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name,p in sorted(raw.items()):z.write(p,name)
    # A staging-only failure may resume by verifying the existing immutable archive.
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    sources=[]
    for p in HERE.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':json.loads(p.read_text(encoding='utf-8-sig'))
            sources.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    assets={}
    asset_root=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShoreContact_V1'
    for p in asset_root.rglob('*.uasset'):assets[p.relative_to(ROOT).as_posix()]=sha(p)
    manifest=dict(result=review['result'],retained_pins=pins,source_files=sources,asset_packages=assets,raw=dict(files=len(raw),bytes=(OUT/'raw.zip').stat().st_size,sha256=sha(OUT/'raw.zip')),full_AAA_complete=False,owner_closed=True)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    paths=['.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py']
    for folder in (HERE,OUT,asset_root):
        paths.extend(p.relative_to(ROOT).as_posix() for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    paths=sorted(set(paths));(CONTROL/'checkpoint-paths.json').write_text(json.dumps(paths,indent=2)+'\n')
    (CONTROL/'checkpoint-pathspec.nul').write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(CONTROL/'checkpoint-pathspec.nul'),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0')
    assert set(staged)<=set(paths),set(staged)-set(paths)
    (CONTROL/'checkpoint-staged.json').write_text(json.dumps(dict(files=len(staged),paths=staged,pins=pins),indent=2)+'\n')
    print(json.dumps(dict(result='SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw))))
if __name__=='__main__':main()

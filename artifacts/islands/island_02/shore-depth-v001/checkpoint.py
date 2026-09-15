"""Archive matching depth qualification and substrate evidence after exact restoration."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
from PIL import Image
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/shore-depth-v001'
OUT=ROOT/'docs/audits/new-island/2026-09-16-shore-depth-study'
CONTROL=DATA/'aaa04-shore-depth-native-1'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')

def main():
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    prior=read(DATA/'aaa04-shore-cap-native-1/checkpoint-staged.json')
    unrelated={p:sha(ROOT/p) for p in prior['unrelated']}
    closed=read(CONTROL/'closed-readback.json')
    assert closed['result']=='AUTHORING_OWNERS_EXIT_VERIFIED' and not closed['owners'] and not closed['listeners']
    assert read(DATA/'native/aaa04-depth-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert read(DATA/'art-native/aaa04-depth-terrain-restore-1/result.json')['result']=='SHORE_CAP_EXACT_WORLD_RESTORED'
    assert read(DATA/'art-native/aaa04-depth-old-restore-1/result.json')['result']=='SHORE_DEPTH_OLD_BINDING_RESTORED'
    assert read(DATA/'art-native/aaa04-depth-show-water-1/result.json')['result']=='SHORE_DEPTH_WATER_VISIBILITY_RESTORED'
    review=read(HERE/'visual-review.json');assert review['result']=='MATCHING_DEPTH_QUALIFIED_PALE_SUBSTRATE_STRIP_PERSISTS'
    pins=prior['pins']
    for name,digest in pins.items():assert sha(ROOT/name)==digest
    for name,digest in read(HERE/'prepared.json')['packages'].items():assert sha(ROOT/name)==digest
    selectors=['scripts/game/new_island_art_pipeline.json','scripts/game/new_island_canopy_placement.py','scripts/game/new_island_lagoon.json','scripts/game/new_island_native.py','scripts/game/new_island_water.json','scripts/game/new_island_water_coast.json','scripts/game/prepare_new_island_water_depth.py']
    for name in selectors:assert subprocess.check_output(['git','show','HEAD:'+name],cwd=ROOT)==(ROOT/name).read_bytes()
    old=subprocess.check_output(['git','show','HEAD:scripts/game/new_island_rock_patch_native.py'],cwd=ROOT)
    added=b"    if mode.startswith('SHORE_DEPTH_'):\n        sub='shore-depth-v001';mode=mode.removeprefix('SHORE_DEPTH_')\n"
    assert (ROOT/'scripts/game/new_island_rock_patch_native.py').read_bytes().replace(added,b'')==old
    images={}
    for name,relative in review['reviewed'].items():
        source=DATA/'art-native'/relative;target=OUT/name
        with Image.open(source) as im:assert im.size==(1280,900);im.verify()
        shutil.copy2(source,target);assert sha(source)==sha(target)
        images[name]=dict(origin=str(source),sha256=sha(target))
    raw={}
    for p in CONTROL.iterdir():
        if p.is_file() and not p.name.startswith('checkpoint-'):raw['controller/'+p.name]=p
    for folder in (DATA/'art-native').glob('aaa04-depth-*'):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
    for p in (DATA/'native/aaa04-depth-close-1').rglob('*'):
        if p.is_file():raw['native-close/'+p.name]=p
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    for folder in (HERE,ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShoreDepth_V1'):
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    write(OUT/'manifest.json',dict(result='QUALIFIED_DEPTH_AND_SUBSTRATE_STUDY_CHECKPOINT',retained_pins=pins,files=files,selectors={p:sha(ROOT/p) for p in selectors},images=images,raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip'),bytes=(OUT/'raw.zip').stat().st_size),map_saved=False,owners_closed=True,full_AAA_complete=False))
    paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file());paths=sorted(paths)
    assert not set(paths)&set(unrelated)
    write(CONTROL/'checkpoint-paths.json',paths);spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=set(paths)
    assert {p:sha(ROOT/p) for p in unrelated}==unrelated
    write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,pins=pins,unrelated=unrelated))
    print(json.dumps(dict(result='DEPTH_STUDY_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw))))

if __name__=='__main__':main()

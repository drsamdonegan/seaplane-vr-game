"""Archive the qualified join study after exact native restoration and clean closure."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
from PIL import Image

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
DATA=Path('D:/SeaplaneVR-Authoring/new-island')
CONTROL=DATA/'aaa04-shore-cap-native-1'
HERE=ROOT/'artifacts/islands/island_02/shore-cap-v002'
OUT=ROOT/'docs/audits/new-island/2026-09-16-shore-cap-study'
UNRELATED=[
    'scripts/game/continuous_cliff_native.json','scripts/game/lagoon_flight_review.py',
    'scripts/game/new_island_flight_review.py','scripts/game/summarize_new_island_flight.py',
    'scripts/game/verify_eastern_cliff_native.py',
    'unreal/SeaplaneVR/Build/Windows/FileOpenOrder/CookerOpenOrder.log',
    'unreal/SeaplaneVR/Build/Windows/FileOpenOrder/EditorOpenOrder.log']

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')

def main():
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    unrelated={p:sha(ROOT/p) for p in UNRELATED}
    for control in (CONTROL,DATA/'aaa04-shore-cap-source-1'):
        closed=read(control/'closed-readback.json')
        assert closed['result']=='AUTHORING_OWNERS_EXIT_VERIFIED' and not closed['owners'] and not closed['listeners']
    assert read(DATA/'native/aaa04-cap-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    restored=read(DATA/'art-native/aaa04-cap-restore-1/result.json')
    assert restored['result']=='SHORE_CAP_EXACT_WORLD_RESTORED'
    review=read(HERE/'visual-review.json');assert review['decision']=='PRESERVE_CANDIDATE_FOR_DEPTH_COMPARISON_RESTORE_CANONICAL_MAP'
    depth=read(HERE/'depth-comparison.json');assert depth['result']=='SHORE_CAP_COMPLETE_OPTICAL_DEPTH_COMPARISON'
    pins={
      'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':'a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e',
      'artifacts/islands/island_02/massing-v031/DriftwoodCove_Massing.blend':'269aa6f35621cfac27445d14ff4181bfa9393f853c1afaf20432eb57e6460348',
      'artifacts/islands/island_02/canopy-v022/DriftwoodCove_Canopy.blend':'f6f221bcfd4129b13932e0033562b17cf575c080bfe13351157c3915c3330468',
      'artifacts/islands/island_02/shore-cap-v002/DriftwoodCove_ShoreCap.blend':review['source_sha256']}
    for name,digest in pins.items():assert sha(ROOT/name)==digest
    selectors=['scripts/game/new_island_art_pipeline.json','scripts/game/new_island_canopy_placement.py','scripts/game/new_island_lagoon.json','scripts/game/new_island_native.py','scripts/game/prepare_new_island_water_depth.py']
    for name in selectors:assert subprocess.check_output(['git','show','HEAD:'+name],cwd=ROOT)==(ROOT/name).read_bytes()
    old=subprocess.check_output(['git','show','HEAD:scripts/game/new_island_rock_patch_native.py'],cwd=ROOT)
    current=(ROOT/'scripts/game/new_island_rock_patch_native.py').read_bytes()
    added=b"    if mode.startswith('SHORE_CAP_'):\n        sub='shore-cap-v002';mode=mode.removeprefix('SHORE_CAP_')\n"
    assert current.replace(added,b'')==old
    images={}
    for name in review['reviewed']:
        run,filename=name.split('/');phase='before' if '-before-' in run else 'after'
        view={'shore_flank.png':'flank','beach_to_water.png':'beach','whole_island.png':'aerial'}[filename]
        source=DATA/'art-native'/name;target=OUT/(phase+'-'+view+'.png')
        with Image.open(source) as im:assert im.size==(1280,900);im.verify()
        shutil.copy2(source,target);assert sha(source)==sha(target)
        images[target.name]=dict(origin=str(source),sha256=sha(target))
    raw={}
    for prefix,folder in [('source-controller',DATA/'aaa04-shore-cap-source-1'),('native-controller',CONTROL)]:
        for p in folder.iterdir():
            if p.is_file() and not p.name.startswith('checkpoint-'):raw[prefix+'/'+p.name]=p
    for directory in sorted((DATA/'art-native').glob('aaa04-cap-*-1')):
        for p in directory.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
    for p in (DATA/'native/aaa04-cap-close-1').rglob('*'):
        if p.is_file():raw['native-close/'+p.name]=p
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    folders=[HERE,HERE.parent/'shore-cap-v001',ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShoreCap_V2']
    for folder in folders:
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    report=dict(result='QUALIFIED_JOIN_STUDY_CHECKPOINT',retained_pins=pins,files=files,selectors={p:sha(ROOT/p) for p in selectors},raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip'),bytes=(OUT/'raw.zip').stat().st_size),images=images,full_AAA_complete=False,tree_replacement_complete=True,candidate_map_retained=False,source_and_native_qualified=True,depth_source_prepared_native_unimported=True,owners_closed=True)
    write(OUT/'manifest.json',report)
    paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file());paths=sorted(paths)
    assert not set(paths)&set(UNRELATED)
    write(CONTROL/'checkpoint-paths.json',paths);spec=CONTROL/'checkpoint-pathspec.nul'
    spec.write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0')
    assert set(staged)<=set(paths)
    assert {p:sha(ROOT/p) for p in UNRELATED}==unrelated
    write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,pins=pins,unrelated=unrelated))
    print(json.dumps(dict(result='QUALIFIED_JOIN_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw))))

if __name__=='__main__':main()

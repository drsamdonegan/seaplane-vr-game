"""Archive both fragment studies after exact restoration and normal owner close."""
from pathlib import Path
import ast,hashlib,json,shutil,subprocess,zipfile
from PIL import Image
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/inner-face-v003';V2=HERE.parent/'inner-face-v002'
CONTROL=DATA/'aaa02-inner-face-native-3';OUT=ROOT/'docs/audits/new-island/2026-09-16-inner-fragments-study'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')

def main():
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    controllers=[DATA/('aaa02-inner-face-'+kind+'-'+str(i)) for i in (2,3) for kind in ('source','native')]
    for c in controllers:
        closed=read(c/'closed-readback.json')
        assert closed['result']=='AUTHORING_OWNERS_EXIT_VERIFIED' and not closed['owners'] and not closed['listeners']
    for i in (2,3):
        assert read(DATA/f'art-native/aaa02-face{i}-restore-1/result.json')['result']=='INNER_FACE_EXACT_WORLD_RESTORED'
        assert read(DATA/f'native/aaa02-face{i}-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    review=read(HERE/'visual-review.json')
    assert review['decision']=='QUALIFIED_LOCAL_IMPROVEMENT_READY_FOR_CANONICAL_INTEGRATION'
    assert read(HERE/'bathymetry-equivalence.json')['result']=='INNER_FACE_V3_COMPLETE_DEPTH_EXACT_TO_V32'
    pins={
      'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':'db8db7491f01c1b7de67e9d9ea932b27ef776a9b0714d76a3cc3053ebfe2ca1a',
      'artifacts/islands/island_02/massing-v032/DriftwoodCove_Massing.blend':'ed77ddc0fdd87c364fabea01c04d518e6a8592977f077d982e6d1b8833b9c548',
      'artifacts/islands/island_02/canopy-v023/DriftwoodCove_Canopy.blend':'7ba68c312512fec20e7f0867e347bfafb59c852e529ba9b63dcf244f309248ed',
      'artifacts/islands/island_02/inner-face-v002/DriftwoodCove_InnerFace.blend':read(V2/'visual-review.json')['source_sha256'],
      'artifacts/islands/island_02/inner-face-v003/DriftwoodCove_InnerFace.blend':review['source_sha256']}
    for p,digest in pins.items():assert sha(ROOT/p)==digest,p
    content=ROOT/'unreal/SeaplaneVR/Content';packages=read(DATA/'art-native/aaa02-face3-apply-1/packages-before.json')
    actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
    assert actual==packages
    selectors=['scripts/game/new_island_art_pipeline.json','scripts/game/new_island_canopy_placement.py','scripts/game/new_island_lagoon.json','scripts/game/new_island_water.json','scripts/game/new_island_surfaces.json','scripts/game/new_island_shore_transition.json','scripts/game/new_island_water_shore.json']
    for p in selectors:
        head=subprocess.check_output(['git','show','HEAD:'+p],cwd=ROOT);disk=(ROOT/p).read_bytes()
        # These two already-tracked recipes have the observed checkout CRLF conversion.
        if p in selectors[-2:]:
            assert b'\r\n' not in head and disk.replace(b'\r\n',b'\n')==head,p
        else:assert head==disk,p
    images={}
    assert len(review['reviewed'])==9
    for name in review['reviewed']:
        run,filename=name.split('/');phase='before' if '-before-' in run else ('v2' if 'face2-' in run else 'v3')
        view={'shore_flank.png':'flank','inner_wall.png':'close','whole_island.png':'aerial'}[filename]
        source=DATA/'art-native'/name;target=OUT/(phase+'-'+view+'.png')
        with Image.open(source) as im:assert im.size==(1280,900);im.verify()
        shutil.copy2(source,target);assert sha(source)==sha(target);images[target.name]=dict(origin=str(source),sha256=sha(target),viewed=True)
    raw={}
    for folder in controllers:
        for p in folder.iterdir():
            if p.is_file() and not p.name.startswith('checkpoint-'):raw['controllers/'+folder.name+'/'+p.name]=p
    for i in (2,3):
        for folder in sorted((DATA/'art-native').glob(f'aaa02-face{i}-*')):
            for p in folder.rglob('*'):
                if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
        for p in (DATA/f'native/aaa02-face{i}-close-1').rglob('*'):
            if p.is_file():raw[f'native-close-{i}/'+p.name]=p
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    for folder in (V2,HERE,content/'SeaplaneVR/Islands/Island02/InnerFace_V2',content/'SeaplaneVR/Islands/Island02/InnerFace_V3'):
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    report=dict(result='INNER_FRAGMENTS_V2_V3_QUALIFIED_CHECKPOINT',pins=pins,files=files,selectors={p:sha(ROOT/p) for p in selectors},images=images,
        raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip')),closed_packages_verified=len(packages),full_AAA_complete=False,
        all822_tree_replacements_retained=True,candidate_map_retained=False,qualified_for_integration=True,owners_closed=True)
    write(OUT/'manifest.json',report)
    paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file());paths=sorted(paths)
    write(CONTROL/'checkpoint-paths.json',paths);spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0');assert set(staged)<=set(paths)
    write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,pins=pins))
    print(json.dumps(dict(result='INNER_FRAGMENTS_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),closed_packages_verified=len(packages))))
if __name__=='__main__':main()

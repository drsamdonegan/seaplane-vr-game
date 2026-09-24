"""Archive the large-form study after exact restoration and verified owner exit."""
from pathlib import Path
import ast,hashlib,json,subprocess,zipfile
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/lagoon-buttress-v001'
CONTROL=ROOT/'gates/mcp/aaa02-buttress-native-1';SOURCE=ROOT/'gates/mcp/aaa02-buttress-source-1'
OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-buttresses'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')

def main():
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT).strip()
    closed=read(CONTROL/'closed-readback.json')
    assert closed['result']=='AUTHORING_OWNERS_EXIT_VERIFIED' and not closed['owners'] and not closed['listeners']
    assert read(SOURCE/'close-result.json')['structuredContent']['result']['result']=='CLEAN_SOURCE_CLOSE'
    assert read(DATA/'art-native/aaa02-buttress-restore-1/result.json')['result']=='LAGOON_BUTTRESS_EXACT_WORLD_RESTORED'
    assert read(DATA/'native/aaa02-buttress-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert read(DATA/'art-native/aaa02-buttress-recover-reload-1/result.json')['result']=='LAGOON_BUTTRESS_EXACT_WORLD_RESTORED'
    regression=read(DATA/'art-native/aaa02-buttress-lit-regression-1/result.json')
    assert regression['result']=='PRODUCTION_MATERIALS_EXACTLY_RESTORED' and not regression['baseline_map_reopened']
    review=read(HERE/'visual-review.json')
    assert review['decision']=='UNRETAINED_LARGE_FORM_STUDY_REQUIRES_COMPOSITION_AND_LEDGE_REVISION'
    assert len(review['images'])==8 and all(x['viewed'] for x in review['images'])
    pins={
      'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':'8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8',
      'artifacts/islands/island_02/massing-v033/DriftwoodCove_Massing.blend':'a180d643a1035dace9a59c24f3e4224af1d3c1e3374432fb9662de99d9fcb2c1',
      'artifacts/islands/island_02/canopy-v024/DriftwoodCove_Canopy.blend':'dabdc1180c4144ec8874b89126b108939223cada7fb3feb1ee9f969f4a8d4a81',
      'artifacts/islands/island_02/lagoon-buttress-v001/DriftwoodCove_LagoonButtress.blend':review['source_sha256']}
    for p,digest in pins.items():assert sha(ROOT/p)==digest,p
    content=ROOT/'unreal/SeaplaneVR/Content';packages=read(DATA/'art-native/aaa02-buttress-apply-2/packages-before.json')
    actual={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap')}
    assert actual==packages
    selectors=['scripts/game/new_island_art_pipeline.json','scripts/game/new_island_canopy_placement.py','scripts/game/new_island_lagoon.json','scripts/game/new_island_water.json','scripts/game/new_island_surfaces.json','scripts/game/new_island_shore_transition.json','scripts/game/new_island_water_shore.json']
    for p in selectors:
        head=subprocess.check_output(['git','show','HEAD:'+p],cwd=ROOT);disk=(ROOT/p).read_bytes()
        assert disk.replace(b'\r\n',b'\n')==head.replace(b'\r\n',b'\n'),p
    for row in review['images']:assert sha(OUT/row['audit'])==row['sha256']==sha(Path(row['path']))
    raw={}
    for folder in (SOURCE,CONTROL):
        for p in folder.iterdir():
            if p.is_file() and not p.name.startswith('checkpoint-'):raw['controllers/'+folder.name+'/'+p.name]=p
    for folder in sorted((DATA/'art-native').glob('aaa02-buttress-*')):
        for p in folder.rglob('*'):
            if p.is_file():raw['art-native/'+p.relative_to(DATA/'art-native').as_posix()]=p
    for p in (DATA/'native/aaa02-buttress-editor-close-1').rglob('*'):
        if p.is_file():raw['native-close/'+p.name]=p
    assert not (OUT/'raw.zip').exists()
    with zipfile.ZipFile(OUT/'raw.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(raw.items()):z.write(p,name)
    with zipfile.ZipFile(OUT/'raw.zip') as z:
        assert z.testzip() is None and set(z.namelist())==set(raw)
        for name,p in raw.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    files={}
    for folder in (HERE,content/'SeaplaneVR/Islands/Island02/LagoonButtress_V1'):
        for p in folder.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            if p.suffix=='.json':read(p)
            files[p.relative_to(ROOT).as_posix()]=dict(sha256=sha(p),bytes=p.stat().st_size)
    ast.parse((ROOT/'scripts/game/new_island_rock_patch_native.py').read_text())
    write(OUT/'manifest.json',dict(result='LAGOON_BUTTRESS_STUDY_ARCHIVED_CANONICAL_WORLD_RESTORED',pins=pins,files=files,images=review['images'],selectors={p:sha(ROOT/p) for p in selectors},raw=dict(files=len(raw),sha256=sha(OUT/'raw.zip')),closed_packages_verified=len(packages),all822_tree_replacements_retained=True,full_AAA_complete=False,candidate_retained=False,owners_closed=True,plain_preview_regression_pass=True))
    paths=set(files)|{'.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py'}
    paths.update(p.relative_to(ROOT).as_posix() for p in OUT.iterdir() if p.is_file());paths=sorted(paths)
    write(CONTROL/'checkpoint-paths.json',paths);spec=CONTROL/'checkpoint-pathspec.nul';spec.write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    subprocess.run(['git','add','--pathspec-from-file='+str(spec),'--pathspec-file-nul'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    staged=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=ROOT).decode().strip('\0').split('\0')
    assert set(staged)<=set(paths)
    write(CONTROL/'checkpoint-staged.json',dict(files=len(staged),paths=staged,pins=pins))
    print(json.dumps(dict(result='LAGOON_BUTTRESS_SCOPED_CHECKPOINT_STAGED',files=len(staged),raw_files=len(raw),closed_packages_verified=len(packages))))

if __name__=='__main__':main()

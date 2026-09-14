"""Archive corrected bounds controls and the unassigned leaf-card source/native study."""
from pathlib import Path
import hashlib,json,shutil,zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-crown-cards'
SCRIPTS=['new_island_art_native.py','new_island_tree_native.py','new_island_hism_review.py',
 'new_island_tree_runtime_review.py','new_island_tree_runtime_reload.py','analyze_new_island_tree_cost.py',
 'new_island_crown_review_v3.json','new_island_crown_runtime_v3.json','inspect_new_island_crown_cards.py',
 'author_new_island_crown_cards.py','new_island_crown_cards_v3.json','new_island_crown_cards_native_v3.json',
 'new_island_crown_cards_runtime_v3.json','export_new_island_crown_prototype.py',
 'verify_new_island_tree_prototypes.py','preview_new_island_tree_prototypes.py','archive_new_island_crown_cards.py']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    OUT.mkdir(parents=True,exist_ok=True);target=OUT/'raw.zip';assert not target.exists()
    entries={}
    def collect(folder,prefix):
        assert folder.is_dir(),folder
        for file in folder.rglob('*'):
            if file.is_file():entries[prefix+'/'+file.relative_to(folder).as_posix()]=file
    collect(BASE/'aaa05-crown-cards-v003','source-and-owners')
    for pattern in ('aaa05-crown-retained-*','aaa05-crown-cards-*'):
        for folder in (BASE/'art-native').glob(pattern):collect(folder,'native/'+folder.name)
    collect(BASE/'art-native/aaa05-canopy-v25-inspect-1','native/aaa05-canopy-v25-inspect-1')
    for folder in (ROOT/'gates/new-island').glob('aaa05-crown-cards-editor-*'):collect(folder,'editor/'+folder.name)
    collect(ROOT/'gates/new-island/aaa05-canopy-cost-v2-editor-1','editor/aaa05-canopy-cost-v2-editor-1')
    for pattern in ('aaa05-crown-cost-close-editor-*','aaa05-crown-cards-close-editor-*'):
        for folder in (BASE/'native').glob(pattern):collect(folder,'close/'+folder.name)
    for file in (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa05-crown-*.csv'):
        if file.name.startswith(('aaa05-crown-retained-','aaa05-crown-cards-')):entries['profiling/'+file.name]=file
    for name in SCRIPTS:entries['helpers/'+name]=ROOT/'scripts/game'/name
    pins=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    pins+=[ROOT/'artifacts/islands/island_02/crown-prototype-v002'/name for name in ('DriftwoodCove_DenseCrown.blend','manifest.json','authoring-config.json')]
    for folder in ('CrownPrototype_V2','CrownPrototype_V3'):
        pins+=list((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/folder).glob('*.uasset'))
    pins+=list((ROOT/'artifacts/islands/island_02/crown-prototype-v003').rglob('*'))
    pins=[p for p in pins if p.is_file()]
    manifest=dict(payloads=[dict(path=n,sha256=sha(p),bytes=p.stat().st_size) for n,p in sorted(entries.items())],
        tracked_assets=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(pins)])
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,file in sorted(entries.items()):z.write(file,name)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for row in manifest['payloads']:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    for name,source in {
      'source-comparison.png':BASE/'aaa05-crown-cards-v003/renders/broadleaf.png',
      'source-lods.png':BASE/'aaa05-crown-cards-v003/renders/lods.png',
      'retained-close.png':BASE/'art-native/aaa05-crown-cards-views-1/0-baseline/tree_close.png',
      'cards-close.png':BASE/'art-native/aaa05-crown-cards-views-1/1-candidate/tree_close.png',
      'retained-aerial.png':BASE/'art-native/aaa05-crown-cards-views-1/4-baseline/whole_island.png',
      'cards-aerial.png':BASE/'art-native/aaa05-crown-cards-views-1/5-candidate/whole_island.png'}.items():shutil.copy2(source,OUT/name)
    result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),
        tracked_assets=manifest['tracked_assets'],verified=True)
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='tracked_assets'}))

if __name__=='__main__':main()

"""Preserve source-derived bough geometry, two native palettes and finite reviews."""
from pathlib import Path
import hashlib,json,shutil,zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-bough-crown'
SCRIPTS=['author_new_island_bough_crown.py','new_island_bough_crown_v1.json',
 'new_island_bough_crown_native_v1.json','new_island_bough_crown_runtime_v1.json',
 'new_island_bough_crown_native_v2.json','new_island_bough_crown_runtime_v2.json',
 'new_island_art_native.py','new_island_tree_native.py','new_island_tree_runtime_review.py',
 'new_island_tree_runtime_reload.py','new_island_hism_review.py',
 'new_island_leaf_clusters_native.py','author_new_island_cluster_tree.py',
 'author_new_island_leaf_clusters.py','export_new_island_crown_prototype.py',
 'verify_new_island_tree_prototypes.py','preview_new_island_tree_prototypes.py',
 'analyze_new_island_tree_cost.py','archive_new_island_bough_crown.py']

def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()

def main():
    assert OUT.is_dir() and OUT.resolve()==Path('D:/SeaplaneVR-SourceStorage/audits/2026-09-14-bough-crown').resolve()
    target=OUT/'raw.zip';assert not target.exists()
    entries={}
    def collect(folder,prefix):
        assert folder.is_dir(),folder
        for file in folder.rglob('*'):
            if file.is_file():entries[prefix+'/'+file.relative_to(folder).as_posix()]=file
    collect(BASE/'aaa05-bough-source-v001','source-and-owners')
    for folder in (BASE/'art-native').glob('aaa05-bough*'):collect(folder,'native/'+folder.name)
    collect(ROOT/'gates/new-island/aaa05-bough-editor-1','editor')
    for folder in (BASE/'native').glob('aaa05-bough-close-*'):collect(folder,'close/'+folder.name)
    for file in (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa05-bough*.csv'):entries['profiling/'+file.name]=file
    for name in SCRIPTS:entries['helpers/'+name]=ROOT/'scripts/game'/name
    pins=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    pins+=list((ROOT/'artifacts/islands/island_02/bough-crown-v001').rglob('*'))
    for version in (1,2):pins+=list((ROOT/f'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/BoughCrown_V{version}').glob('*.uasset'))
    pins=[p for p in pins if p.is_file()]
    manifest=dict(payloads=[dict(path=n,sha256=sha(p),bytes=p.stat().st_size) for n,p in sorted(entries.items())],
      tracked_assets=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(pins)])
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,file in sorted(entries.items()):z.write(file,name)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for row in manifest['payloads']:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    pictures={
      'source-side.png':BASE/'aaa05-bough-source-v001/renders/broadleaf.png',
      'source-lods.png':BASE/'aaa05-bough-source-v001/renders/lods.png',
      'source-overhead.png':BASE/'aaa05-bough-source-v001/renders-aerial/broadleaf.png',
      'source-lods-overhead.png':BASE/'aaa05-bough-source-v001/renders-aerial/lods.png'}
    for label,index,view in [('aerial',0,'whole_island'),('waterline',2,'inner_wall'),('close',4,'tree_close')]:
        pictures['coarse-'+label+'.png']=BASE/f'art-native/aaa05-bough-views-1/{index}-baseline/{view}.png'
        pictures['bright-'+label+'.png']=BASE/f'art-native/aaa05-bough2-views-1/{index}-baseline/{view}.png'
        pictures['palette-'+label+'.png']=BASE/f'art-native/aaa05-bough2-views-1/{index+1}-candidate/{view}.png'
    for name,source in pictures.items():
        assert not (OUT/name).exists();shutil.copy2(source,OUT/name)
    result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),tracked_assets=manifest['tracked_assets'],verified=True)
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='tracked_assets'}))

if __name__=='__main__':main()

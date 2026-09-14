"""Archive small-plant source trials, correspondence, reviews and saved retention."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-15-small-plants'
RUNS=['aaa05-small-plants-'+s for s in ('inspect-1','import-1','views-1','motion-1','cost-aerial-1',
 'retain-inspect-1','retain-apply-1','retain-check-1','retain-save-1','retain-aerial-1','retain-close-1','fresh-audit-1','fresh-arch-1')]
SCRIPTS=['analyze_new_island_small_sprigs.py','author_new_island_small_atlas.py','author_new_island_small_plants.py',
 'new_island_small_plants_v1.json','new_island_small_plants_preview_v1.json','new_island_small_plants_native_v1.json',
 'new_island_small_plants_runtime_v1.json','new_island_small_materials.py','analyze_new_island_small_native_normals.py',
 'tree_triangle_correspondence.py','verify_new_island_small_normals.py','test_tree_triangle_correspondence.py',
 'qualify_new_island_small_plants.py','prepare_new_island_small_retention.py','new_island_small_plants_retention_v1.json',
 'new_island_canopy_v18.json','new_island_canopy_placement.py','new_island_art_native.py','new_island_leaf_clusters_native.py',
 'preview_new_island_tree_prototypes.py','verify_new_island_tree_prototypes.py','author_new_island_bough_family_canopy.py',
 'capture_new_island_bough_motion.ps1','archive_new_island_small_plants.py']


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    assert OUT.resolve()==Path('D:/SeaplaneVR-SourceStorage/audits/2026-09-15-small-plants').resolve()
    target=OUT/'raw.zip';assert not target.exists();entries={}
    def collect(folder,prefix):
        assert folder.is_dir(),folder
        for p in folder.rglob('*'):
            if p.is_file():entries[prefix+'/'+p.relative_to(folder).as_posix()]=p
    collect(BASE/'aaa05-small-plants-source-1','source-and-owners')
    for run in RUNS:collect(BASE/'art-native'/run,'native/'+run)
    for name in ('aaa05-small-plants-editor-1','aaa05-small-plants-retention-editor-1','aaa05-small-plants-reopen-1'):
        collect(ROOT/'gates/new-island'/name,'editor/'+name)
    for name in ('aaa05-small-plants-review-close-1','aaa05-small-plants-retention-close-1','aaa05-small-plants-final-close-1'):
        collect(BASE/'native'/name,'close/'+name)
    for p in (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa05-small-plants-cost-aerial-1-*.csv'):
        entries['profiling/'+p.name]=p
    assert len([k for k in entries if k.startswith('profiling/')])==6
    for name in SCRIPTS:entries['helpers/'+name]=ROOT/'scripts/game'/name
    pins=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    for folder in ('small-plants-v001','canopy-v018'):
        pins += [p for p in (ROOT/'artifacts/islands/island_02'/folder).rglob('*') if p.is_file() and p.suffix!='.blend1']
    pins += list((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/SmallPlants_V1').glob('*.uasset'))
    manifest=dict(payloads=[dict(path=n,sha256=sha(p),bytes=p.stat().st_size) for n,p in sorted(entries.items())],
        tracked_assets=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(pins)])
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,p in sorted(entries.items()):z.write(p,name)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for row in manifest['payloads']:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    images={'before-close':'views-1/4-baseline/tree_close.png','candidate-close':'views-1/5-candidate/tree_close.png',
        'before-aerial':'views-1/0-baseline/whole_island.png','candidate-aerial':'views-1/1-candidate/whole_island.png',
        'retained-aerial':'retain-aerial-1/whole_island.png','retained-close':'retain-close-1/cliff_crown_transition.png',
        'retained-arch':'fresh-arch-1/entrance_taxi.png'}
    for name,path in images.items():shutil.copy2(BASE/'art-native'/('aaa05-small-plants-'+path),OUT/(name+'.png'))
    result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),tracked_assets=manifest['tracked_assets'],verified=True)
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='tracked_assets'}))


if __name__=='__main__':main()

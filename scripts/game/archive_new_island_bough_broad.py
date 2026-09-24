"""Preserve source, native comparisons, motion, cost and ninety-one-tree retention receipts."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-bough-broad'
RUNS=['aaa05-bough-broad-'+s for s in ['inspect-1','import-1','views-1',
 'retain-inspect-1','retain-apply-1','retain-check-1','retain-save-1',
 'retain-aerial-1','retain-fresh-audit-1','retain-fresh-arch-1']]
RUNS += ['aaa05-bough-broad2-'+s for s in ['inspect-1','import-1','views-1','motion-1','cost-aerial-1']]
SCRIPTS=['new_island_art_native.py','new_island_tree_native.py','new_island_tree_runtime_review.py',
 'new_island_tree_runtime_reload.py','new_island_hism_review.py','new_island_leaf_clusters_native.py',
 'author_new_island_crown_family.py','new_island_crown_shape.py','export_new_island_crown_prototype.py',
 'author_new_island_bough_family_canopy.py','new_island_bough_family_retention_native.py',
 'new_island_bough_broad_v1.json','new_island_bough_broad_native_v1.json',
 'new_island_bough_broad_runtime_v1.json','new_island_bough_broad_retention_v1.json',
 'capture_new_island_bough_motion.ps1','verify_new_island_tree_prototypes.py',
 'analyze_new_island_tree_cost.py','archive_new_island_bough_broad.py',
 'new_island_canopy_placement.py','new_island_canopy_v16.json',
 'new_island_crown_fill.py','author_new_island_crown_fill.py','new_island_bough_broad_v2.json',
 'new_island_bough_broad_native_v2.json','new_island_bough_broad_runtime_v2.json']

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    assert OUT.resolve()==Path('D:/SeaplaneVR-SourceStorage/audits/2026-09-14-bough-broad').resolve()
    target=OUT/'raw.zip';assert not target.exists();entries={}
    def collect(folder,prefix):
        assert folder.is_dir(),folder
        for file in folder.rglob('*'):
            if file.is_file():entries[prefix+'/'+file.relative_to(folder).as_posix()]=file
    collect(BASE/'aaa05-bough-broad-source-1','source-and-owners')
    for run in RUNS:collect(BASE/'art-native'/run,'native/'+run)
    for suffix in ('editor-1','retention-editor-1','retention-reopen-1'):
        collect(ROOT/('gates/new-island/aaa05-bough-broad-'+suffix),'editor/'+suffix)
    collect(ROOT/'gates/new-island/aaa05-bough-broad2-editor-1','editor/fuller-v2')
    for suffix in ('source-close-1','final-close-1','reopen-close-1','fill-close-1'):
        collect(BASE/'native'/('aaa05-bough-broad-'+suffix),'close/'+suffix)
    for file in (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa05-bough-broad2-cost-aerial-1-*.csv'):
        entries['profiling/'+file.name]=file
    assert len([k for k in entries if k.startswith('profiling/')])==6
    for name in SCRIPTS:entries['helpers/'+name]=ROOT/'scripts/game'/name
    pins=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    for name in ('bough-broad-v001','bough-broad-v002','canopy-v016'):pins+=list((ROOT/'artifacts/islands/island_02'/name).rglob('*'))
    pins+=list((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/BoughBroad_V1').glob('*.uasset'))
    pins+=list((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/BoughBroad_V2').glob('*.uasset'))
    pins=[p for p in pins if p.is_file()]
    manifest=dict(payloads=[dict(path=n,sha256=sha(p),bytes=p.stat().st_size) for n,p in sorted(entries.items())],
        tracked_assets=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(pins)])
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,file in sorted(entries.items()):z.write(file,name)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for row in manifest['payloads']:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    for i,(condition,view) in enumerate([('baseline','whole_island'),('candidate','whole_island'),('baseline','inner_wall'),('candidate','inner_wall'),('baseline','tree_distance'),('candidate','tree_distance')]):
        shutil.copy2(BASE/f'art-native/aaa05-bough-broad2-views-1/{i}-{condition}/{view}.png',OUT/(condition+'-'+view+'.png'))
    for name,path in [('retained-aerial','retain-aerial-1/whole_island.png'),('retained-arch','retain-fresh-arch-1/entrance_taxi.png')]:
        shutil.copy2(BASE/'art-native'/('aaa05-bough-broad-'+path),OUT/(name+'.png'))
    result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),tracked_assets=manifest['tracked_assets'],verified=True)
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='tracked_assets'}))
if __name__=='__main__':main()

"""Archive the finite bough motion/cost and colour-encoding diagnosis."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-bough-qualification'
RUNS=['aaa05-bough2-inspect-2','aaa05-bough2-cost-close-1','aaa05-bough2-motion-1',
 'aaa05-bough2-lod-diagnostic-1','aaa05-bough2-shadow-diagnostic-1','aaa05-bough2-unlit-diagnostic-1',
 'aaa05-bough3-inspect-1','aaa05-bough3-import-1','aaa05-bough3-lod-diagnostic-1',
 'aaa05-bough4-inspect-1','aaa05-bough4-import-1','aaa05-bough4-lod-diagnostic-1','aaa05-bough4-colour-inspect-1',
 'aaa05-bough5-inspect-1','aaa05-bough5-import-1','aaa05-bough5-lod-diagnostic-1',
 'aaa05-bough6-inspect-1','aaa05-bough6-import-1','aaa05-bough6-lod-diagnostic-1','aaa05-bough6-motion-1','aaa05-bough6-cost-close-1',
 'aaa05-bough-retain-inspect-1','aaa05-bough-retain-apply-1','aaa05-bough-retain-check-1','aaa05-bough-retain-save-1',
 'aaa05-bough-retain-aerial-1','aaa05-bough-retain-fresh-audit-1','aaa05-bough-retain-fresh-arch-1']
SCRIPTS=['new_island_art_native.py','new_island_tree_native.py','new_island_tree_runtime_review.py',
 'new_island_tree_runtime_reload.py','new_island_hism_review.py','new_island_leaf_clusters_native.py',
 'author_new_island_bough_canopy.py','new_island_bough_retention_v1.json','author_new_island_bough_padding.py',
 'author_new_island_bough_colour.py','capture_new_island_bough_motion.ps1','verify_new_island_tree_prototypes.py',
 'analyze_new_island_tree_cost.py','archive_new_island_bough_qualification.py',
 'new_island_bough_retention_native.py','new_island_canopy_placement.py','new_island_canopy_v14.json']
SCRIPTS += [f'new_island_bough_crown_{kind}_v{i}.json' for kind in ('native','runtime') for i in range(3,8)]
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    assert OUT.resolve()==Path('D:/SeaplaneVR-SourceStorage/audits/2026-09-14-bough-qualification').resolve()
    target=OUT/'raw.zip';assert not target.exists();entries={}
    def collect(folder,prefix):
        assert folder.is_dir(),folder
        for file in folder.rglob('*'):
            if file.is_file():entries[prefix+'/'+file.relative_to(folder).as_posix()]=file
    collect(BASE/'aaa05-bough-qualification-1','source-and-owners')
    for run in RUNS:collect(BASE/'art-native'/run,'native/'+run)
    for name in ('qualification','padding','colour','retention'):collect(ROOT/f'gates/new-island/aaa05-bough-{name}-editor-1','editor/'+name)
    collect(ROOT/'gates/new-island/aaa05-bough-retention-reopen-1','editor/reopen')
    for name in ('qualification','padding','colour','retention','final'):collect(BASE/f'native/aaa05-bough-{name}-close-1','close/'+name)
    for run in ('aaa05-bough2-cost-close-1','aaa05-bough6-cost-close-1'):
        for file in (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob(run+'-*.csv'):entries['profiling/'+file.name]=file
    for name in SCRIPTS:entries['helpers/'+name]=ROOT/'scripts/game'/name
    pins=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
    for name in ('bough-atlas-v002','bough-atlas-v003','canopy-v014'):pins+=list((ROOT/'artifacts/islands/island_02'/name).rglob('*'))
    for i in (3,4,5,6):pins+=list((ROOT/f'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/BoughCrown_V{i}').glob('*.uasset'))
    pins=[p for p in pins if p.is_file()]
    manifest=dict(payloads=[dict(path=n,sha256=sha(p),bytes=p.stat().st_size) for n,p in sorted(entries.items())],
        tracked_assets=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(pins)])
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,file in sorted(entries.items()):z.write(file,name)
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for row in manifest['payloads']:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    for name,run,index in [('before-near','aaa05-bough2-lod-diagnostic-1',0),('before-distant','aaa05-bough2-lod-diagnostic-1',1),
       ('padding-near','aaa05-bough4-lod-diagnostic-1',2),('padding-distant','aaa05-bough4-lod-diagnostic-1',3),
       ('balanced-near','aaa05-bough6-lod-diagnostic-1',2),('balanced-distant','aaa05-bough6-lod-diagnostic-1',3)]:
        shutil.copy2(BASE/f'art-native/{run}/{index}-candidate/tree_distance.png',OUT/(name+'.png'))
    for name,path in [('retained-aerial','aaa05-bough-retain-aerial-1/whole_island.png'),
                      ('retained-arch','aaa05-bough-retain-fresh-arch-1/entrance_taxi.png')]:
        shutil.copy2(BASE/'art-native'/path,OUT/(name+'.png'))
    result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),tracked_assets=manifest['tracked_assets'],verified=True)
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='tracked_assets'}))
if __name__=='__main__':main()

"""Preserve the finite motion/cost review, retained pilot and its failed attempts."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
CONTROL=Path('D:/SeaplaneVR-Authoring/new-island')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    out=ROOT/'docs/audits/new-island/2026-09-14-retained-crown'
    out.mkdir(parents=True,exist_ok=True)
    target=out/'raw.zip'
    assert not target.exists()
    runs=['aaa05-crown-v2-runtime-inspect-1','aaa05-crown-v2-fresh-1',
        'aaa05-crown-v2-motion-baseline-1','aaa05-crown-v2-motion-baseline-2',
        'aaa05-crown-v2-motion-candidate-1','aaa05-crown-v2-cost-close-1','aaa05-crown-v2-cost-aerial-1',
        'aaa05-canopy-v7-inspect-1','aaa05-canopy-v7-inspect-2',
        'aaa05-canopy-v7-apply-1','aaa05-canopy-v7-apply-2','aaa05-canopy-v7-apply-3',
        'aaa05-canopy-v7-restored-1','aaa05-canopy-v7-restored-diagnostic-1','aaa05-canopy-v7-restored-2',
        'aaa05-canopy-v7-check-1','aaa05-canopy-v7-bounds-1','aaa05-canopy-v7-check-2',
        'aaa05-canopy-v7-whole-1','aaa05-canopy-v7-arch-1','aaa05-canopy-v7-save-1',
        'aaa05-canopy-v7-fresh-1','aaa05-canopy-v7-geometry-1','aaa05-canopy-v7-fresh-close-1']
    entries={}
    for run in runs:
        folder=CONTROL/'art-native'/run
        assert (folder/'result.json').is_file(),run
        for file in folder.rglob('*'):
            if file.is_file() and file.suffix.lower() in ('.json','.gz','.png','.csv','.txt','.before'):
                entries['native/'+run+'/'+file.relative_to(folder).as_posix()]=file
    for run in ('aaa05-crown-v2-cost-close-1','aaa05-crown-v2-cost-aerial-1'):
        for stage in json.loads((CONTROL/'art-native'/run/'result.json').read_text())['stages']:
            entries['profiling/'+stage['file']]=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file']
    for file in (CONTROL/'aaa05-canopy-pilot-v007').iterdir():
        if file.suffix in ('.json','.log','.py'):entries['source/'+file.name]=file
    for run in ('aaa05-crown-v2-runtime-editor-1','aaa05-canopy-v7-editor-1','aaa05-canopy-v7-fresh-editor-1'):
        for name in ('editor-process.json','editor.log'):
            entries['editors/'+run+'/'+name]=ROOT/'gates/new-island'/run/name
    for run in ('aaa05-crown-v2-runtime-close-1','aaa05-canopy-v7-close-1','aaa05-canopy-v7-close-2'):
        entries['close/'+run+'.json']=CONTROL/'native'/run/'result.json'
    helpers=['new_island_tree_runtime_review.py','new_island_crown_runtime_v2.json',
        'capture_new_island_tree_motion.ps1','analyze_new_island_tree_cost.py',
        'author_new_island_canopy_pilot.py','new_island_canopy_pilot_native.py',
        'new_island_canopy_placement.py','new_island_canopy_native.py','new_island_canopy_v7.json',
        'new_island_canopy_bounds_v1.json','new_island_crown_native_v2.json','new_island_art_views.json',
        'archive_new_island_retained_crown.py']
    for name in helpers:entries['helpers/'+name]=ROOT/'scripts/game'/name
    source=ROOT/'artifacts/islands/island_02/canopy-v007'
    for file in source.iterdir():
        if file.suffix in ('.json','.py'):entries['retained-source/'+file.name]=file
    pinned=[source/'DriftwoodCove_Canopy.blend',
        ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',
        ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CrownPrototype_V2/SM_Island02_Crown_A.uasset']
    manifest=dict(payloads=[dict(path=name,sha256=sha(file),bytes=file.stat().st_size)
                            for name,file in sorted(entries.items())],
                  tracked_assets=[dict(path=file.relative_to(ROOT).as_posix(),sha256=sha(file),bytes=file.stat().st_size) for file in pinned])
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,file in sorted(entries.items()):archive.write(file,name)
        archive.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for row in manifest['payloads']:
            assert hashlib.sha256(archive.read(row['path'])).hexdigest()==row['sha256']
    for name,source_name in [('baseline-close.png','aaa05-crown-v2-motion-baseline-2/native-000.png'),
        ('candidate-close.png','aaa05-crown-v2-motion-candidate-1/native-000.png'),
        ('retained-close.png','aaa05-canopy-v7-fresh-close-1/canopy_pilot_close.png'),
        ('compact-island.png','aaa05-canopy-v7-whole-1/whole_island.png'),
        ('rock-arch.png','aaa05-canopy-v7-arch-1/entrance_taxi.png')]:
        shutil.copy2(CONTROL/'art-native'/source_name,out/name)
    result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),verified=True,
                tracked_assets=manifest['tracked_assets'])
    (out/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()

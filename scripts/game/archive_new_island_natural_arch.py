"""Archive rejected arch trials, V15 restoration and retained V21 comparison."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-natural-arch'
SCRIPTS=[
    'author_new_island.py','new_island_massing_geometry_v7.py',
    'new_island_massing_geometry_v8.py','new_island_massing_geometry_v9.py',
    'new_island_massing_geometry_v11.py','new_island_massing_geometry_v15.py',
    'new_island_massing_v15.json','new_island_canopy_v9.json',
    'new_island_canopy_v10.json','reproject_new_island_canopy_v10.py',
    'new_island_canopy_reprojection_native.py','new_island_canopy_native.py',
    'new_island_canopy_reprojection_v21_native.py','new_island_canopy_v11.json',
    'reproject_new_island_canopy_v11.py','study_new_island_arch_v21.py',
    'new_island_canopy_placement.py','place_foliage_rollout.py',
    'new_island_art_native.py','new_island_native.py',
    'new_island_art_pipeline.json','new_island_art_views.json',
    'new_island_lagoon.json','new_island_lagoon_native.py',
    'new_island_surfaces.json','new_island_water.json',
    'prepare_new_island_expectations.py','prepare_new_island_cliff_contacts.py',
    'new_island_geology_review.py','new_island_geology_review.json',
    'capture_new_island_geology_motion.ps1','shore_cost_motion.py',
    'archive_new_island_natural_arch.py',
]+[name for v in range(16,22) for name in (
    f'new_island_massing_geometry_v{v}.py',f'new_island_massing_v{v}.json',
    f'review_new_island_arch_v{v}.py')]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    OUT.mkdir(parents=True,exist_ok=True);target=OUT/'raw.zip'
    assert not target.exists(),'Preserve previous archive'
    files={}
    def collect(directory,prefix):
        assert directory.is_dir(),directory
        for path in directory.rglob('*'):
            if path.is_file():files[prefix+'/'+path.relative_to(directory).as_posix()]=path
    for v in range(16,22):collect(BASE/f'aaa03-arch-v{v}',f'source-review/aaa03-arch-v{v}')
    for category in ('art-native','native'):
        for directory in (BASE/category).glob('aaa03-arch-v2[01]-*'):
            collect(directory,category+'/'+directory.name)
    for directory in (ROOT/'gates/new-island').glob('aaa03-arch-v2[01]-*'):
        collect(directory,'editor/'+directory.name)
    for name in SCRIPTS:files['executed-sources/'+name]=ROOT/'scripts/game'/name
    native=BASE/'art-native'
    rollback=read(native/'aaa03-arch-v20-rollback-1/result.json')
    checked=read(native/'aaa03-arch-v20-check-1/result.json')
    assert rollback['result']=='REJECTED_V20_RESTORED_V15'
    assert checked['result']=='MASSING_CHECK_PASS'
    assert read(BASE/'native/aaa03-arch-v20-rejected-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    audit=read(native/'aaa03-arch-v21-fresh-audit-1/result.json')
    saved=read(native/'aaa03-arch-v21-save-1/result.json')
    motion=read(native/'aaa03-arch-v21-motion-1/result.json')
    assert audit['result']=='LAGOON_AUDIT_PASS' and saved['result']=='LAGOON_SAVE_PASS'
    assert saved['map_sha256']==audit['map_sha256']==motion['map_sha256']
    assert motion['result']=='SHORE_DIAGNOSTIC_PASS' and not motion['restore_errors']
    assert read(BASE/'native/aaa03-arch-v21-fresh-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    images={
        'entrance-before.png':'aaa03-arch-v20-before-entrance-1/entrance_taxi.png',
        'entrance-rejected.png':'aaa03-arch-v20-candidate-entrance-2/entrance_taxi.png',
        'island-before.png':'aaa03-arch-v20-before-whole-1/whole_island.png',
        'island-rejected.png':'aaa03-arch-v20-candidate-whole-1/whole_island.png',
        'arch-passage.png':'aaa03-arch-v20-candidate-passage-1/arch_passage.png',
        'entrance-retained.png':'aaa03-arch-v21-candidate-entrance-1/entrance_taxi.png',
        'compact-island.png':'aaa03-arch-v21-fresh-whole-1/whole_island.png',
    }
    for name,relative in images.items():
        source=native/relative
        assert source.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        shutil.copy2(source,OUT/name)
    pins={}
    for directory in [f'massing-v{v:03}' for v in range(16,22)]+['canopy-v010','canopy-v011']:
        for path in (ROOT/'artifacts/islands/island_02'/directory).rglob('*'):
            if path.is_file():pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for path in (ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Massing_V20').rglob('*.uasset'):
        pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for path in (ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Massing_V21').rglob('*.uasset'):
        pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for name in SCRIPTS:
        path=ROOT/'scripts/game'/name;pins[path.relative_to(ROOT).as_posix()]=sha(path)
    mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    pins[mapfile.relative_to(ROOT).as_posix()]=sha(mapfile)
    assert sha(mapfile)==audit['map_sha256']
    (OUT/'checkpoint-files.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf-8')
    manifest={name:dict(bytes=path.stat().st_size,sha256=sha(path)) for name,path in sorted(files.items())}
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,path in sorted(files.items()):archive.write(path,name)
        archive.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for name,row in manifest.items():
            data=archive.read(name)
            assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    result=dict(result='NATURAL_ARCH_ARCHIVE_VERIFIED',payloads=len(manifest),
        bytes=target.stat().st_size,sha256=sha(target),checkpoint_files=len(pins),map_sha256=audit['map_sha256'])
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()

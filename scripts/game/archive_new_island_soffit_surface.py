"""Preserve the inspected Surface V3 source, rejected trials and retained V6 evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-soffit-surface'
SCRIPTS=[
    'new_island_art_native.py','new_island_soffit_surface.py','new_island_native.py',
    'new_island_surfaces.json','new_island_art_pipeline.json','new_island_art_views.json',
    'new_island_massing_v24.json','new_island_canopy_v12.json','new_island_canopy_placement.py',
    'new_island_water_native.py','build_forest_floor_materials.py','new_island_geology_review.py',
    'new_island_geology_review.json','capture_new_island_geology_motion.ps1','shore_cost_motion.py',
    'archive_new_island_soffit_surface.py',
]+[f'new_island_surfaces_v{v}.json' for v in (3,4,5,6)]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    OUT.mkdir(parents=True,exist_ok=True);target=OUT/'raw.zip'
    assert not target.exists(),'Preserve the previous archive'
    files={}
    def collect(directory,prefix):
        assert directory.is_dir(),directory
        for path in directory.rglob('*'):
            if path.is_file():files[prefix+'/'+path.relative_to(directory).as_posix()]=path
    collect(BASE/'aaa03-soffit','executed-trial-snapshots')
    for category in ('art-native','native'):
        for directory in (BASE/category).glob('aaa03-soffit-*'):
            collect(directory,category+'/'+directory.name)
    for directory in (ROOT/'gates/new-island').glob('aaa03-soffit-*'):
        collect(directory,'editor/'+directory.name)
    for name in SCRIPTS:files['executed-sources/'+name]=ROOT/'scripts/game'/name
    native=BASE/'art-native'
    audit=read(native/'aaa03-soffit-v6-fresh-audit-1/result.json')
    saved=read(native/'aaa03-soffit-v6-save-1/result.json')
    motion=read(native/'aaa03-soffit-v6-motion-1/result.json')
    assert audit['result']=='SURFACE_AUDIT_PASS' and saved['result']=='SURFACE_SAVE_PASS'
    assert audit['bindings']==saved['bindings']==34
    assert saved['map_sha256']==audit['map_sha256']==motion['map_sha256']
    assert motion['result']=='SHORE_DIAGNOSTIC_PASS' and not motion['restore_errors'] and not motion['dirty_after']
    assert read(BASE/'native/aaa03-soffit-v6-fresh-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    assert read(BASE/'aaa03-soffit/owners-closed.json')['result']=='OWNERS_EXITED'
    images={
        'underside-before.png':'aaa03-soffit-before-1/arch_soffit.png',
        'underside-colour-trial.png':'aaa03-soffit-v4-after-1/arch_soffit.png',
        'underside-retained.png':'aaa03-soffit-v6-after-1/arch_soffit.png',
        'entrance-retained.png':'aaa03-soffit-v6-front-1/arch_detail_front.png',
        'compact-island.png':'aaa03-soffit-v6-aerial-1/whole_island.png',
        'lagoon-from-arch.png':'aaa03-soffit-v6-fresh-passage-1/arch_passage.png',
    }
    for name,relative in images.items():
        source=native/relative
        assert source.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        shutil.copy2(source,OUT/name)
    pins={}
    for v in (3,4,5,6):
        for path in (ROOT/f'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Surface_V{v}').rglob('*.uasset'):
            pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for path in (ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Massing_V24').rglob('*.uasset'):
        pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for relative in ('artifacts/islands/island_02/massing-v024/DriftwoodCove_Massing.blend',
                     'artifacts/islands/island_02/canopy-v012/DriftwoodCove_Canopy.blend'):
        path=ROOT/relative;pins[relative]=sha(path)
    settings=read(ROOT/'scripts/game/new_island_surfaces_v6.json')
    for relative,digest in settings['soffit_projection']['source_packages'].items():
        assert sha(ROOT/relative)==digest;pins[relative]=digest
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
    result=dict(result='SOFFIT_SURFACE_ARCHIVE_VERIFIED',payloads=len(manifest),bytes=target.stat().st_size,
                sha256=sha(target),checkpoint_files=len(pins),map_sha256=audit['map_sha256'])
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()

"""Preserve the V25/WaterV5 source, diagnostic history and saved native review."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-offshore-depth'
SCRIPTS=[
    'new_island_massing_geometry_v25.py','new_island_massing_v25.json','review_new_island_coast_v25.py',
    'prepare_new_island_coast_contacts.py','prepare_new_island_expectations.py','prepare_new_island_cliff_contacts.py',
    'new_island_water_coast.json','new_island_water_coast_native.py','new_island_water_edge_native.py',
    'prepare_new_island_water_depth.py','new_island_water_native.py','new_island_water.json',
    'new_island_water_depth.json','new_island_water_depth_native.py','new_island_water_optics.json',
    'new_island_water_optics_native.py','new_island_water_path.json','new_island_water_path_native.py',
    'new_island_native.py','new_island_art_native.py','new_island_art_pipeline.json','new_island_art_views.json',
    'new_island_surfaces.json','new_island_lagoon.json','new_island_canopy_placement.py','new_island_canopy_v13.json',
    'reproject_new_island_canopy_v13.py','new_island_water_review.py','new_island_water_review.json',
    'capture_new_island_water_motion.ps1','shore_cost_motion.py','archive_new_island_coast.py',
]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    OUT.mkdir(parents=True,exist_ok=True);target=OUT/'raw.zip';assert not target.exists()
    files={}
    def collect(directory,prefix):
        assert directory.is_dir(),directory
        for path in directory.rglob('*'):
            if path.is_file():files[prefix+'/'+path.relative_to(directory).as_posix()]=path
    collect(BASE/'aaa04-coast-v25','source-and-owner-receipts')
    for category in ('art-native','native'):
        for pattern in ('aaa04-water-edge-*','aaa04-water-coast-*','aaa04-coast-v25-*'):
            for directory in (BASE/category).glob(pattern):collect(directory,category+'/'+directory.name)
    for pattern in ('aaa04-water-edge-*','aaa04-coast-v25-*'):
        for directory in (ROOT/'gates/new-island').glob(pattern):collect(directory,'editor/'+directory.name)
    for name in SCRIPTS:files['executed-sources/'+name]=ROOT/'scripts/game'/name
    native=BASE/'art-native';fresh=read(native/'aaa04-coast-v25-fresh-audit-2/result.json')
    saved=read(native/'aaa04-coast-v25-save-1/result.json');motion=read(native/'aaa04-coast-v25-motion-1/result.json')
    assert fresh['result']=='MASSING_AUDIT_PASS' and saved['result']=='MASSING_SAVE_PASS'
    assert fresh['map_sha256']==saved['map_sha256']==motion['map_sha256']
    assert motion['result']=='SHORE_DIAGNOSTIC_PASS' and not motion['restore_errors'] and not motion['dirty_after']
    assert read(BASE/'aaa04-coast-v25/owners-closed.json')['result']=='OWNERS_EXITED'
    images={
        'island-before.png':'aaa04-water-edge-before-aerial-1/whole_island.png',
        'island-retained.png':'aaa04-coast-v25-fresh-aerial-1/whole_island.png',
        'entrance.png':'aaa04-coast-v25-front-1/arch_detail_front.png',
        'lagoon-from-arch.png':'aaa04-coast-v25-passage-1/arch_passage.png',
        'home-water-v5.png':'aaa04-water-coast-home-warm-1/home_water.png',
        'home-water-v4.png':'aaa04-water-coast-home-baseline-warm-1/home_water.png',
    }
    for name,relative in images.items():
        source=native/relative;assert source.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        shutil.copy2(source,OUT/name)
    pins={}
    for directory in ('Massing_V25','Water_V5','WaterEdge_Diagnostics','Surface_V6'):
        for path in (ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/directory).rglob('*.uasset'):
            pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for directory in ('massing-v025','canopy-v013','water-depth-v002'):
        for path in (ROOT/'artifacts/islands/island_02'/directory).rglob('*'):
            if path.is_file():pins[path.relative_to(ROOT).as_posix()]=sha(path)
    for name in SCRIPTS:
        path=ROOT/'scripts/game'/name;pins[path.relative_to(ROOT).as_posix()]=sha(path)
    mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert sha(mapfile)==fresh['map_sha256'];pins[mapfile.relative_to(ROOT).as_posix()]=sha(mapfile)
    (OUT/'checkpoint-files.json').write_text(json.dumps(pins,indent=2)+'\n')
    manifest={name:dict(bytes=path.stat().st_size,sha256=sha(path)) for name,path in sorted(files.items())}
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,path in sorted(files.items()):archive.write(path,name)
        archive.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for name,row in manifest.items():
            data=archive.read(name);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    result=dict(result='COAST_DEPTH_ARCHIVE_VERIFIED',payloads=len(manifest),bytes=target.stat().st_size,sha256=sha(target),checkpoint_files=len(pins),map_sha256=fresh['map_sha256'])
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()

"""Archive finite V12–V14 source/native reviews and pin the retained checkpoint."""
from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-hero-geology'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    target=OUT/'raw.zip';assert not target.exists(),'Preserve previous archive'
    files={}
    for revision in (12,13,14):
        d=BASE/f'aaa03-geology-v{revision}'
        for p in d.rglob('*'):
            if p.is_file():files['source-review/'+d.name+'/'+p.relative_to(d).as_posix()]=p
    for category in ('art-native','native'):
        for d in (BASE/category).glob('aaa03-geology-v14-*'):
            for p in d.rglob('*'):
                if p.is_file():files[category+'/'+d.name+'/'+p.relative_to(d).as_posix()]=p
    for d in (ROOT/'gates/new-island').glob('aaa03-geology-v14-*'):
        for p in d.rglob('*'):
            if p.is_file():files['editor/'+d.name+'/'+p.relative_to(d).as_posix()]=p
    scripts=['author_new_island.py','new_island_massing_geometry_v9.py','new_island_massing_geometry_v11.py',
             'new_island_massing_geometry_v12.py','new_island_massing_geometry_v13.py',
             'new_island_massing_v12.json','new_island_massing_v13.json','new_island_massing_v14.json',
             'review_new_island_geology_v12.py','review_new_island_geology_v13.py','review_new_island_geology_v14.py',
             'reproject_new_island_canopy_v8.py','new_island_canopy_v8.json','new_island_canopy_placement.py',
             'new_island_art_native.py','new_island_native.py','new_island_art_pipeline.json','new_island_art_views.json',
             'new_island_lagoon.json','new_island_surfaces.json','new_island_water.json',
             'prepare_new_island_hero_contacts.py','prepare_new_island_cliff_contacts.py','prepare_new_island_expectations.py',
             'new_island_geology_review.py','new_island_geology_review.json','capture_new_island_geology_motion.ps1',
             'shore_cost_motion.py','archive_new_island_hero_geology.py']
    for n in scripts:files['executed-sources/'+n]=ROOT/'scripts/game'/n
    old=BASE/'aaa03-geology-v14/art-native-before-motion-dispatch.py'
    if not old.exists():old.write_bytes(subprocess.check_output(['git','show','c6b801ac:scripts/game/new_island_art_native.py'],cwd=ROOT))
    assert sha(old)=='068d1ed65c91b44cc596679269d7c7a5efe885f28a5ed6e5f9852d6c40d5ed54'
    files['executed-sources/art-native-before-motion-dispatch.py']=old
    native=BASE/'art-native'
    audit=json.loads((native/'aaa03-geology-v14-fresh-audit-1/result.json').read_text())
    motion=json.loads((native/'aaa03-geology-v14-motion-1/result.json').read_text())
    assert audit['result']=='LAGOON_AUDIT_PASS' and motion['result']=='SHORE_DIAGNOSTIC_PASS' and not motion['restore_errors']
    assert motion['map_sha256']==audit['map_sha256']
    close=json.loads((BASE/'native/aaa03-geology-v14-fresh-close-1/result.json').read_text())
    assert close['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
    images={'cliff-before.png':'aaa03-geology-v14-before-inner-1/inner_wall.png',
            'cliff-after.png':'aaa03-geology-v14-candidate-inner-1/inner_wall.png',
            'compact-island.png':'aaa03-geology-v14-fresh-whole-1/whole_island.png',
            'arch-entrance.png':'aaa03-geology-v14-candidate-entrance-1/entrance_taxi.png'}
    for name,rel in images.items():shutil.copy2(native/rel,OUT/name)
    pins={}
    for directory in ('massing-v012','massing-v013','massing-v014','canopy-v008'):
        for p in (ROOT/'artifacts/islands/island_02'/directory).rglob('*'):
            if p.is_file():pins[p.relative_to(ROOT).as_posix()]=sha(p)
    for p in (ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/Massing_V14').rglob('*.uasset'):
        pins[p.relative_to(ROOT).as_posix()]=sha(p)
    for n in scripts:p=ROOT/'scripts/game'/n;pins[p.relative_to(ROOT).as_posix()]=sha(p)
    mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    pins[mapfile.relative_to(ROOT).as_posix()]=sha(mapfile);assert sha(mapfile)==audit['map_sha256']
    (OUT/'checkpoint-files.json').write_text(json.dumps(pins,indent=2)+'\n')
    manifest={n:dict(bytes=p.stat().st_size,sha256=sha(p)) for n,p in sorted(files.items())}
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,p in sorted(files.items()):z.write(p,n)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None
        for n,row in manifest.items():
            data=z.read(n);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    result=dict(result='HERO_GEOLOGY_ARCHIVE_VERIFIED',payloads=len(manifest),bytes=target.stat().st_size,
                sha256=sha(target),checkpoint_files=len(pins),map_sha256=audit['map_sha256'])
    (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':main()

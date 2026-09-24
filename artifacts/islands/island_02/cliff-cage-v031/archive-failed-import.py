"""Archive and remove only the five unbound packages from the failed native import."""
from pathlib import Path
import json,gzip,shutil,os
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def run(N,run_id):
    assert run_id=='aaa03-cage31-failed-import-archive-1'
    U=N.U;N.clean_world();assert not getattr(U,'_island02_cliff_cage_v31',None)
    out=B/run_id;out.mkdir(exist_ok=False)
    before=json.loads((B/'aaa03-cage31-inspect-1/packages-before.json').read_text());current=N.packages()
    diag=json.loads((B/'aaa03-cage31-import-diag-1/result.json').read_text());added=set(current)-set(before)
    assert len(added)==5 and added==set(diag['added_packages']) and all(current.get(k)==v for k,v in before.items())
    assert json.loads((B/'aaa03-cage31-import-1/result.json').read_text())['result']=='FAIL'
    V=N.module('make_navigation_scene')
    def unchanged():
        world=N.module('assign_production_cockpit').observe(U,V)
        V.C.equal(world,json.loads(gzip.decompress((B/'aaa03-cage31-inspect-1/world-before.json.gz').read_bytes())),'Full world exact; failed import never bound')
    unchanged()
    content=N.ROOT/'unreal/SeaplaneVR/Content';root=Path('D:/SeaplaneVR-Authoring/new-island/native-content/CliffCage_V31').resolve();archive=H/'failed-native-packages';assert not archive.exists();archive.mkdir()
    packages={};refs={};declared={'/Game/'+k[:-7] for k in added}
    for key in sorted(added):
        assert key.startswith('SeaplaneVR/Islands/Island02/CliffCage_V31/') and key.endswith('.uasset')
        source=content/key;target=archive/Path(key).name;assert source.resolve().parent==root and not target.exists()
        shutil.copyfile(source,target);assert N.sha(target)==current[key];packages[key]=dict(sha256=current[key],archive=target.name)
    for package in sorted(declared):
        refs[package]=[str(x).split('.')[0] for x in U.EditorAssetLibrary.find_package_referencers_for_asset(package,True)]
        assert set(refs[package])<=declared,(package,refs[package])
    N.write(archive/'manifest.json',dict(result='FAILED_UNBOUND_IMPORT_ARCHIVED',packages=packages,references=refs,source_sha256=diag['source_sha256']))
    for package in sorted(declared,key=lambda x:(0 if '/SM_' in x else 1,x)):
        assert U.EditorAssetLibrary.delete_asset(package),package
    N.clean_world();assert N.packages()==before;unchanged()
    r=dict(result='FAILED_IMPORT_ARCHIVED_ORIGINAL_WORLD_EXACT',pid=os.getpid(),archived_packages=packages,world_never_changed=True,all_previous_packages_exact=len(before),map_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'),native_candidate_acceptance=False)
    N.write(out/'result.json',r);return json.dumps(r)

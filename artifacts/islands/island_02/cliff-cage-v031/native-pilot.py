from pathlib import Path
import runpy,json,gzip,os,shutil
H=Path(__file__).parent;BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def main(N,mode,run_id):
    if mode=='IMPORT_DIAG':return runpy.run_path(str(H/'import-diagnostic.py'))['run'](N,run_id)
    if mode=='FAILED_IMPORT_ARCHIVE':return runpy.run_path(str(H/'archive-failed-import.py'))['run'](N,run_id)
    if mode.startswith('PLAIN_'):return runpy.run_path(str(H/'plain-native.py'))['main'](N,mode.removeprefix('PLAIN_'),run_id)
    if mode!='ARCHIVE_REMOVE':return runpy.run_path(str(H/'candidate-native.py'))['main'](N,mode,run_id)
    U=N.U;assert run_id=='aaa03-cage31-archive-remove-1' and not getattr(U,'_island02_cliff_cage_v31',None)
    N.clean_world();out=BASE/run_id;out.mkdir(exist_ok=False)
    before=json.loads((BASE/'aaa03-cage31-inspect-1/packages-before.json').read_text())
    imported=json.loads((BASE/'aaa03-cage31-import-1/result.json').read_text());restored=json.loads((BASE/'aaa03-cage31-restore-1/result.json').read_text())
    assert imported['result']=='CLIFF_RELIEF_IMPORTED_UNBOUND' and restored['result']=='CLIFF_RELIEF_EXACT_WORLD_RESTORED'
    current=N.packages();added=set(current)-set(before);assert added==set(imported['new_packages'])
    assert all(current.get(k)==v for k,v in before.items())
    prefix='SeaplaneVR/Islands/Island02/CliffCage_V31/';assert added and all(k.startswith(prefix) and k.endswith('.uasset') for k in added)
    content=N.ROOT/'unreal/SeaplaneVR/Content';archive=H/'native-packages'
    # This fresh trial folder was explicitly placed on D through a workspace junction.
    trial_root=Path('D:/SeaplaneVR-Authoring/new-island/native-content/CliffCage_V31').resolve()
    assert (content/prefix).resolve()==trial_root
    assert not archive.exists();archive.mkdir()
    packages={};declared={'/Game/'+k[:-7] for k in added};references={}
    for key in sorted(added):
        source=content/key;target=archive/Path(key).name
        assert source.resolve().parent==trial_root and not target.exists()
        shutil.copyfile(source,target);assert N.sha(target)==current[key];packages[key]=dict(sha256=current[key],archive=target.name)
    for package in sorted(declared):
        refs=[str(x).split('.')[0] for x in U.EditorAssetLibrary.find_package_referencers_for_asset(package,True)]
        assert set(refs)<=declared,(package,refs);references[package]=refs
    N.write(archive/'manifest.json',dict(result='NATIVE_TRIAL_PACKAGES_ARCHIVED',packages=packages,source_sha256=json.loads((H/'manifest.json').read_text())['source_sha256'],references=references))
    order=sorted(declared,key=lambda x:(0 if '/SM_' in x else 1 if '/MI_' in x else 2,x))
    for package in order:assert U.EditorAssetLibrary.delete_asset(package),package
    N.clean_world();assert N.packages()==before
    V=N.module('make_navigation_scene');observed=N.module('assign_production_cockpit').observe(U,V)
    V.C.equal(observed,json.loads(gzip.decompress((BASE/'aaa03-cage31-inspect-1/world-before.json.gz').read_bytes())),'Full world exact after trial archival/removal')
    result=dict(result='TRIAL_ARCHIVED_COMPLETE_PACKAGE_SET_RESTORED',pid=os.getpid(),archived_packages=packages,external_references_absent=True,all_previous_packages_exact=len(before),world_exact=True,map_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    N.write(out/'result.json',result);return json.dumps(result)

"""Archive only the two unbound failed-import trial meshes, preserving the exact world."""
from pathlib import Path
import json,gzip,os,shutil
def main(N,run_id):
    U=N.U;H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');out=B/run_id;out.mkdir(exist_ok=False)
    assert run_id=='aaa03-cage24-failed-import-cleanup-2' and not getattr(U,'_island02_cliff_cage_v24',None)
    failed=json.loads((B/'aaa03-cage24-import-1/result.json').read_text());assert failed['result']=='FAIL' and not failed['restore_required']
    N.clean_world();V=N.module('make_navigation_scene');observe=lambda:N.module('assign_production_cockpit').observe(U,V)
    expected=json.loads(gzip.decompress((B/'aaa03-cage24-inspect-1/world-before.json.gz').read_bytes()));V.C.equal(observe(),expected,'Failed import remained unbound')
    before=json.loads((B/'aaa03-cage24-inspect-1/packages-before.json').read_text());current=N.packages();assert all(current.get(k)==v for k,v in before.items());added=set(current)-set(before)
    expected_names=['SM_Island02_CliffCageV24_Sector_04','SM_Island02_CliffCageV24_Sector_05','Island02_ground','Island02_rock','Island02_sand','Island02_seabed']
    assert added=={'SeaplaneVR/Islands/Island02/CliffCage_V24/'+name+'.uasset' for name in expected_names}
    archive=H/'failed-native-import';archive.mkdir();declared={'/Game/'+k[:-7] for k in added};rows=[]
    for key in sorted(added):
        src=N.ROOT/'unreal/SeaplaneVR/Content'/key;dst=archive/Path(key).name;shutil.copyfile(src,dst);assert N.sha(dst)==current[key]
        path='/Game/'+key[:-7];refs=[str(x).split('.')[0] for x in U.EditorAssetLibrary.find_package_referencers_for_asset(path,True)];assert set(refs)<=declared
        rows.append(dict(package=key,sha256=current[key],archive=str(dst),references=refs))
    for path in sorted(declared,key=lambda x:(0 if '/SM_' in x else 1,x)):assert U.EditorAssetLibrary.delete_asset(path)
    N.clean_world();assert N.packages()==before;V.C.equal(observe(),expected,'Exact world after failed import archival')
    result=dict(result='FAILED_UNBOUND_IMPORT_ARCHIVED_REMOVED',pid=os.getpid(),packages=rows,original_packages_exact=len(before),world_exact=True,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    N.write(archive/'manifest.json',result);N.write(out/'result.json',result);return json.dumps(result)

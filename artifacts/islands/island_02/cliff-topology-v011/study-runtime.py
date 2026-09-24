"""Reopen the retained shore4 map for repeatable Unreal review, then restore production."""
from pathlib import Path
import json,gzip,os,traceback
H=Path(__file__).parent
STATE='_island02_topology11_review'
def main(N,mode,run_id):
    U=N.U;out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());m=json.loads((H/'study-manifest.json').read_text());production=N.MAP;study=m['map'];content=N.ROOT/'unreal/SeaplaneVR/Content';V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    def checked_packages():
        expected=json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous69-inspect-1')/'packages-before.json').read_text());assert not set(expected)&set(m['retained_packages']);expected.update(json.loads((H.with_name('cliff-cage-v070')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('shore-foot-v001')/'native-packages.json').read_text())['packages']);expected.update(json.loads((H.with_name('shore-foot-v002')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('shore-foot-v003')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('shore-foot-v004')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-panel-v006')/'native-packages.json').read_text())['packages']);expected.update(json.loads((H.with_name('cliff-topology-v004')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-topology-v005')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-topology-v006')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-topology-v007')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-topology-v008')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-topology-v009')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('cliff-topology-v010')/'native-packages.json').read_text())['packages']);expected.update(m['retained_packages']);actual=N.packages();assert actual==expected,'Review baseline packages changed; inspect and version intended edits';return actual
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),map=study,production_promoted=False,whole_goal_accepted=False)
    try:
        assert N.sha(content/(study.removeprefix('/Game/')+'.umap'))==m['map_sha256']
        assert N.sha(content/(production.removeprefix('/Game/')+'.umap'))=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1'
        if mode=='OPEN':
            N.clean_world();assert not getattr(U,STATE,None) and not getattr(U,'_island02_cliff_topology11',None);before=observe();V.C.equal(before,json.loads(gzip.decompress((Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous69-inspect-1')/'world-before.json.gz').read_bytes())),'Canonical world before reopening study');packages=checked_packages()
            s=dict(pid=os.getpid(),before=before,packages=packages);setattr(U,STATE,s)
            assert U.EditorLoadingAndSavingUtils.load_map(study);N.MAP=study;N.clean_world();actual=observe();V.C.equal(actual,json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes())),'Whole saved topology11 world');s['after']=actual
            r.update(result='TOPOLOGY11_SAVED_ART_MAP_OPENED',all_saved_world_exact=True,restore_required=True,map_sha256=m['map_sha256'])
        else:
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid(),'Open the exact study first';N.MAP=study;N.clean_world();V.C.equal(observe(),s['after'],'Exact owned saved study')
            if mode=='CLOSE':
                assert checked_packages()==s['packages'];assert U.EditorLoadingAndSavingUtils.load_map(production);N.MAP=production;N.clean_world();V.C.equal(observe(),s['before'],'Full canonical world restored');setattr(U,STATE,None);r.update(result='TOPOLOGY11_STUDY_CLOSED_CANONICAL_RESTORED')
            elif mode.startswith('VIEW_'):
                names={'VIEW_AERIAL':'whole_island','VIEW_WIDE':'whole_lagoon','VIEW_RIGHT':'right_transition','VIEW_ENTRANCE':'arch_passage','VIEW_BEACH':'beach_to_water','VIEW_OFFSHORE':'offshore_approach','VIEW_DETAIL':'panel_detail','VIEW_CONTEXT':'panel_context','VIEW_FOOT':'cliff_foot','VIEW_OVERHEAD':'lagoon_overhead'};name=names[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['panel_detail']={'position':[-43,134,25],'target':[-72,128,32]};views['panel_context']={'position':[-10,117,8],'target':[-61,128,22]};p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
            else:raise ValueError('Unknown saved study review mode: '+mode)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
    finally:N.MAP=production

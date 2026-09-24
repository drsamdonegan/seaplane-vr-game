"""Save the qualified 18-slot substrate correction, preserving exact existing assets."""
from pathlib import Path
import copy,gc,gzip,json,os,re,runpy,shutil,traceback
OUT=Path(__file__).parent

def verify_assets(N):
    # Reuse the saved/pinned material, textures and original authoring recipe.
    return runpy.run_path(str(N.ROOT/'artifacts/islands/island_02/shore-detail-v001/retention.py'))['verify_assets'](N)

def main(N,mode,run_id):
    assert mode in ('SAVE','AUDIT') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    q=json.loads((OUT/'config.json').read_text());out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';map_key='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    def observe():return O.observe(U,V)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        N.clean_world();material=verify_assets(N)
        assert not getattr(U,'_island02_substrate_review_v1',{}).get('active') and not getattr(U,'_island02_water_boundary_v1',{}).get('active')
        if mode=='SAVE':
            assert not (OUT/'retention.json').exists() and N.sha(map_file)==q['map_sha256']
            state=getattr(U,'_island02_water_boundary_v1');assert state['pid']==os.getpid()
            V.C.equal(observe(),state['world'],'Retained world before substrate save');assert N.packages()==state['packages']
            decision=json.loads((OUT/'visual-review.json').read_text());assert decision['decision']=='RETAIN_SUBSTRATE_CONTINUITY_PROGRESS'
            cost=json.loads((Path(decision['cost'])/'result.json').read_text());assert cost['result']=='SUBSTRATE_REVIEW_PASS' and not cost['restore_errors'] and len(cost['stages'])==8
            motion=json.loads((Path(decision['motion'])/'result.json').read_text());assert motion['result']=='SUBSTRATE_REVIEW_PASS' and not motion['restore_errors']
            frames=json.loads((Path(decision['motion'])/'capture-times.json').read_text());assert len(frames)>=8
            assert all((Path(decision['motion'])/name).exists() for name in decision['motion_frames_reviewed'])
            controls,old,new=runpy.run_path(str(OUT/'review.py'))['bindings'](N);assert new==material
            expected=copy.deepcopy(state['world']);bindings=[]
            for c,slot in controls:
                owner=c.get_owner().get_path_name();path=c.get_path_name();row=expected['actors'][owner]['components'][path]
                for key in ('materials','override_materials'):
                    assert row[key][slot]==old.get_path_name();row[key][slot]=new.get_path_name()
                bindings.append(dict(actor=owner,component=path,slot=slot,previous=old.get_path_name(),material=new.get_path_name()))
            shutil.copy2(map_file,out/'L_IslandJourney_V1-before.umap')
            for c,slot in controls:c.set_material(slot,new);assert c.get_material(slot)==new
            V.C.equal(observe(),expected,'Exactly 18 substrate material bindings');assert N.packages()==state['packages']
            assert set(O.dirty_package_names(U))<={N.MAP}
            assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level();N.clean_world()
            r['phase']='SAVED';packages=N.packages();saved_hash=N.sha(map_file)
            assert saved_hash!=q['map_sha256'] and set(packages)==set(state['packages'])
            for key,value in state['packages'].items():
                if key!=map_key:assert packages[key]==value,key
            del controls;gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world()
            V.C.equal(observe(),expected,'Reopened substrate correction exact');assert N.packages()==packages
            record=dict(map_sha256=saved_hash,previous_map_sha256=q['map_sha256'],material=new.get_path_name(),parent=new.get_editor_property('parent').get_path_name(),bindings=bindings,source_material_retention='artifacts/islands/island_02/shore-detail-v001/retention.json',geometry_and_822_plant_poses_unchanged=True,water_and_existing_packages_unchanged=True,full_AAA_complete=False,save_receipt=str(out/'result.json'))
            N.write(OUT/'retention.json',record);N.write(OUT/'retained-packages.json',packages)
            (OUT/'retained-world.json.gz').write_bytes(gzip.compress(json.dumps(expected,separators=(',',':')).encode()))
        else:
            record=json.loads((OUT/'retention.json').read_text());assert N.sha(map_file)==record['map_sha256']
            expected=json.loads(gzip.decompress((OUT/'retained-world.json.gz').read_bytes()))
            V.C.equal(observe(),expected,'Retained substrate world exact');assert N.packages()==json.loads((OUT/'retained-packages.json').read_text())
        p=json.loads((N.ROOT/q['terrain']).read_text());preserved,_=N.preserve_home(p,True)
        r.update(result='SUBSTRATE_'+mode+'_PASS',map_sha256=record['map_sha256'],preservation=preserved,changed_bindings=18,geometry_and_822_plant_poses_unchanged=True,full_AAA_complete=False)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

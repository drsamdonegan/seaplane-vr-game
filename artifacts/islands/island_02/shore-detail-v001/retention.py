"""Retain only the inspected island sand bindings and verify saved persistence."""
from pathlib import Path
import json,os,gzip,gc,shutil,traceback
OUT=Path(__file__).parent

def verify_assets(N):
    record=json.loads((OUT/'retention.json').read_text());U=N.U;E=U.MaterialEditingLibrary
    for key,value in record['asset_packages'].items():assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/key)==value,('Shore asset differs',key)
    mi=U.load_asset(record['material']);assert mi and mi.get_editor_property('parent').get_path_name()==record['parent']
    for key,value in record['scalars'].items():assert abs(float(E.get_material_instance_scalar_parameter_value(mi,key))-value)<1e-5,key
    tint=E.get_material_instance_vector_parameter_value(mi,'SandTint');assert max(abs(a-b) for a,b in zip([tint.r,tint.g,tint.b],record['tint']))<1e-5
    for key,path in record['textures'].items():assert E.get_material_instance_texture_parameter_value(mi,key).get_path_name()==path
    return mi

def main(N,mode,run_id):
    assert mode in ('SAVE','AUDIT');U=N.U;E=U.MaterialEditingLibrary;q=json.loads((OUT/'config.json').read_text())
    target=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;target.mkdir(exist_ok=False)
    r=dict(mode=mode,result='FAIL',pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';map_key='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    try:
        assert not getattr(U,'_island02_shore_review_v1',{}).get('active')
        if mode=='SAVE':
            assert not (OUT/'retention.json').exists()
            state=getattr(U,'_island02_shore_detail_v1');assert state['phase']=='APPLIED' and state['pid']==os.getpid()
            V.C.equal(observe(),state['after'],'Exact reviewed sand preview');assert N.packages()==state['built_packages']
            assert N.sha(map_file)==q['expected_map_sha256']
            dirty=O.dirty_package_names(U);assert set(dirty)<={N.MAP}
            cost=json.loads((target.parent/'aaa04-shore-final-cost-1/result.json').read_text());assert cost['result']=='SHORE_REVIEW_PASS' and cost['config_sha256']==N.sha(OUT/'config.json') and not cost['restore_errors']
            review=json.loads((OUT/'visual-review.json').read_text());assert review['decision']=='RETAIN_AS_BEACH_DETAIL_PROGRESS' and review['config_sha256']==N.sha(OUT/'config.json')
            shutil.copy2(map_file,target/'L_IslandJourney_V1-before.umap')
            mi=U.load_asset(state['candidate']);assert mi
            assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level();N.clean_world()
            state['phase']='SAVED';saved_hash=N.sha(map_file)
            packages=N.packages()
            for key,value in state['built_packages'].items():
                if key!=map_key:assert packages.get(key)==value,key
            assert set(packages)==set(state['built_packages'])
            V.C.equal(observe(),state['after'],'Saving preserves exact reviewed world')
            gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world();V.C.equal(observe(),state['after'],'Saved map reopens with exact sand-only change')
            assert N.packages()==packages and N.sha(map_file)==saved_hash
            record=dict(map_sha256=saved_hash,previous_map_sha256=q['expected_map_sha256'],material=mi.get_path_name(),parent=mi.get_editor_property('parent').get_path_name(),asset_packages={k:v for k,v in packages.items() if k.startswith(q['destination'][6:]+'/')},scalars={str(k):float(E.get_material_instance_scalar_parameter_value(mi,k)) for k in E.get_scalar_parameter_names(mi)},tint=q['sand_tint'],textures={str(k):E.get_material_instance_texture_parameter_value(mi,k).get_path_name() for k in E.get_texture_parameter_names(mi) if E.get_material_instance_texture_parameter_value(mi,k)},bindings=state['observation']['bindings'],config_sha256=N.sha(OUT/'config.json'),save_receipt=str(target/'result.json'),visual_review=str(OUT/'visual-review.json'),pipeline_order=['INSPECT','BUILD','APPLY','TUNE','SLOPE','BEACH_MASK','CHECK','SAVE'],full_AAA_complete=False)
            assert len(record['asset_packages'])==5
            (OUT/'retained-world.json.gz').write_bytes(gzip.compress(json.dumps(state['after'],separators=(',',':')).encode()))
            N.write(OUT/'retained-packages.json',packages);N.write(OUT/'retention.json',record);verify_assets(N)
        else:
            N.clean_world();record=json.loads((OUT/'retention.json').read_text());assert N.sha(map_file)==record['map_sha256']
            verify_assets(N);expected=json.loads(gzip.decompress((OUT/'retained-world.json.gz').read_bytes()));V.C.equal(observe(),expected,'Retained shoreline world exact')
            assert N.packages()==json.loads((OUT/'retained-packages.json').read_text())
        p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v030/runtime-config.json').read_text());preserved,_=N.preserve_home(p,True)
        r.update(result='SHORE_'+mode+'_PASS',map_sha256=record['map_sha256'],preservation=preserved,changed_bindings=17,geometry_and_tree_poses_unchanged=True,full_AAA_complete=False)
        N.write(target/'result.json',r);return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc();N.write(target/'result.json',r);raise

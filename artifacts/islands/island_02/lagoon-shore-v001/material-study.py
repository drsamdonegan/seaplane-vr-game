"""Slope-aware sediment on the new island's limestone; no geometry or water edits."""
from pathlib import Path
import json,copy,gzip
H=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/LagoonShore_V1Trial'
PARENT=DEST+'/M_LagoonShore01';INSTANCE=DEST+'/MI_LagoonShore01';STUDY=DEST+'/L_Island02LagoonShore01'
RECIPE=dict(normal_z_fade=[.35,.80],intent='Retain mineral sediment on upward shelves and slopes; expose the existing submerged limestone material on steep faces. All dry shading and water remain inherited.')

def main(N,s,mode,out,oldstudy):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);content=N.ROOT/'unreal/SeaplaneVR/Content';inspect=json.loads((H/'inspection.json').read_text());source=U.load_asset(inspect['parent']);source_mi=U.load_asset(inspect['material']);sun_state=__import__('runpy').run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state']
    def bindings():V.C.equal(sun_state(U,s['sun_component']),s['sun_before'],'Corrected caustic light preserved')
    def saved_assets():
        rows={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).glob('*.uasset')};assert len(rows)==2;return rows
    def graph_check(parent,proof):
        sig,g=W.graph_proof(N,parent);expected=json.loads(json.dumps(proof['original']).replace(source.get_path_name(),parent.get_path_name()));n=next(x for x in expected['nodes'] if x['node'].endswith(':MaterialExpressionCustom_91'));n['properties']['code']=proof['code'];normal=parent.get_path_name()+':MaterialExpressionVertexNormalWS_2';n['input_pin_names'].append('N');n['input_nodes_in_native_order'].append(normal);n['input_source_outputs'].append(dict(node=normal,output='',status='NATIVE_HELPER_RETURN'))
        V.C.equal(g,expected,'Only declared sediment mask code and normal input changed');assert W.graph_proof(N,source)[0]==inspect['signature'];return sig,g
    if mode=='PREPARE':
        assert not s['applied'];assert not U.EditorAssetLibrary.list_assets(DEST,True,False),'Fresh candidate required';c=U.find_object(None,s['component']);assert c and c.get_material(0)==source_mi
        sig,original=W.graph_proof(N,source);assert sig==inspect['signature'];node=next(n for n in original['nodes'] if n['node'].endswith(':MaterialExpressionCustom_91'));oldcode=node['properties']['code'];assert node['input_pin_names']==['P'] and oldcode.count('return area*upper*lower;')==1
        code=oldcode.replace('return area*upper*lower;','return area*upper*lower*smoothstep(0.35,0.80,max(N.z,0.0));');parent=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),PARENT);assert parent
        nodes={n.get_name():n for n in E.get_material_expressions(parent)};mask=nodes['MaterialExpressionCustom_91'];normal=nodes['MaterialExpressionVertexNormalWS_2'];inputs=list(mask.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('N'));inputs.append(entry);mask.set_editor_property('inputs',inputs);assert E.connect_material_expressions(normal,'',mask,'N');mask.set_editor_property('code',code)
        proof=dict(original=original,source_signature=sig,code=code,recipe=RECIPE);new_sig,graph=graph_check(parent,proof);errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
        instance=U.EditorAssetLibrary.duplicate_asset(source_mi.get_path_name(),INSTANCE);assert instance;E.set_material_instance_parent(instance,parent);E.update_material_instance(instance);assert U.EditorAssetLibrary.save_loaded_asset(instance,False)
        proof.update(signature=new_sig,graph=graph,compile_errors=list(errors));N.write(H/'material-proof.json',proof);N.write(H/'native-packages.json',dict(packages=saved_assets(),assigned=False));V.C.equal(observe(),s['before'],'Material preparation leaves world exact');bindings();return dict(result='LAGOON_SHORE1_MATERIAL_PREPARED',signature=new_sig)
    proof=json.loads((H/'material-proof.json').read_text());parent=U.load_asset(PARENT);instance=U.load_asset(INSTANCE);assert instance.get_editor_property('parent')==parent;assert graph_check(parent,proof)[0]==proof['signature'];bindings()
    if mode=='APPLY':
        assert not s['applied'];c=U.find_object(None,s['component']);assert c and c.get_material(0)==source_mi;expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']];row['materials'][0]=instance.get_path_name();row['override_materials']=[instance.get_path_name()];c.modify();c.set_material(0,instance);actual=observe();V.C.equal(actual,expected,'Only terrain rock override changes');s.update(after=actual,applied=True);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));bindings();return dict(result='LAGOON_SHORE1_ROCK_OVERRIDE_APPLIED',all_other_observed_fields_exact=True)
    if mode=='SAVE':
        assert s['applied'];review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision' and review['material_signature']==proof['signature'];assert not U.EditorAssetLibrary.does_asset_exist(STUDY);V.C.equal(observe(),s['after'],'Reviewed world before save');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
        world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();assert U.EditorLoadingAndSavingUtils.save_map(world,STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY);actual=observe();normalized=json.loads(json.dumps(actual).replace(STUDY,oldstudy['map']).replace('.L_Island02LagoonShore01:', '.L_Island02LagoonWater01:'));V.C.equal(normalized,s['after'],'Saved reopened shore map exact');new_sun=s['sun_component'].replace(oldstudy['map'],STUDY).replace('.L_Island02LagoonWater01:', '.L_Island02LagoonShore01:');V.C.equal(sun_state(U,new_sun),s['sun_before'],'Saved corrected caustics exact')
        packages=saved_assets();key=STUDY[6:]+'.umap';packages[key]=N.sha(content/key);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));N.write(H/'native-packages.json',dict(packages=packages,assigned=True));record=dict(result='LAGOON_SHORE1_WORKING_MAP_SAVED_REOPENED',map=STUDY,map_sha256=packages[key],source_sha256=oldstudy['source_sha256'],prior_map=oldstudy['map'],retained_packages=packages,material_signature=proof['signature'],all_saved_world_exact=True,production_promoted=False,whole_goal_accepted=False);N.write(H/'study-manifest.json',record)
        assert U.EditorLoadingAndSavingUtils.load_map(oldstudy['map']);V.C.equal(observe(),s['before'],'Prior map restored after save');s.update(after=s['before'],applied=False);bindings();return record
    if mode in ('REOPEN','RESTORE'):
        target=STUDY if mode=='REOPEN' else oldstudy['map'];old_active=s['active_map'];old_name=old_active.rsplit('/',1)[1];new_name=target.rsplit('/',1)[1]
        if mode=='REOPEN':
            assert not s['applied'];record=json.loads((H/'study-manifest.json').read_text())
            for key,digest in record['retained_packages'].items():assert N.sha(content/key)==digest,key
            expected=json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes()))
        else:expected=s['before']
        assert U.EditorLoadingAndSavingUtils.load_map(target);actual=observe();V.C.equal(actual,expected,'Exact selected saved world');s.update(active_map=target,after=actual,applied=mode=='REOPEN',sun_component=s['sun_component'].replace(old_active,target).replace('.'+old_name+':','.'+new_name+':'));bindings();return dict(result='LAGOON_SHORE1_SAVED_REOPENED' if mode=='REOPEN' else 'LAGOON_SHORE1_BASELINE_RESTORED',map=target)
    raise ValueError(mode)

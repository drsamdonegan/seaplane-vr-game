"""Island-only dry limestone colour trial; geometry and lighting are inherited."""
from pathlib import Path
import json,copy,gzip
H=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/Limestone_V1Trial'
PARENT=DEST+'/M_Limestone01'
INSTANCE=DEST+'/MI_Limestone01'
STUDY=DEST+'/L_Island02Limestone01'
RECIPE=dict(tint=[1.16,1.07,.90,1.0],gain=1.0,dry_fade_cm=[20,600],albedo_ceiling=.85)

def main(N,s,mode,out,oldstudy):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);content=N.ROOT/'unreal/SeaplaneVR/Content'
    source_row=json.loads((H/'inspection.json').read_text())['materials'][0];source=U.load_asset(source_row['parent']);source_mi=U.load_asset(source_row['material'])
    # Never load a component from an inactive map: that retains its world during LoadMap.
    c=U.load_object(None,s['component']) if mode in ('PREPARE','APPLY') else None
    def saved_assets():
        rows={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).glob('*.uasset')}
        assert len(rows)==2,rows
        return rows
    def graph_check(parent,source_sig,original,added):
        sig,graph=W.graph_proof(N,parent);normalized=json.loads(json.dumps(original).replace(source.get_path_name(),parent.get_path_name()));old={n['node']:n for n in normalized['nodes']};new={n['node']:n for n in graph['nodes']}
        assert all(new[k]==v for k,v in old.items()),'Inherited material node changed'
        assert set(new)-set(old)==set(added),'Unexpected added graph nodes'
        assert graph['settings']==normalized['settings']
        assert all(graph['outputs'][k]==v for k,v in normalized['outputs'].items() if k!='MP_BASE_COLOR'),'Unrelated output changed'
        assert W.graph_proof(N,source)[0]==source_sig,'Source graph changed'
        return sig,graph
    if mode=='PREPARE':
        assert not s['applied'];assert not U.EditorAssetLibrary.list_assets(DEST,True,False),'Candidate destination must be empty'
        assert c.get_material(0)==source_mi and source_mi.get_editor_property('parent')==source
        source_sig,original=W.graph_proof(N,source);N.write(out/'source-graph.json',original)
        parent=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),PARENT);assert parent
        base=E.get_material_property_input_node(parent,U.MaterialProperty.MP_BASE_COLOR);assert base.get_name()=='MaterialExpressionLinearInterpolate_12'
        assert str(E.get_material_property_input_node_output_name(parent,U.MaterialProperty.MP_BASE_COLOR))==''
        g=N.module('build_forest_floor_materials').Graph(parent)
        pos=g.node('WorldPosition');tint=g.node('VectorParameter',parameter_name='DryLimestoneTint',default_value=U.LinearColor(*RECIPE['tint']));gain=g.node('ScalarParameter',parameter_name='DryLimestoneGain',default_value=RECIPE['gain'])
        code='float dry=smoothstep(20.0,600.0,P.z); return lerp(C,min(C*Tint.rgb*Gain,0.85),dry);'
        colour=g.custom('Warm mineral colour above the unchanged wet transition',code,dict(C=base,P=pos,Tint=tint,Gain=gain),3);g.out(colour,'BASE_COLOR')
        added=[n.get_path_name() for n in g.nodes];sig,graph=graph_check(parent,source_sig,original,added)
        errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors)
        assert U.EditorAssetLibrary.save_loaded_asset(parent,False),'Candidate parent save failed'
        instance=U.EditorAssetLibrary.duplicate_asset(source_mi.get_path_name(),INSTANCE);assert instance
        E.set_material_instance_parent(instance,parent);E.update_material_instance(instance);assert U.EditorAssetLibrary.save_loaded_asset(instance,False),'Candidate instance save failed'
        graph_check(parent,source_sig,original,added)
        assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        V.C.equal(observe(),s['before'],'Material preparation leaves world exact')
        N.write(H/'material-proof.json',dict(recipe=RECIPE,source_parent=source.get_path_name(),source_instance=source_mi.get_path_name(),source_signature=source_sig,signature=sig,original=original,graph=graph,added_nodes=added,compile_errors=list(errors),scope='Only base colour extended; inherited observable graph nodes, settings and other outputs unchanged. Original graph API does not prove hidden or ambiguous per-edge semantics.'))
        packages=saved_assets();N.write(H/'native-packages.json',dict(packages=packages,assigned=False));return dict(result='LIMESTONE1_MATERIAL_PREPARED',added_nodes=len(added),packages=packages)
    proof=json.loads((H/'material-proof.json').read_text());parent=U.load_asset(PARENT);instance=U.load_asset(INSTANCE);assert instance.get_editor_property('parent')==parent
    assert graph_check(parent,proof['source_signature'],proof['original'],proof['added_nodes'])[0]==proof['signature']
    if mode=='REVISE':
        assert s['applied'] and proof['recipe']['dry_fade_cm']==[20,140]
        assert not (H/'material-proof-r1.json').exists();(H/'material-proof-r1.json').write_bytes((H/'material-proof.json').read_bytes())
        changed=[n for n in E.get_material_expressions(parent) if n.get_path_name() in proof['added_nodes'] and isinstance(n,U.MaterialExpressionCustom)];assert len(changed)==1
        changed[0].set_editor_property('code','float dry=smoothstep(20.0,600.0,P.z); return lerp(C,min(C*Tint.rgb*Gain,0.85),dry);')
        errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
        E.update_material_instance(instance);assert U.EditorAssetLibrary.save_loaded_asset(instance,False)
        sig,graph=graph_check(parent,proof['source_signature'],proof['original'],proof['added_nodes']);proof.update(recipe=RECIPE,signature=sig,graph=graph,compile_errors=list(errors));N.write(H/'material-proof.json',proof)
        N.write(H/'native-packages.json',dict(packages=saved_assets(),assigned=False));V.C.equal(observe(),s['after'],'World exact after material transition correction')
        return dict(result='LIMESTONE1_WET_TRANSITION_WIDENED',dry_fade_cm=RECIPE['dry_fade_cm'],geometry_and_bindings_unchanged=True)
    if mode=='APPLY':
        assert not s['applied'];assert c.get_material(0)==source_mi;expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']];row['materials'][0]=instance.get_path_name();row['override_materials']=[instance.get_path_name()]
        c.modify();c.set_material(0,instance);actual=observe();V.C.equal(actual,expected,'Only terrain rock-slot override changes');s.update(after=actual,applied=True)
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()))
        return dict(result='LIMESTONE1_ROCK_ONLY_APPLIED',actors=len(actual['actors']),mesh_unchanged=True,all_other_observed_fields_exact=True)
    if mode=='SAVE':
        assert s['applied'];review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision' and review['material_signature']==proof['signature']
        assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();V.C.equal(observe(),s['after'],'Reviewed world before save')
        assert not U.EditorAssetLibrary.does_asset_exist(STUDY) and not (content/(STUDY[6:]+'.umap')).exists()
        world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();assert U.EditorLoadingAndSavingUtils.save_map(world,STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY)
        actual=observe();normalized=json.loads(json.dumps(actual).replace(STUDY,oldstudy['map']).replace('.L_Island02Limestone01:', '.L_Island02CliffTopology11:'));V.C.equal(normalized,s['after'],'Saved reopened limestone map exact')
        assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        packages=saved_assets();key=STUDY[6:]+'.umap';packages[key]=N.sha(content/key);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()))
        N.write(H/'native-packages.json',dict(packages=packages,assigned=True));record=dict(result='LIMESTONE1_WORKING_MAP_SAVED_REOPENED',map=STUDY,map_sha256=packages[key],source_sha256=oldstudy['source_sha256'],geometry_map=oldstudy['map'],retained_packages=packages,material_signature=proof['signature'],all_saved_world_exact=True,production_promoted=False,whole_goal_accepted=False)
        N.write(H/'study-manifest.json',record);s.update(saved_map=STUDY,saved_world=actual)
        assert U.EditorLoadingAndSavingUtils.load_map(oldstudy['map']);V.C.equal(observe(),s['before'],'Prior saved map restored after Save As');s.update(after=s['before'],applied=False);return record
    if mode=='REOPEN':
        assert not s['applied'];record=json.loads((H/'study-manifest.json').read_text());assert record['map']==STUDY
        for key,digest in record['retained_packages'].items():assert N.sha(content/key)==digest,key
        s['saved_world']=json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes()))
        assert U.EditorLoadingAndSavingUtils.load_map(STUDY);V.C.equal(observe(),s['saved_world'],'Final reopened map exact');s.update(active_map=STUDY,after=s['saved_world'],applied=True)
        return dict(result='LIMESTONE1_REOPENED_FOR_VISUAL_REVIEW',map=STUDY)
    if mode=='RESTORE':
        assert U.EditorLoadingAndSavingUtils.load_map(oldstudy['map']);V.C.equal(observe(),s['before'],'Original topology11 restored');s.update(active_map=oldstudy['map'],after=s['before'],applied=False);return dict(result='LIMESTONE1_BASELINE_RESTORED')
    raise ValueError(mode)

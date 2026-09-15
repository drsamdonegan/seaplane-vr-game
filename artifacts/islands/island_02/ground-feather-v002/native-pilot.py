"""Preview the V24 shoulders with their current ground boundary; serial Unreal MCP."""
from pathlib import Path
import json, os, runpy, traceback

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
FOLDER=ROOT/'artifacts/islands/island_02/ground-feather-v002'
DEST='/Game/SeaplaneVR/Islands/Island02/GroundFeather_V2'
OLD_MI='/Game/SeaplaneVR/Islands/Island02/Surface_V7/MI_Island02_RockyRidge'
STATE='_island02_boundary_v2'

def main(N,mode,run_id):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native')
    rim=runpy.run_path(str(FOLDER.parent/'rim-v024/native-pilot.py'))
    if mode in ('APPLY','CHECK','VIEW_CLOSE','VIEW_DETAIL','VIEW_AERIAL','RESTORE'):
        result=rim['main'](N,mode,run_id)
        if mode=='RESTORE':setattr(U,STATE,None)
        return result
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    result=dict(result='FAIL',mode=mode,pid=os.getpid(),author_sha256=N.sha(Path(__file__)))
    try:
        assert N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==rim['EXPECTED_MAP']
        source=json.loads((FOLDER/'manifest.json').read_text())
        assert source['result']=='OUTCROP_BOUNDARY_SOURCE_PASS' and source['packed_image_reopen_verified']
        for path,digest in [(source['source'],source['source_sha256']),(FOLDER/'GroundBoundaryDistance.png',source['texture_sha256']), (source['terrain_source'],source['terrain_sha256'])]:
            assert N.sha(Path(path))==digest
        V=N.module('make_navigation_scene')
        def observe():return N.module('assign_production_cockpit').observe(U,V)
        if mode=='INSPECT':
            N.clean_world();mi=U.load_asset(OLD_MI);parent=mi.get_editor_property('parent')
            signature,graph=W.graph_proof(N,parent)
            samples=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture') and 'T_GroundBoundaryDistance' in n.get_editor_property('texture').get_path_name()]
            assert len(samples)==1
            actors=[]
            for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if a.get_actor_label().startswith('Island02_SM_Island02_') and isinstance(a,U.StaticMeshActor):
                    c=a.static_mesh_component
                    if c.get_material(2) and c.get_material(2).get_path_name()==mi.get_path_name():
                        actors.append(dict(actor=a.get_actor_label(),component=c.get_path_name(),material=mi.get_path_name()))
            assert len(actors)==17
            N.write(out/'source-graph.json',graph);N.write(out/'ground-bindings.json',actors)
            proof=dict(pid=os.getpid(),parent=parent.get_path_name(),signature=signature,texture=samples[0].get_editor_property('texture').get_path_name(),node=samples[0].get_name(),actors=actors)
            setattr(U,STATE,proof);result.update(proof,result='BOUNDARY_INSPECTED')
        elif mode=='PREPARE':
            N.clean_world();state=getattr(U,STATE,None);assert state and state['pid']==os.getpid()
            mi=U.load_asset(OLD_MI);origin=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,origin)
            assert signature==state['signature']
            paths=[DEST+'/'+n for n in ('T_GroundBoundaryDistance','M_RockyRidge','MI_RockyRidge')]
            assert not any(U.EditorAssetLibrary.does_asset_exist(p) for p in paths)
            packages=N.packages();world_before=observe()
            task=U.AssetImportTask();task.filename=str(FOLDER/'GroundBoundaryDistance.png');task.destination_path=DEST;task.destination_name='T_GroundBoundaryDistance'
            task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1
            texture=U.load_asset(task.imported_object_paths[0]);texture.set_editor_property('srgb',False)
            texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE)
            texture.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
            texture.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);texture.set_editor_property('address_y',U.TextureAddress.TA_CLAMP)
            texture.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
            assert [texture.blueprint_get_size_x(),texture.blueprint_get_size_y()]==[1024,1024]
            assert U.EditorAssetLibrary.save_loaded_asset(texture,False)
            parent=U.EditorAssetLibrary.duplicate_asset(origin.get_path_name(),paths[1])
            node=next(n for n in E.get_material_expressions(parent) if n.get_name()==state['node'])
            assert node.get_editor_property('texture').get_path_name()==state['texture']
            node.set_editor_property('texture',texture)
            candidate_signature,candidate=W.graph_proof(N,parent)
            expected=json.loads(json.dumps(graph).replace(origin.get_path_name(),parent.get_path_name()).replace(state['texture'],texture.get_path_name()))
            V.C.equal(candidate,expected,'Only one texture reference changes in copied ground graph')
            errors=E.recompile_material(parent);assert errors is not None and not list(errors),errors
            assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
            instance=U.EditorAssetLibrary.duplicate_asset(mi.get_path_name(),paths[2]);E.set_material_instance_parent(instance,parent);E.update_material_instance(instance)
            assert U.EditorAssetLibrary.save_loaded_asset(instance,False)
            assert W.graph_proof(N,origin)[0]==signature
            N.clean_world();V.C.equal(observe(),world_before,'Unassigned texture preparation preserves world')
            after=N.packages();assert all(after[k]==v for k,v in packages.items());added=sorted(set(after)-set(packages))
            assert len(added)==3 and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
            N.write(out/'source-graph.json',graph);N.write(out/'candidate-graph.json',candidate)
            state.update(candidate=instance.get_path_name(),candidate_signature=candidate_signature)
            result.update(result='BOUNDARY_PREPARED_UNBOUND',candidate=state['candidate'],signature=candidate_signature,compile_errors=list(errors),packages={k:after[k] for k in added},source_sha256=source['source_sha256'])
        elif mode=='BIND':
            state=getattr(U,STATE,None);trial=getattr(U,rim['STATE'],None)
            assert state and trial and state['pid']==trial['pid']==os.getpid() and not state.get('bound')
            assert N.packages()==trial['packages'];V.C.equal(observe(),trial['after'],'Inspected geometry trial before material binding')
            checked=json.loads((out.parent/'aaa03-boundary2-geometry-check-1/result.json').read_text())
            assert checked['pid']==os.getpid() and checked['result']=='RIM_APPLIED_UNSAVED'
            state['geometry_after']=trial['after'];candidate=U.load_asset(state['candidate'])
            with U.ScopedEditorTransaction('Preview actual outcrop soil boundaries'):
                for row in state['actors']:
                    c=U.load_object(None,row['component']);assert c.get_material(2).get_path_name()==row['material'];c.set_material(2,candidate)
            trial['after']=observe();state['bound']=True
            normalized=json.loads(json.dumps(trial['after']).replace(candidate.get_path_name(),U.load_asset(OLD_MI).get_path_name()))
            V.C.equal(normalized,state['geometry_after'],'Only17 declared ground material bindings change')
            assert N.packages()==trial['packages']
            result.update(result='BOUNDARY_PREVIEW_BOUND_UNSAVED',ground_slots=len(state['actors']),restore_required=True)
        else:
            raise ValueError(mode)
        N.write(out/'result.json',result);return json.dumps(result)
    except Exception:
        result['error']=traceback.format_exc();N.write(out/'result.json',result);raise

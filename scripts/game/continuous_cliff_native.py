"""Serial, reversible native comparison of the broad sedimentary wall."""
from pathlib import Path
import copy,gzip,json,os,re,traceback
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
B=module('_bedding_shared','cliff_structure_native.py');A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/continuous_cliff_native.json'
REV=json.loads(PROFILE.read_text()).get('revision',1)
DEST='/Game/SeaplaneVR/Environment/ContinuousCliff_V'+str(REV)
NAME=json.loads(PROFILE.read_text()).get('name','SM_ContinuousCliff_02B');PATH=DEST+'/'+NAME;TAG='continuous-cliff:'+str(REV)
BASE=ROOT/json.loads(PROFILE.read_text()).get('baseline','gates/mcp/lagoon-compact-fresh-audit-4')
SOURCE=ROOT/json.loads(PROFILE.read_text()).get('source_directory','artifacts/environment/continuous-cliff-v'+str(REV)+'/native-export')
IDS=json.loads(PROFILE.read_text()).get('original_ids',[127,128,129,130,227])
def originals():
    actors=N.actors(U)[0]
    return [actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in IDS]
def bound_originals(p):
    return [U.load_object(None,path) for path in p['original_materials']] if p.get('original_materials') else originals()

def collision_operation(mode,p,r,out):
    file='beach_cliff_collision.py' if p.get('shared_aircraft_volume') else ('eastern_cliff_collision.py' if p.get('existing_collision_roles') else 'jointed_cliff_collision.py')
    module('_current_cliff_collision',file).operation(__import__('types').SimpleNamespace(S=S,N=N,F=F,ROOT=ROOT,SOURCE=SOURCE,NAME=NAME,owned=owned,module=module),mode,p,r,out)

def owned(p=None):
    p=p if p is not None else S.read(PROFILE)
    if p.get('replacement_actor'):
        return [U.load_object(None,p['replacement_actor'])] if p['stage'] in ['PREVIEW','SAVED'] else []
    return [a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if TAG in [str(t) for t in a.tags]]
def verify(p,baseline):
    if p.get('parts'):
        return module('_connected_cliff_verify','connected_cliff_native.py').verify(__import__('types').SimpleNamespace(S=S,N=N,O=O),p,baseline)
    observed=O.observe(U,N);normal=copy.deepcopy(observed);actors=owned(p)
    S.require(len(actors)==int(p['stage'] in ['PREVIEW','SAVED']),'Declared preview ownership')
    if actors:
        a=actors[0];c=a.static_mesh_component
        S.require(max(abs(x-y) for x,y in zip([a.get_actor_location().x,a.get_actor_location().y,a.get_actor_location().z],[0,-5700,0]))<.001 and max(abs(x-y) for x,y in zip([a.get_actor_scale3d().x,a.get_actor_scale3d().y,a.get_actor_scale3d().z],[.7,.7,1]))<.001,'Compact scene transform')
        S.require(c.static_mesh.get_path_name()==PATH+'.'+NAME and c.get_collision_enabled()==(U.CollisionEnabled.QUERY_AND_PHYSICS if p.get('collision_ready') and not p.get('existing_collision_roles') else U.CollisionEnabled.NO_COLLISION),'Declared comparison collision')
        expected=DEST+'/MI_Continuous' if p.get('material_preview') else p.get('material','/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/MI_CliffFront')
        slots=p.get('material_slots',[expected]*c.get_num_materials())
        S.require(len(slots)==c.get_num_materials() and all(c.get_material(i).get_path_name()==m+'.'+m.rsplit('/',1)[1] for i,m in enumerate(slots)),'Declared preview surface sections')
        if p.get('replacement_actor'):
            row=normal['actors'][a.get_path_name()]['components'][c.get_path_name()]
            old=baseline['actors'][a.get_path_name()]['components'][c.get_path_name()]
            for key in ['mesh','collision_enabled','collision_profile','collision_responses']:
                row[key]=copy.deepcopy(old[key])
            if p.get('material_slots'):
                for key in ['materials','override_materials']:row[key]=copy.deepcopy(old[key])
            if p.get('replacement_tag'):
                S.require([str(t) for t in a.tags]==[TAG],'Current geometry provenance tag')
                normal['actors'][a.get_path_name()]['tags']=copy.deepcopy(baseline['actors'][a.get_path_name()]['tags'])
        else:normal['actors'].pop(a.get_path_name())
    if actors and p.get('replace_original_sectors'):
        for c in originals():
            ap=c.get_owner().get_path_name();path=c.get_path_name();row=normal['actors'][ap]['components'][path]
            S.require(not row['visible'] and row['hidden_in_game'] and not row['cast_shadow'] and not row['render_in_main_pass'],'Replaced original sectors hidden')
            for k in ['visible','hidden_in_game','cast_shadow','render_in_main_pass','observable_render_eligible']:
                row[k]=copy.deepcopy(baseline['actors'][ap]['components'][path][k])
    if actors and p.get('existing_collision_roles') and p.get('collision_ready'):
        for path in p['original_collision_meshes']:
            c=U.load_object(None,path);ap=c.get_owner().get_path_name();row=normal['actors'][ap]['components'][path]
            S.require(row['mesh']==p.get('collision_mesh_paths',{}).get(path,PATH+'.'+NAME),'Declared replacement collision mesh')
            S.require(not row['visible'] and row['hidden_in_game'] and not row['override_materials'],'Hidden collider retains no material overrides')
            S.require(row['materials']==[c.static_mesh.get_material(i).get_path_name() for i in range(c.get_num_materials())],'Only mesh-derived collider material defaults')
            row['mesh']=copy.deepcopy(baseline['actors'][ap]['components'][path]['mesh'])
            row['materials']=copy.deepcopy(baseline['actors'][ap]['components'][path]['materials'])
    if p.get('original_materials'):
        for c in bound_originals(p):
            row=normal['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
            expected=p['material']+'.'+p['material'].rsplit('/',1)[1]
            S.require(all(m==expected for m in row['materials']),'Declared continuous wall material')
            old=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
            for k in ['materials','override_materials']:row[k]=copy.deepcopy(old[k])
    if actors and p.get('backing_repair_bound'):
        for path,mesh in p['backing_repair_meshes'].items():
            c=U.load_object(None,path);ap=c.get_owner().get_path_name();row=normal['actors'][ap]['components'][path];old=baseline['actors'][ap]['components'][path]
            S.require(row['mesh']==mesh and not row['visible'] and row['hidden_in_game'] and not row['override_materials'],'Declared hidden contact repair')
            S.require(row['materials']==[c.static_mesh.get_material(i).get_path_name() for i in range(c.get_num_materials())],'Only mesh-derived contact materials')
            for key in ['mesh','materials']:row[key]=copy.deepcopy(old[key])
    if actors and p.get('trees_bound'):
        for tree in p['tree_adjustments']:
            cp=tree['component'];ap=cp.rsplit('.',1)[0];row=normal['actors'][ap]['components'][cp];old=baseline['actors'][ap]['components'][cp]
            S.require(observed['actors'][ap]['components'][cp]['instance_transforms_sha256']==N.C.digest(observed['actors'][ap]['components'][cp]['instance_local_transforms']),'Current tree transform digest')
            expected=old['instance_local_transforms'][tree['index']].copy()
            for axis,delta in enumerate(tree['native_displacement_cm']):expected[axis]+=delta
            S.require(max(abs(a-b) for a,b in zip(row['instance_local_transforms'][tree['index']],expected))<.02,'Declared grounded tree transform')
            row['instance_local_transforms'][tree['index']]=copy.deepcopy(old['instance_local_transforms'][tree['index']]);row['instance_transforms_sha256']=old['instance_transforms_sha256']
    S.compare_world(normal,baseline,N.C)
    return observed
def main(mode,run_id):
    if mode in ['CONTACT_INSPECT','TREE_SUPPORT']:
        p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh contact evidence');out.mkdir(parents=True)
        baseline=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));before=verify(p,baseline);packages=A.packages();dirty=O.dirty_package_names(U)
        r=dict(result='FAIL',pid=os.getpid())
        try:
            file='inspect_full_pier_tree_support.py' if mode=='TREE_SUPPORT' else 'inspect_pier_cliff_contact.py'
            module('_pier_cliff_contacts',file).main(__import__('types').SimpleNamespace(S=S,ROOT=ROOT),p,r,out)
            S.compare_world(verify(p,baseline),before,N.C);S.require(A.packages()==packages and O.dirty_package_names(U)==dirty,'Read-only contact inspection')
            r['result']='PIER_CLIFF_CONTACT_INSPECTION_PASS'
        except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
        F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Contact inspection'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
    if S.read(PROFILE).get('parts'):
        return module('_connected_cliff_native','connected_cliff_native.py').main(__import__('types').SimpleNamespace(A=A,S=S,N=N,O=O,F=F,B=B,ROOT=ROOT,PROFILE=PROFILE,DEST=DEST,REV=REV,module=module),mode,run_id)
    S.require(mode in ['IDENTIFY','INSPECT','IMPORT','READ','PREVIEW','CHECK','TREE_BIND','COLLISION_INSPECT','COLLISION_BIND','COLLISION_READ','COLLISION_CHECK','SAVE','AUDIT','COST_BEACH','COST_CLOSE','MATERIAL_BUILD','MATERIAL_PREVIEW','BASELINE_SURFACE','BEDDED_BUILD','BEDDED_PREVIEW','BEDDED_REFINE_BUILD','BEDDED_REFINE_PREVIEW','BEDDED_ALL_PREVIEW','BEDDED_PLANAR_BUILD','BEDDED_PLANAR_PREVIEW','HIDE_SHAPE','SHOW_SHAPE','PUBLISH_MATERIAL','PURGE_REJECTED','RESTORE','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Bounded operation')
    evidence=Path(S.read(PROFILE).get('native_evidence_storage_root',ROOT/'gates/mcp'))
    S.require(evidence.is_absolute(),'Absolute native evidence storage root')
    out=evidence/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,collision_accepted=False)
    try:
        p=S.read(PROFILE);baseline=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));pins=S.read(ROOT/p.get('protected_receipt','gates/mcp/lagoon-compact-fresh-audit-4/result.json'))['packages']
        if p['stage']=='SAVED':pins=p['saved_packages']
        if mode=='PURGE_REJECTED':pins=S.read(BASE/'result.json')['packages']
        packages=A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'Saved compact baseline unchanged')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Owned preview dirt only')
        F.world_file(out/'world-before.json.gz',verify(p,baseline))
        if mode=='IDENTIFY':
            S.require(p['stage']=='SAVED','Identify against a clean saved cliff checkpoint')
            module('_adjoining_cliff_inspection','inspect_adjoining_cliff.py').inspect(S,N,r,out)
            level.editor_set_game_view(True)
            r['editor_game_view']=True
            F.world_file(out/'world-after.json.gz',verify(p,baseline))
            S.require(A.packages()==packages and not O.dirty_package_names(U),'Read-only cliff inspection')
            r.update(result='ADJOINING_CLIFF_INSPECTION_PASS',packages=packages,dirty=[])
            F.write(out/'result.json',r)
            return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
        if mode in ['COST_BEACH','COST_CLOSE']:
            S.require(REV in [7,8,10,15,16,19,20,21,22,25,26,28,30,32,33,34,35,36,38,41,42,43,44] and p.get('visual_selected'),'Reviewed jointed face required')
            return module('_jointed_cost','jointed_cliff_cost.py').main(mode[5:].lower(),run_id,p,baseline,out)
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);manifest=S.read(SOURCE/'manifest.json')
        if mode.startswith('COLLISION_'):
            S.require(REV in [7,8,10,15,16,19,20,21,22,25,26,28,30,32,33,34,35,36,38,41,42,43,44],'Reviewed jointed face only')
            collision_operation(mode,p,r,out)
        elif mode=='TREE_BIND':
            S.require(p['stage']=='PREVIEW' and p.get('tree_adjustments') and not p.get('trees_bound'),'Inspected tree contacts only')
            module('_full_cliff_tree_binding','connected_cliff_native.py').tree_binding(__import__('types').SimpleNamespace(S=S),p,baseline)
            p['trees_bound']=True
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_selected') and p.get('collision_verified') and p.get('cost_verified') and p.get('motion_reviewed'),'Review, collision, cost and motion required')
            if p.get('trees_bound'):module('_full_pier_tree_save','inspect_full_pier_tree_support.py').main(__import__('types').SimpleNamespace(S=S,ROOT=ROOT),p,r,out)
            S.require(level.save_current_level(),'Save integrated face map');p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages());pins=p['saved_packages']
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid() and not O.dirty_package_names(U),'Fresh saved face required')
            level.editor_set_game_view(True)
            collision_operation('COLLISION_CHECK',p,r,out)
            if p.get('trees_bound'):module('_full_pier_tree_audit','inspect_full_pier_tree_support.py').main(__import__('types').SimpleNamespace(S=S,ROOT=ROOT),p,r,out)
            U.log('JOINTED_CLIFF_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('JOINTED_CLIFF_BUILD_VALIDITY_END '+run_id)
        elif mode=='INSPECT':
            S.require(p['stage']=='DEFINED' and not U.EditorAssetLibrary.does_asset_exist(PATH),'New destination')
            r['originals']=[dict(actor=c.get_owner().get_actor_label(),mesh=c.static_mesh.get_path_name(),facts=B.C.facts(c.static_mesh)) for c in originals()]
            if p.get('replacement_actor'):
                a=U.load_object(None,p['replacement_actor']);S.require(a is not None,'Current replacement actor exists')
                r['replacement_baseline']=dict(actor=a.get_path_name(),mesh=a.static_mesh_component.static_mesh.get_path_name(),facts=B.C.facts(a.static_mesh_component.static_mesh))
            p['stage']='INSPECTED';level.editor_set_game_view(True)
        elif mode=='IMPORT':
            S.require(p['stage']=='INSPECTED','Inspect first')
            file=SOURCE/(NAME+'.fbx');S.require(S.sha(file)==manifest['fbx_sha256'],'Frozen source')
            I=module('_bedding_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();options,_=I.pipeline(file)
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name=NAME;task.automated=True;task.save=False;task.replace_existing=False;task.options=options
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require([str(x) for x in task.imported_object_paths]==[PATH+'.'+NAME],'One intended import')
            mesh=U.load_asset(PATH);mat=U.load_asset(p.get('material','/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/MI_CliffFront'))
            slots=p.get('material_slots')
            if slots:S.require(len(slots)==len(mesh.get_editor_property('static_materials')),'Declared source material sections')
            for i in range(len(mesh.get_editor_property('static_materials'))):mesh.set_material(i,U.load_asset(slots[i]) if slots else mat)
            settings=sub.get_lod_build_settings(mesh,0)
            for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():settings.set_editor_property(k,v)
            sub.set_lod_build_settings(mesh,0,settings)
            for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,i)
            r['facts']=B.C.facts(mesh);S.require(r['facts']['triangles']==[manifest['triangles']],'Source triangle count')
            S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit unbound mesh save')
            p['stage']='IMPORTED'
        elif mode=='READ':
            S.require(p['stage'] in ['IMPORTED','PREVIEW','SAVED'],'Read imported or verified scene candidate')
            mesh=U.load_asset(PATH);L=module('_bedding_read','cliff_lightmap_lods_native.py')
            read_out=out
            if p.get('readback_storage_root'):
                storage=Path(p['readback_storage_root']);S.require(storage.is_absolute(),'Absolute readback storage root')
                read_out=storage/run_id;S.require(not read_out.exists(),'Preserve external readback evidence');read_out.mkdir(parents=True)
            r['readback']=L.read_lod(mesh,0,read_out,S,F,sub.get_num_uv_channels(mesh,0));r['readback']['uv_channels']=sub.get_num_uv_channels(mesh,0)
            if read_out!=out:r['readback']['directory']=str(read_out)
            p['readback']=str(out.relative_to(ROOT) if out.is_relative_to(ROOT) else out)
        elif mode=='CHECK' and p.get('material_slots'):
            mesh=U.load_asset(PATH);counts=S.read(SOURCE.parent/'manifest.json')['material_sections'];r['sections']=[]
            S.require(mesh.get_num_sections(0)==len(counts)==2,'Two depth-based material sections')
            for section in range(2):
                vertices,indices,normals,uvs,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
                slot=sub.get_lod_material_slot(mesh,0,section);S.require(slot==section and len(indices)//3==counts[section],'Exact imported section assignment')
                minimums=[min(vertices[indices[i+j]].z for j in range(3)) for i in range(0,len(indices),3)]
                S.require(all(z>=-250.001 for z in minimums) if slot==0 else all(z < -250 for z in minimums),'Sediment shader only on triangles crossing its active depth')
                r['sections'].append(dict(slot=slot,triangles=len(minimums),minimum_z_cm=min(minimums),maximum_triangle_minimum_z_cm=max(minimums),material=mesh.get_material(slot).get_path_name()))
        elif mode=='PREVIEW':
            S.require(p['stage']=='IMPORTED' and p.get('transport_verified'),'Verified transport required')
            if p.get('replacement_actor'):
                a=U.load_object(None,p['replacement_actor']);S.require(a is not None,'Inspected existing cliff actor');a.modify()
                if p.get('replacement_tag'):a.tags=[U.Name(TAG)]
            else:
                a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-5700,0),U.Rotator(),False)
                a.set_actor_scale3d(U.Vector(.7,.7,1));a.set_actor_label(NAME);a.tags=[U.Name(TAG)]
            c=a.static_mesh_component
            if p.get('replacement_actor') and p.get('material_slots'):c.set_editor_property('override_materials',[])
            c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(U.load_asset(PATH));c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('NoCollision'),True);B.visibility(c,True)
            if p.get('replace_original_sectors'):
                for original in originals():original.modify();B.visibility(original,False)
            p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='BASELINE_SURFACE':
            S.require(p['stage']=='PREVIEW','Active reviewed shape')
            p['material']='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/MI_CliffFront'
            owned()[0].static_mesh_component.set_material(0,U.load_asset(p['material']))
            p['material_preview']=False
        elif mode=='BEDDED_BUILD':
            S.require(p['stage']=='PREVIEW' and not p.get('bedded_built'),'Reviewed geometry first')
            r['bedding']=module('_continuous_bedded','build_continuous_bedded_material.py').main(DEST,S,F);p['bedded_built']=True
        elif mode=='BEDDED_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('bedded_built'),'Compiled bedding material')
            p['material']=DEST+'/MI_Bedded';p['material_preview']=False
            owned()[0].static_mesh_component.set_material(0,U.load_asset(p['material']))
        elif mode=='BEDDED_REFINE_BUILD':
            S.require(p['stage']=='PREVIEW' and not p.get('bedded_refined'),'Existing reviewed bedding')
            r['bedding']=module('_continuous_bedded','build_continuous_bedded_material.py').main(DEST,S,F,2);p['bedded_refined']=True
        elif mode=='BEDDED_REFINE_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('bedded_refined') and not p.get('original_materials'),'Refined wall comparison')
            p['original_materials']={c.get_path_name():[m.get_path_name() if m else None for m in c.get_editor_property('override_materials')] for c in originals()}
            p['material']=DEST+'/MI_Bedded2';p['material_preview']=False
            for c in [owned()[0].static_mesh_component]+originals():
                c.modify()
                for i in range(c.get_num_materials()):c.set_material(i,U.load_asset(p['material']))
        elif mode=='BEDDED_ALL_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('original_materials') and p['material']==DEST+'/MI_Bedded2','Reviewed bounded wall material')
            targets=S.read(ROOT/'scripts/game/cliff_material_finish.json')['targets']
            S.require(len(targets)==128,'Current cliff and cave set')
            for target in targets:
                c=U.load_object(None,target['component']);S.require(c is not None,'Inspected cliff component')
                old=baseline['actors'][target['actor']]['components'][target['component']]
                S.require(all(m=='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/MI_CliffFront.MI_CliffFront' for m in old['materials']),'Original selected limestone')
            for target in targets:
                c=U.load_object(None,target['component']);c.modify()
                p['original_materials'][c.get_path_name()]=baseline['actors'][target['actor']]['components'][target['component']]['override_materials']
                for i in range(c.get_num_materials()):c.set_material(i,U.load_asset(p['material']))
            p['all_cliff_material_preview']=True
        elif mode=='BEDDED_PLANAR_BUILD':
            S.require(p['stage']=='PREVIEW' and p.get('all_cliff_material_preview'),'Whole-scene projection inspection')
            r['bedding']=module('_continuous_bedded','build_continuous_bedded_material.py').main(DEST,S,F,3);p['bedded_planar_built']=True
        elif mode=='BEDDED_PLANAR_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('bedded_planar_built'),'Compiled wall-facing projection')
            p['material']=DEST+'/MI_Bedded3';p['material_preview']=False
            for c in [owned()[0].static_mesh_component]+bound_originals(p):
                c.modify()
                for i in range(c.get_num_materials()):c.set_material(i,U.load_asset(p['material']))
        elif mode in ['HIDE_SHAPE','SHOW_SHAPE']:
            S.require(p['stage']=='PREVIEW','Active shape comparison')
            B.visibility(owned()[0].static_mesh_component,mode=='SHOW_SHAPE');p['shape_hidden']=mode=='HIDE_SHAPE'
        elif mode=='PUBLISH_MATERIAL':
            S.require(p['stage']=='PREVIEW' and p.get('shape_hidden') and p['material']==DEST+'/MI_Bedded3','Reviewed material-only candidate')
            dest='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V7'
            S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/M_CliffFront') and not U.EditorAssetLibrary.does_asset_exist(dest+'/MI_CliffFront'),'Fresh production material')
            mat=U.EditorAssetLibrary.duplicate_asset(DEST+'/M_Bedded3',dest+'/M_CliffFront');S.require(mat,'Copy reviewed graph')
            errors=U.MaterialEditingLibrary.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile production graph')
            S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save production graph')
            mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_CliffFront',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());U.MaterialEditingLibrary.set_material_instance_parent(mi,mat);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save production instance')
            p['production_packages']={k:v for k,v in A.packages().items() if k.startswith('SeaplaneVR/Environment/CliffMaterialFinish_V7/')}
            S.require(len(p['production_packages'])==2,'Two production material packages');r['production_packages']=p['production_packages']
        elif mode=='MATERIAL_BUILD':
            S.require(p['stage']=='PREVIEW' and not p.get('material_built'),'Inspect current geometry preview')
            r['material']=module('_continuous_surface','build_continuous_cliff_material.py').main(DEST,S,F);p['material_built']=True
        elif mode=='MATERIAL_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('material_built') and not p.get('material_preview'),'Prepared surface')
            owned()[0].static_mesh_component.set_material(0,U.load_asset(DEST+'/MI_Continuous'));p['material_preview']=True
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Only owned unsaved preview')
            if p.get('replacement_actor'):
                S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Reload saved geometry before preview replacement')
            else:
                for a in owned():S.require(U.get_editor_subsystem(U.EditorActorSubsystem).destroy_actor(a),'Remove owned preview')
            if p.get('original_materials'):
                for c in bound_originals(p):c.set_editor_property('override_materials',[U.load_asset(m) if m else None for m in p['original_materials'][c.get_path_name()]])
                p.pop('original_materials')
            if p.get('replace_original_sectors'):
                for c in originals():
                    old=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
                    c.set_visibility(old['visible']);c.set_hidden_in_game(old['hidden_in_game']);c.set_cast_shadow(old['cast_shadow']);c.set_editor_property('render_in_main_pass',old['render_in_main_pass'])
            if p.get('existing_collision_roles') and p.get('collision_ready'):
                for path,mesh in p['original_collision_meshes'].items():U.load_object(None,path).set_static_mesh(U.load_asset(mesh))
                p.pop('collision_ready',None);p.pop('collision_verified',None)
            p['stage']='RESTORED';p.pop('backing_repair_bound',None);verify(p,baseline)
            S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Reload saved compact scene')
            S.require(not O.dirty_package_names(U),'Clean restored scene')
        elif mode=='PURGE_REJECTED':
            S.require(p['stage']=='RESTORED' and not owned() and not O.dirty_package_names(U),'Restored production map required')
            archive=S.read(ROOT/p.get('rollback_receipt','gates/cliff-continuous/rejected-native-assets.json'))
            S.require(S.sha(ROOT/archive['archive'])==archive['sha256'],'Verified rollback archive')
            declared={'/Game/'+name[:-7] for name in archive['packages']}
            for name,sha in archive['packages'].items():S.require(packages.get(name)==sha,'Unchanged rejected asset '+name)
            r['references']={}
            for asset in sorted(declared):
                refs=[str(x).split('.')[0] for x in U.EditorAssetLibrary.find_package_referencers_for_asset(asset,True)]
                S.require(set(refs)<=declared,'External dependency on rejected asset '+asset+': '+str(refs));r['references'][asset]=refs
            # Delete dependents before their material instance and parent.
            order=sorted(declared,key=lambda x:(0 if '/SM_' in x else 1 if '/MI_' in x else 2,x))
            for asset in order:S.require(U.EditorAssetLibrary.delete_asset(asset),'Delete archived rejected asset '+asset)
            S.require(A.packages()==dict(pins,**p.get('production_packages',{})) and not O.dirty_package_names(U),'Exact original packages plus reviewed production material')
            receipt=BASE/'result.json'
            p.update(stage='PURGED',all_cliff_material_preview=False,protected_receipt=str(receipt.relative_to(ROOT) if receipt.is_relative_to(ROOT) else receipt),verdict='Continuous section rejected; protected saved scene and packages restored.')
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Clean editor required')
        F.world_file(out/'world-after.json.gz',verify(p,baseline))
        packages=A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'All original packages preserved')
        r.update(result='CONTINUOUS_CLIFF_'+mode+'_PASS',stage=p['stage'],packages=A.packages(),dirty=O.dirty_package_names(U));F.write(PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Operation failed'))
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))

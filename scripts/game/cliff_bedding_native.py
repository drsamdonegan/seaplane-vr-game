"""Serial, reversible native comparison of the broad sedimentary wall."""
from pathlib import Path
import copy,gzip,json,os,re,traceback
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
B=module('_bedding_shared','cliff_structure_native.py');A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/cliff_bedding_native.json'
REV=json.loads(PROFILE.read_text()).get('revision',1)
DEST='/Game/SeaplaneVR/Environment/CliffBedding_V'+str(REV)
NAME='SM_CliffBedding_02B';PATH=DEST+'/'+NAME;TAG='cliff-bedding:'+str(REV)
BASE=ROOT/'gates/mcp/lagoon-compact-fresh-audit-4'
SOURCE=ROOT/('artifacts/environment/cliff-bedding-v'+str(REV)+'/native-export')
IDS=[127,128,129,130,227]
def originals():
    actors=N.actors(U)[0]
    return [actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in IDS]
def owned():return [a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if TAG in [str(t) for t in a.tags]]
def verify(p,baseline):
    observed=O.observe(U,N);normal=copy.deepcopy(observed);actors=owned()
    S.require(len(actors)==int(p['stage']=='PREVIEW'),'Declared preview ownership')
    if actors:
        a=actors[0];c=a.static_mesh_component
        S.require(max(abs(x-y) for x,y in zip([a.get_actor_location().x,a.get_actor_location().y,a.get_actor_location().z],[0,-5700,0]))<.001 and max(abs(x-y) for x,y in zip([a.get_actor_scale3d().x,a.get_actor_scale3d().y,a.get_actor_scale3d().z],[.7,.7,1]))<.001,'Compact scene transform')
        S.require(c.static_mesh.get_path_name()==PATH+'.'+NAME and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Render-only comparison')
        expected=DEST+'/MI_Bedding' if p.get('material_preview') else p.get('material','/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/MI_CliffFront')
        S.require(all(c.get_material(i).get_path_name()==expected+'.'+expected.rsplit('/',1)[1] for i in range(c.get_num_materials())),'Declared preview surface')
        normal['actors'].pop(a.get_path_name())
        for c in originals():
            row=normal['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
            S.require(not row['visible'] and row['hidden_in_game'] and not row['cast_shadow'] and not row['render_in_main_pass'],'Original sector preview visibility')
            old=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
            for k in ['visible','hidden_in_game','cast_shadow','render_in_main_pass','observable_render_eligible']:row[k]=old[k]
    S.compare_world(normal,baseline,N.C)
    return observed
def main(mode,run_id):
    S.require(mode in ['INSPECT','IMPORT','READ','PREVIEW','CHECK','MATERIAL_BUILD','MATERIAL_PREVIEW','PURGE_REJECTED','RESTORE','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Bounded operation')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,collision_accepted=False)
    try:
        p=S.read(PROFILE);baseline=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));pins=S.read(ROOT/p.get('protected_receipt','gates/mcp/lagoon-compact-fresh-audit-4/result.json'))['packages']
        if mode=='PURGE_REJECTED':pins=S.read(BASE/'result.json')['packages']
        packages=A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'Saved compact baseline unchanged')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Owned preview dirt only')
        F.world_file(out/'world-before.json.gz',verify(p,baseline))
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);manifest=S.read(SOURCE/'manifest.json')
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED' and not U.EditorAssetLibrary.does_asset_exist(PATH),'New destination')
            r['originals']=[dict(actor=c.get_owner().get_actor_label(),mesh=c.static_mesh.get_path_name(),facts=B.C.facts(c.static_mesh)) for c in originals()]
            p['stage']='INSPECTED';level.editor_set_game_view(True)
        elif mode=='IMPORT':
            S.require(p['stage']=='INSPECTED','Inspect first')
            file=SOURCE/(NAME+'.fbx');S.require(S.sha(file)==manifest['fbx_sha256'],'Frozen source')
            I=module('_bedding_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();options,_=I.pipeline(file)
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name=NAME;task.automated=True;task.save=False;task.replace_existing=False;task.options=options
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require([str(x) for x in task.imported_object_paths]==[PATH+'.'+NAME],'One intended import')
            mesh=U.load_asset(PATH);mat=U.load_asset(p.get('material','/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/MI_CliffFront'))
            for i in range(len(mesh.get_editor_property('static_materials'))):mesh.set_material(i,mat)
            settings=sub.get_lod_build_settings(mesh,0)
            for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():settings.set_editor_property(k,v)
            sub.set_lod_build_settings(mesh,0,settings)
            for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,i)
            r['facts']=B.C.facts(mesh);S.require(r['facts']['triangles']==[manifest['triangles']],'Source triangle count')
            S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit unbound mesh save')
            p['stage']='IMPORTED'
        elif mode=='READ':
            S.require(p['stage']=='IMPORTED','Read unbound candidate')
            mesh=U.load_asset(PATH);L=module('_bedding_read','cliff_lightmap_lods_native.py')
            r['readback']=L.read_lod(mesh,0,out,S,F,sub.get_num_uv_channels(mesh,0));r['readback']['uv_channels']=sub.get_num_uv_channels(mesh,0);p['readback']=str(out.relative_to(ROOT))
        elif mode=='PREVIEW':
            S.require(p['stage']=='IMPORTED' and p.get('transport_verified'),'Verified transport required')
            for c in originals():c.modify();B.visibility(c,False)
            a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-5700,0),U.Rotator(),False)
            a.set_actor_scale3d(U.Vector(.7,.7,1));a.set_actor_label(NAME);a.tags=[U.Name(TAG)]
            c=a.static_mesh_component;c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(U.load_asset(PATH));c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('NoCollision'),True);B.visibility(c,True)
            p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='MATERIAL_BUILD':
            S.require(p['stage']=='PREVIEW' and not p.get('material_built'),'Inspect current geometry preview')
            r['material']=module('_bedding_surface','build_cliff_bedding_material.py').main(DEST,S,F);p['material_built']=True
        elif mode=='MATERIAL_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('material_built') and not p.get('material_preview'),'Prepared surface')
            owned()[0].static_mesh_component.set_material(0,U.load_asset(DEST+'/MI_Bedding'));p['material_preview']=True
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Only owned unsaved preview')
            for a in owned():S.require(U.get_editor_subsystem(U.EditorActorSubsystem).destroy_actor(a),'Remove owned preview')
            for c in originals():B.visibility(c,True)
            p['stage']='RESTORED';verify(p,baseline)
            S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Reload saved compact scene')
            S.require(not O.dirty_package_names(U),'Clean restored scene')
        elif mode=='PURGE_REJECTED':
            S.require(p['stage']=='RESTORED' and not owned() and not O.dirty_package_names(U),'Restored production map required')
            archive=S.read(ROOT/'gates/cliff-bedding/rejected-native-assets.json')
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
            S.require(A.packages()==pins and not O.dirty_package_names(U),'Exact original package set restored')
            p.update(stage='PURGED',protected_receipt='gates/mcp/lagoon-compact-fresh-audit-4/result.json',verdict='All bedding candidates rejected; original compact scene and complete package set restored.')
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Clean editor required')
        F.world_file(out/'world-after.json.gz',verify(p,baseline))
        packages=A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'All original packages preserved')
        r.update(result='CLIFF_BEDDING_'+mode+'_PASS',stage=p['stage'],packages=A.packages(),dirty=O.dirty_package_names(U));F.write(PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Operation failed'))
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))

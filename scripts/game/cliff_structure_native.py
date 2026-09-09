"""Serial Unreal MCP shape comparison for the connected limestone wall replacement."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/cliff_structure_native.json'
DEST=json.loads(PROFILE.read_text()).get('destination','/Game/SeaplaneVR/Environment/CliffStructure_V7')
NAME='SM_CliffStructure_02A'
PATH=DEST+'/'+NAME
TAG='cliff-structure:7'
COLLIDERS={159:'COLQ_CliffStructure_02A',193:'COLV_CliffStructure_02'}


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


W=module('_structure_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
C=module('_structure_facts','cliff_lightmap_native.py')


def originals():
    actors=N.actors(U)[0]
    return [actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in [109,110,226]]


def owned():return [a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if TAG in [str(t) for t in a.tags]]


def colliders():
    actors=N.actors(U)[0]
    return {i:actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in COLLIDERS}


def visibility(c,value):
    c.set_visibility(value);c.set_hidden_in_game(not value);c.set_cast_shadow(value);c.set_editor_property('render_in_main_pass',value)


def verify(p,baseline):
    observed=O.observe(U,N);normal=copy.deepcopy(observed);actors=owned();preview=p['stage'] in ['PREVIEW','SAVED'];shown=not p.get('display_baseline',False)
    S.require(len(actors)==int(preview),'One owned preview actor only')
    if preview:
        a=actors[0];c=a.static_mesh_component
        S.require(c.static_mesh.get_path_name()==PATH+'.'+NAME and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Render-only preview')
        S.require(a.get_actor_location()==U.Vector() and a.get_actor_rotation()==U.Rotator() and a.get_actor_scale3d()==U.Vector(1,1,1),'World-space identity')
        row=normal['actors'].pop(a.get_path_name())['components'][c.get_path_name()]
        S.require(row['visible']==shown and row['hidden_in_game']!=shown and row['cast_shadow']==shown and row['render_in_main_pass']==shown,'Declared candidate visibility')
        expected_materials=['/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island.MI_Rock_Island']*2
        if p.get('material_preview'):expected_materials[1]=DEST+'/MI_CliffFront.MI_CliffFront'
        S.require(row['materials']==expected_materials,'Declared structural material bindings')
        for c in originals():
            path=c.get_path_name();ap=c.get_owner().get_path_name();r=normal['actors'][ap]['components'][path]
            S.require(r['visible']!=shown and r['hidden_in_game']==shown and r['cast_shadow']!=shown and r['render_in_main_pass']!=shown,'Declared original sector visibility')
            for k in ['visible','hidden_in_game','cast_shadow','render_in_main_pass','observable_render_eligible']:r[k]=baseline['actors'][ap]['components'][path][k]
    if p.get('collision_bound'):
        for i,c in colliders().items():
            row=normal['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]
            S.require(row['mesh']==DEST+'/'+COLLIDERS[i]+'.'+COLLIDERS[i],'Declared collider binding')
            row['mesh']=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh']
    S.compare_world(normal,baseline,N.C);return observed


def main(mode,run_id):
    if mode.startswith('MOTION_'):return module('_structure_motion','cliff_structure_motion.py').main(mode[7:],run_id)
    S.require(mode in ['PRESENT','INSPECT','IMPORT','READ','READ_COLORS','PREVIEW','RESUME_PREVIEW','COLLISION_INSPECT','COLLISION_IMPORT','COLLISION_READ','COLLISION_BIND','COLLISION_CHECK','COST_BEACH','COST_CLOSE','SAVE','AUDIT','MATERIAL_INSPECT','MATERIAL_BUILD','MATERIAL_PREVIEW','MATERIAL_RESTORE','VIEW_PREVIOUS','VIEW_CANDIDATE','RESTORE','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed structural operation')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,collision_acceptance=False)
    try:
        p=S.read(PROFILE);base=ROOT/p['baseline'];pins=S.read(base/'result.json')['packages'];baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
        packages=A.packages();expected=p.get('restored_packages',pins);S.require(all(packages.get(k)==v for k,v in expected.items()),'Saved cleanup baseline preserved')
        extra={DEST[len('/Game/'):]+ '/'+n+'.uasset' for n in [NAME,'T_CliffFront_Base','T_CliffFront_Normal','M_CliffFront','MI_CliffFront',*COLLIDERS.values()]}
        S.require(set(packages)-set(pins)<=extra,'Only declared structural assets')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production map without PIE')
        F.world_file(out/'world-before.json.gz',verify(p,baseline))
        allowed={PATH} if p['stage']=='IMPORTED' else {S.MAP} if p['stage']=='PREVIEW' else set()
        S.require(set(O.dirty_package_names(U))<=allowed,'Only owned preview dirt')
        source=ROOT/p['source'];manifest=S.read(source/'manifest.json');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        if mode=='PRESENT':
            level.editor_set_game_view(True)
        elif mode=='INSPECT':
            S.require(p['stage']=='DEFINED' and packages==pins and not U.EditorAssetLibrary.list_assets(DEST,True,False),'Clean empty destination')
            r['originals']=[dict(actor=c.get_owner().get_actor_label(),mesh=c.static_mesh.get_path_name(),facts=C.facts(c.static_mesh)) for c in originals()]
            p.update(stage='INSPECTED',inspect_pid=os.getpid())
        elif mode=='IMPORT':
            S.require(p['stage']=='INSPECTED' and not U.EditorAssetLibrary.does_asset_exist(PATH),'Inspected new asset only')
            file=source/(NAME+'.fbx');S.require(S.sha(file)==manifest['fbx_sha256'],'Frozen FBX')
            I=module('_structure_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();options,settings=I.pipeline(file)
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name=NAME;task.automated=True;task.save=False;task.replace_existing=False;task.options=options
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require(len(task.imported_object_paths)==1 and str(task.imported_object_paths[0])==PATH+'.'+NAME,'One intended mesh import')
            mesh=U.load_asset(PATH);material=U.load_asset('/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island')
            for i in range(len(mesh.get_editor_property('static_materials'))):mesh.set_material(i,material)
            settings=sub.get_lod_build_settings(mesh,0)
            for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():settings.set_editor_property(k,v)
            sub.set_lod_build_settings(mesh,0,settings)
            for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,i)
            r['facts']=C.facts(mesh);S.require(r['facts']['triangles']==[manifest['triangles']],'Exact LOD0 triangle count')
            p['stage']='IMPORTED'
        elif mode=='READ':
            S.require(p['stage']=='IMPORTED','Read unbound imported asset')
            mesh=U.load_asset(PATH);channels=sub.get_num_uv_channels(mesh,0)
            L=module('_structure_read','cliff_lightmap_lods_native.py')
            r['readback']=L.read_lod(mesh,0,out,S,F,channels)
            r['readback']['uv_channels']=channels
        elif mode=='READ_COLORS':
            S.require(p['stage']=='IMPORTED','Read unbound imported masks')
            D=module('_structure_colors','pier_distance_native.py')
            F.world_file(out/'colors.json.gz',D.read_colors(U.load_asset(PATH),0));r['colors_sha256']=S.sha(out/'colors.json.gz')
        elif mode in ['PREVIEW','RESUME_PREVIEW']:
            if mode=='PREVIEW':S.require(p['stage']=='IMPORTED' and p.get('transport_verified') and p['native_reviews']==(0 if p['source_revision']==7 else 2) and p['native_reviews']<p['native_review_cap'],'Verified reserved native shape review')
            else:S.require(p['stage']=='RESTORED' and p.get('visual_improved') and p['source_revision']==8 and p['native_reviews']==3 and p.get('transport_verified'),'Resume the exact reviewed candidate after collision authoring; no aesthetic revision')
            S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(PATH),False),'Explicit source asset save')
            for c in originals():c.modify();visibility(c,False)
            a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.StaticMeshActor,U.Vector(),U.Rotator(),False)
            a.set_actor_label(NAME);a.tags=[U.Name(TAG)];c=a.static_mesh_component;c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(U.load_asset(PATH));c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('NoCollision'),True);visibility(c,True)
            p.update(stage='PREVIEW',native_reviews=p['native_reviews']+int(mode=='PREVIEW'));level.editor_set_game_view(True)
        elif mode.startswith('COLLISION_'):
            module('_structure_collision','cliff_structure_collision_native.py').operation(mode,p,r,out,baseline)
        elif mode.startswith('COST_'):
            return module('_structure_cost','cliff_structure_cost.py').main(mode[5:].lower(),run_id,p,baseline,out)
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('collision_verified') and p.get('cost_verified') and p.get('motion_reviewed'),'Visual, collision, route, cost and motion checks required')
            S.require(level.save_current_level(),'Save integrated cliff map');p.update(stage='SAVED',restored_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid() and not O.dirty_package_names(U),'Fresh clean integrated map')
            module('_structure_collision','cliff_structure_collision_native.py').operation('COLLISION_CHECK',p,r,out,baseline)
            r['render_facts']=C.facts(U.load_asset(PATH));S.require(r['render_facts']['triangles']==[315783],'Fresh reviewed shape')
            U.log('CLIFF_STRUCTURE_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('CLIFF_STRUCTURE_BUILD_VALIDITY_END '+run_id)
        elif mode=='MATERIAL_INSPECT':
            S.require(p['stage']=='PREVIEW' and p['native_reviews']==1,'Existing shape preview')
            material=U.load_asset('/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island');parent=material.get_editor_property('parent');E=U.MaterialEditingLibrary
            r['material']=dict(path=material.get_path_name(),parent=parent.get_path_name(),tangent_space_normal=parent.get_editor_property('tangent_space_normal'),outputs={k:dict(node=str(E.get_material_property_input_node(parent,getattr(U.MaterialProperty,'MP_'+k))),pin=str(E.get_material_property_input_node_output_name(parent,getattr(U.MaterialProperty,'MP_'+k)))) for k in ['BASE_COLOR','NORMAL','ROUGHNESS','AMBIENT_OCCLUSION']},sections=U.load_asset(PATH).get_num_sections(0))
            r['power_of_two_modes']=[x for x in dir(U.TexturePowerOfTwoSetting) if x.isupper()]
            p['material_inspected']=True
        elif mode=='MATERIAL_BUILD':
            S.require(p['stage']=='PREVIEW' and p.get('material_inspected') and not p.get('material_built'),'Inspected material preparation')
            r['material']=module('_structure_material','build_cliff_structure_material.py').main(p,S,F);p['material_built']=True
        elif mode=='MATERIAL_PREVIEW':
            S.require(p['stage']=='PREVIEW' and p.get('material_built') and p['native_reviews']==1,'Second structural native review')
            c=owned()[0].static_mesh_component;c.modify();c.set_material(1,U.load_asset(DEST+'/MI_CliffFront'));p.update(native_reviews=2,material_preview=True)
        elif mode=='MATERIAL_RESTORE':
            S.require(p['stage']=='PREVIEW' and p.get('material_preview'),'Existing material comparison')
            owned()[0].static_mesh_component.set_material(1,U.load_asset('/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island'));p['material_preview']=False;p['material_verdict']='REJECTED: soft plaster-like surface and conspicuous toe transition in close native views.'
        elif mode.startswith('VIEW_'):
            S.require(p['stage']=='PREVIEW','Existing unsaved comparison')
            candidate=mode=='VIEW_CANDIDATE'
            for c in originals():visibility(c,not candidate)
            for a in owned():visibility(a.static_mesh_component,candidate)
            p['display_baseline']=not candidate
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Unsaved preview only')
            if p.get('collision_bound'):
                for c in colliders().values():
                    row=baseline['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];c.set_static_mesh(U.load_asset(row['mesh']))
                p['collision_bound']=False
            for a in owned():S.require(U.get_editor_subsystem(U.EditorActorSubsystem).destroy_actor(a),'Remove owned actor')
            for c in originals():visibility(c,True)
            p['stage']='RESTORED'
            # Restoring world contents may leave serialization identity changed;
            # preserve the explicit map save and record its new hash honestly.
            S.require(level.save_current_level(),'Save restored cleanup world');p['restored_packages']=A.packages()
        elif mode=='CLOSE':
            S.require(not O.dirty_package_names(U),'Save/restore before closing')
        after=verify(p,baseline);F.world_file(out/'world-after.json.gz',after)
        r.update(result='CLIFF_STRUCTURE_'+mode+'_PASS',stage=p['stage'],actors=len(after['actors']),packages=A.packages(),dirty_after=O.dirty_package_names(U));F.write(PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Structural operation failed'))
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))

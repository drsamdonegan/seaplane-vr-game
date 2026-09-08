"""Serial Unreal MCP: inspect and review a bounded floor/contact material study."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_floor_shared',ROOT/'scripts/game/aircraft_fittings_native.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
S,N,O,F=A.S,A.N,A.O,A.F
E=U.MaterialEditingLibrary
PROFILE=ROOT/'scripts/game/forest_floor.json'
PREFIX=S.MAP+'.L_IslandJourney_V1:PersistentLevel.'
FLOORS=[PREFIX+'StaticMeshActor_'+str(i)+'.StaticMeshComponent0' for i in [238,239,240,241]]
CROWN=PREFIX+'BP_VegHISM_C_76.HISM'

def expected(p,base,preview):
    result=copy.deepcopy(base)
    if preview:
        for path in FLOORS+[CROWN]:
            row=result['actors'][path.rsplit('.',1)[0]]['components'][path]
            mat=p['destination']+('/MI_ForestFloor.MI_ForestFloor' if path in FLOORS else '/M_CrownContact.M_CrownContact')
            row['materials'][0]=mat;row['override_materials'][0]=mat
    return result

def facts(mat):
    return dict(material=mat.get_path_name(),tangent=mat.get_editor_property('tangent_space_normal'),nodes=[dict(name=n.get_name(),type=n.get_class().get_name()) for n in E.get_material_expressions(mat)],outputs={key:dict(node=E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)).get_name() if E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)) else None,pin=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR','AMBIENT_OCCLUSION']})

def policies():
    return {c.get_path_name():dict(scale=c.get_lod_distance_scale(),forced=c.get_editor_property('forced_lod_model')) for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent)}

def main(mode,run_id):
    assert mode in ['INSPECT','INSPECT_PARTIAL','REPAIR_PREPARE','PREPARE','ENCODING','PREVIEW','RESTORE','SAVE','AUDIT','VIEW','FINISH','CLOSE','COST','COST_STATUS'] and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    if mode=='COST_STATUS':
        C=F.module('_floor_cost','forest_floor_cost.py');return C.main('STATUS',run_id)
    S.require(not getattr(U,'_seaplane_floor_material_cost',{}).get('active'),'Floor material cost callback is active')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh receipt required');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    (out/'executed-material-builder.py').write_bytes((ROOT/'scripts/game/build_forest_floor_materials.py').read_bytes())
    try:
        p=S.read(PROFILE);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        partial=mode in ['INSPECT_PARTIAL','REPAIR_PREPARE']
        dirty=O.dirty_package_names(U)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and (not dirty or partial and all(str(x).startswith(p['destination']+'/') for x in dirty)),'Clean production editor required')
        base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));before=O.observe(U,N);preview=p['stage'] in ['PREVIEW','SAVED']
        S.compare_world(before,expected(p,base,preview),N.C)
        pins=S.read(ROOT/p.get('saved_receipt',p.get('prepared_receipt',p['baseline_receipt'])))['packages'];current_before=A.packages()
        S.require(current_before==pins or partial and all(current_before[k]==v for k,v in pins.items()) and all(k.startswith(p['destination'].removeprefix('/Game/')+'/') for k in set(current_before)-set(pins)),'Current native bytes differ')
        pol=policies();N.C.equal(pol,S.read(ROOT/'gates/mcp/crown-policy-save-1/result.json')['policies_after'],'Protected HISM policies')
        targets=[U.find_object(None,path) for path in FLOORS+[CROWN]];S.require(all(targets),'Exact native targets required')
        if mode=='INSPECT_PARTIAL':
            S.require(p['stage']=='INSPECTED','One unassigned partial preparation required')
            r['partial_assets']=U.EditorAssetLibrary.list_assets(p['destination'],True,False);r['dirty_before']=dirty
            r['partial_material']=facts(U.load_asset(p['destination']+'/M_ForestFloor'))
            if U.EditorAssetLibrary.does_asset_exist(p['destination']+'/M_CrownContact'):r['partial_contact']=facts(U.load_asset(p['destination']+'/M_CrownContact'))
            p['partial_receipt']=(out/'result.json').relative_to(ROOT).as_posix()
        elif mode=='INSPECT':
            S.require(p['stage']=='SOURCE_REVIEWED','New inspected floor required')
            r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            r['targets']=[dict(path=c.get_path_name(),mesh=c.static_mesh.get_path_name(),materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())],collision=str(c.get_collision_enabled()),triangles=c.static_mesh.get_num_triangles(0)) for c in targets]
            r['materials']=[facts(U.load_asset(path)) for path in ['/Game/SeaplaneVR/Environment/Materials/M_Rock_Island','/Game/SeaplaneVR/Environment/Finish_V1/M_GroundLitter','/Game/SeaplaneVR/Environment/CoastalCrown_V1/M_Crown_Trunk']]
            S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Inspect partial prepared destination')
            p.update(stage='INSPECTED',inspect_pid=os.getpid(),original_game_view=bool(level.editor_get_game_view()))
        elif mode in ['PREPARE','REPAIR_PREPARE']:
            S.require(p['stage']=='INSPECTED' and p['inspect_pid']==os.getpid(),'Current inspection required')
            if mode=='REPAIR_PREPARE':
                prior=S.read(ROOT/p['partial_receipt']);S.require(prior['pid']==os.getpid() and current_before==prior['packages'],'Inspected partial bytes required')
                p['repair_contact_only']='partial_contact' in prior
                target=p['destination']+('/M_CrownContact' if p['repair_contact_only'] else '/M_ForestFloor');refs=U.EditorAssetLibrary.find_package_referencers_for_asset(target,True);r['partial_referencers']=list(refs);S.require(not refs,'Unassigned generated material required')
                S.require(U.EditorAssetLibrary.delete_loaded_asset(U.load_asset(target)),'Partial material removal failed');p['repair_prepared_textures']=True
            M=F.module('_floor_materials','build_forest_floor_materials.py');r['prepared']=M.main(p);p.update(stage='PREPARED',prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='ENCODING':
            S.require(p['stage']=='PREPARED' and p['native_visual_cycles_used']==1,'Restored first native preview required')
            source=ROOT/'artifacts/environment/forest-floor-encoding-v1/ForestFloor_Base_sRGB8.png';proof=S.read(source.parent/'manifest.json');S.require(S.sha(source)==proof['output_sha256'] and proof['linear_pixel_max_error']<.009,'Verified source colour transfer required')
            tex=U.load_asset(p['destination']+'/T_ForestFloor_Base');r['encoding_before']=dict(srgb=tex.get_editor_property('srgb'),compression=str(tex.get_editor_property('compression_settings')),source=tex.get_editor_property('asset_import_data').extract_filenames())
            task=U.AssetImportTask();task.filename=str(source);task.destination_path=p['destination'];task.destination_name='T_ForestFloor_Base';task.automated=True;task.save=False;task.replace_existing=True;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One same-identity texture expected')
            tex=U.load_asset(task.imported_object_paths[0]);S.require(tex.get_path_name()==p['destination']+'/T_ForestFloor_Base.T_ForestFloor_Base','Same texture identity required');tex.set_editor_property('srgb',True);tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7);tex.set_virtual_texture_streaming(False);U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll');S.require(U.EditorAssetLibrary.save_loaded_asset(tex,False),'8bit source save failed')
            r['encoding_after']=dict(srgb=tex.get_editor_property('srgb'),compression=str(tex.get_editor_property('compression_settings')),source=tex.get_editor_property('asset_import_data').extract_filenames(),source_proof=proof)
            p.update(prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix(),colour_encoding='8bit sRGB')
        elif mode=='PREVIEW':
            S.require(p['stage']=='PREPARED' and p['native_visual_cycles_used']<3,'Prepared floor under cycle cap required')
            for c in targets:c.set_material(0,U.load_asset(p['destination']+('/MI_ForestFloor' if c.get_path_name() in FLOORS else '/M_CrownContact')))
            p.update(stage='PREVIEW',native_visual_cycles_used=p['native_visual_cycles_used']+1);preview=True;level.editor_set_game_view(True)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Preview required')
            for c in targets:
                path=c.get_path_name();c.set_material(0,U.load_asset(base['actors'][path.rsplit('.',1)[0]]['components'][path]['materials'][0]))
            p['stage']='PREPARED';preview=False;level.editor_set_game_view(p['original_game_view'])
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p['visual_verdict']=='IMPROVED','Reviewed improvement required')
            costs=[S.read(ROOT/'gates/mcp'/name/'result.json') for name in ['floor-cost-grove-1','floor-cost-plateau-1']]
            S.require(all(c['result']=='FLOOR_COST_PASS' and not c['restore_errors'] and len(c['stages'])==6 for c in costs),'Completed restored material timing required')
            for c in targets:c.modify()
            S.require(level.save_current_level(),'Explicit map save failed');p.update(stage='SAVED',save_pid=os.getpid(),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved editor required')
            r['saved_materials']=[facts(U.load_asset(p['destination']+'/'+name)) for name in ['M_ForestFloor','M_CrownContact']]
            r['saved_textures']=[dict(path=(t:=U.load_asset(p['destination']+'/T_ForestFloor_'+name)).get_path_name(),srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')),flip_green=t.get_editor_property('flip_green_channel'),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()]) for name in ['Base','Normal','ARM']]
        elif mode=='COST':
            S.require(preview and p['visual_verdict']=='IMPROVED','Reviewed floor required')
            C=F.module('_floor_cost','forest_floor_cost.py');return C.start(run_id,out,r,p,N.world(U),level,targets,before,pins)
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode in ['FINISH','CLOSE']:level.editor_set_game_view(p['original_game_view'])
        after=O.observe(U,N);S.compare_world(after,expected(p,base,preview),N.C);N.C.equal(policies(),pol,'All HISM policies retained')
        current=A.packages();allowed={A.MAPFILE} if mode=='SAVE' else {p['destination'].removeprefix('/Game/')+'/T_ForestFloor_Base.uasset'} if mode=='ENCODING' else set()
        S.require(all(current[k]==v for k,v in pins.items() if k not in allowed),'Unrelated native bytes changed')
        S.require(all(k.startswith(p['destination'].removeprefix('/Game/')+'/') for k in set(current)-set(pins)),'Unexpected new asset')
        r.update(result='FLOOR_'+mode+'_PASS',packages=current,actors=len(after['actors']),dirty_after=O.dirty_package_names(U),policies=pol)
        S.require(not r['dirty_after'] or mode=='INSPECT_PARTIAL' and r['dirty_after']==dirty,'Unexpected dirty asset');F.world_file(out/'world-after.json.gz',after);F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Floor operation failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

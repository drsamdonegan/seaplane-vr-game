"""Serial native extension of the existing beach gravel coverage field."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_gravel_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
PROFILE=ROOT/'scripts/game/beach_gravel_extension.json';ORIGINAL=ROOT/'scripts/game/beach_detail.json';E=U.MaterialEditingLibrary
def field(mat):
    nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and 'float m=0;' in str(n.get_editor_property('code'))]
    S.require(len(nodes)==1,'Exact saved gravel field required');return nodes[0]
def main(mode,run_id):
    if mode=='COST_STATUS':return W.module('_gravel_cost','beach_detail_cost.py').main('STATUS',run_id)
    S.require(not getattr(U,'_seaplane_beach_detail_material_cost',{}).get('active'),'Wait for finite material timing')
    S.require(mode in ['INSPECT','PREPARE','VIEW','PREVIEW','COST','SAVE','FRESH','RESTORE','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Scoped mode required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),saved=False)
    try:
        p=S.read(PROFILE);old=S.read(ORIGINAL);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE required')
        base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));pins=S.read(ROOT/p.get('saved_receipt',p.get('prepared_receipt',p['baseline_receipt'])))['packages']
        def observe():
            value=O.observe(U,N);expected=copy.deepcopy(base)
            if p['stage'] in ['PREVIEW','SAVED']:
                row=expected['actors'][p['component'].rsplit('.',1)[0]]['components'][p['component']]
                for key in ['materials','override_materials']:row[key][0]=p['destination']+'/MI_BeachGravel.MI_BeachGravel'
            S.compare_world(value,expected,N.C);S.require(A.packages()==pins and set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected native state change');return value
        before=observe();F.world_file(out/'world-before.json.gz',before);c=U.find_object(None,p['component'])
        if mode=='INSPECT':
            S.require(p['stage']=='QUEUED' and old['native_visual_cycles_used']==1,'Existing material campaign at cycle1 required')
            S.require(c.get_material(0).get_path_name().split('.')[0]==p['original_material'],'Saved beach binding differs')
            S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Inspect partial candidate assets')
            mat=c.get_material(0).get_editor_property('parent');node=field(mat);r['field_code']=str(node.get_editor_property('code'));r['parent']=mat.get_path_name()
            r['new_rocks']=[]
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if str(actor.get_actor_label()).startswith('EF11_Talus_'):
                    centre,extent=actor.get_actor_bounds(False);r['new_rocks'].append(dict(path=actor.get_path_name(),label=actor.get_actor_label(),centre_cm=[centre.x,centre.y,centre.z],extent_cm=[extent.x,extent.y,extent.z]))
            S.require(len(r['new_rocks'])==24,'24 saved cliff-foot rocks required')
            r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            p.update(stage='INSPECTED',inspect_pid=os.getpid(),inspection=(out/'result.json').relative_to(ROOT).as_posix());F.write(PROFILE,p)
        elif mode=='PREPARE':
            S.require(p['stage']=='INSPECTED' and p['inspect_pid']==os.getpid(),'Same inspected editor required');inspection=S.read(ROOT/p['inspection'])
            original=U.load_asset(p['original_material']);source=original.get_editor_property('parent');S.require(str(field(source).get_editor_property('code'))==inspection['field_code'],'Original coverage differs')
            mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),p['destination']+'/M_BeachGravel');S.require(mat,'Material copy failed');node=field(mat);code=inspection['field_code'];anchor='return float4(m*smoothstep';S.require(code.count(anchor)==1,'Expected field return required')
            additions=[]
            for row in inspection['new_rocks']:
                x,y,z=row['centre_cm'];ex,ey,ez=row['extent_cm'];S.require(z-ez<250 and z+ez>0,'Ground contact required')
                additions.append(f'm=max(m,1-smoothstep(.55,1.10,length((P.xy-float2({x:.8f},{y:.8f}))/float2({max(ex,70)+140:.8f},{max(ey,70)+140:.8f}))+(v-.5)*.33));\n')
            expanded=code.replace(anchor,''.join(additions)+anchor);node.set_editor_property('code',expanded)
            errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Extended shader compile failed')
            S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed')
            mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),p['destination']+'/MI_BeachGravel');S.require(mi,'Instance copy failed');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Instance save failed')
            current=A.packages();S.require(all(current.get(k)==v for k,v in pins.items()),'Original assets changed');added=set(current)-set(pins);S.require(len(added)==2 and all(k.startswith('SeaplaneVR/Environment/BeachDetail_V2/') for k in added),'Two isolated material assets required');pins=current
            stats=E.get_statistics(mat);r.update(compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_samplers','num_pixel_shader_instructions','num_vertex_shader_instructions']},added_pockets=len(additions),field_code=expanded)
            p.update(stage='PREPARED',prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix());F.write(PROFILE,p)
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='PREPARED' and old['native_visual_cycles_used']<3,'Prepared bounded candidate required');c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(p['destination']+'/MI_BeachGravel'));p['stage']='PREVIEW';old['native_visual_cycles_used']+=1;F.write(PROFILE,p);F.write(ORIGINAL,old);level.editor_set_game_view(True)
        elif mode=='COST':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED_CONTACTS','Reviewed contact improvement required')
            p['cost_view']='toe-near';return W.module('_gravel_cost','beach_detail_cost.py').start(run_id,out,r,p,N.world(U),level,[c],before,pins,view_manifest='gates/beach-composition/views.json')
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED_CONTACTS','Reviewed improvement required')
            S.require(S.read(ROOT/'gates/mcp/beach-gravel-extension-cost-1/result.json')['result']=='BEACH_DETAIL_COST_PASS' and (ROOT/'gates/beach-gravel-extension/beach-gravel-extension-cost-1-performance.json').exists(),'Completed restored timing and reviewed summary required')
            S.require(level.save_current_level(),'Explicit map save failed');current=A.packages();mapfile='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
            S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k!=mapfile),'Only map binding may change')
            pins=current;p.update(stage='SAVED',save_pid=os.getpid(),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix(),cost_receipt='gates/mcp/beach-gravel-extension-cost-1/result.json');F.write(PROFILE,p)
            old['current_extension_profile']='scripts/game/beach_gravel_extension.json';F.write(ORIGINAL,old)
        elif mode=='FRESH':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh editor required')
            expected=json.loads(gzip.decompress(((ROOT/p['saved_receipt']).parent/'world-after.json.gz').read_bytes()));S.compare_world(before,expected,N.C)
            mi=c.get_material(0);mat=mi.get_editor_property('parent');S.require(mat.get_path_name().split('.')[0]==p['destination']+'/M_BeachGravel','Fresh parent binding differs')
            S.require(str(field(mat).get_editor_property('code'))==S.read(ROOT/p['prepared_receipt'])['field_code'],'Fresh coverage code differs')
            p['fresh_receipt']=(out/'result.json').relative_to(ROOT).as_posix();F.write(PROFILE,p)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing preview required');S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Original map reload failed');p['stage']='RESTORED';F.write(PROFILE,p);level.editor_set_game_view(False)
        elif mode=='CLOSE':S.require(p['stage']!='PREVIEW','Resolve preview first');level.editor_set_game_view(False)
        after=observe();F.world_file(out/'world-after.json.gz',after);r.update(result='BEACH_GRAVEL_EXTENSION_'+mode+'_PASS',actors=len(after['actors']),packages=pins,dirty=O.dirty_package_names(U))
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Native operation failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))

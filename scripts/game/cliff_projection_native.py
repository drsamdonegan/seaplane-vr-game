"""Serial Unreal MCP inspection and bounded main-cliff material work."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_cliff_shared',ROOT/'scripts/game/beach_detail_native.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F,D=B.A,B.S,B.N,B.O,B.F,B.D
E=U.MaterialEditingLibrary
PROFILE=ROOT/'scripts/game/cliff_projection.json'

def compare_saved_baseline(actual,baseline):
    # The reviewed controls merge adds this non-rendered native component.
    # Account for that exact constructor addition; preserve every other field.
    expected=copy.deepcopy(baseline)
    actor=S.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_S21_JourneyFixture_C_0'
    component=actor+'.CockpitControls'
    payload=dict(actor=actor,**{'class':'/Script/SeaplaneVR.SeaplaneCockpitInteractionComponent'},tags=[])
    S.require(component not in expected['actors'][actor]['components'],'Expected pre-controls baseline')
    N.C.equal(actual['actors'][actor]['components'].get(component),payload,'Reviewed native cockpit component')
    expected['actors'][actor]['components'][component]=payload
    S.compare_world(actual,expected,N.C)

def expected_world(p,base):
    value=copy.deepcopy(base)
    if p['stage']=='PREVIEW':
        for row in p['targets']:
            c=value['actors'][row['actor']]['components'][row['component']]
            for field in ['materials','override_materials']:c[field][0]=p.get('candidate_material',p['destination']+'/MI_CliffProjection.MI_CliffProjection')
    return value

def main(mode,run_id):
    S.require(mode in ['INSPECT','PREPARE','PREPARE_SLOPE','PREVIEW','RESTORE','SHOW','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Known cliff operation required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve previous receipt');out.mkdir(parents=True)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(PROFILE);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean production editor required')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));compare_saved_baseline(before,expected_world(p,base))
        pins=S.read(ROOT/p['baseline_receipt'])['packages'];expected_pins=dict(pins,**p.get('prepared_packages',{}));S.require(A.packages()==expected_pins,'Native baseline or prepared assets differ')
        policies=D.policies();N.C.equal(policies,S.read(ROOT/'gates/mcp/beach-detail-inspect-1/result.json')['policies'],'Saved foliage policies')
        if mode=='INSPECT':
            sub=U.get_editor_subsystem(U.EditorActorSubsystem)
            r['selection']=[a.get_path_name() for a in sub.get_selected_level_actors()]
            rows=[]
            for a in sub.get_all_level_actors():
                if a.get_actor_label().startswith('NavRuntime_SM_NAV_InteriorCliff'):
                    for c in a.get_components_by_class(U.StaticMeshComponent):
                        S.require(c.static_mesh and c.get_num_materials()==1 and c.get_material(0).get_path_name()==p['material'],'Inspected cliff role differs')
                        rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name()))
            S.require(len(rows)==5,'Five main lagoon cliff components required')
            P=F.module('_cliff_graph_probe','probe_production_water.py');errors=[];graphs={};textures={}
            r['material']=P.material(U,U.load_asset(p['material']),errors,set(),graphs,textures)
            r.update(graphs=graphs,textures=textures,probe_errors=errors,targets=rows)
            p.update(stage='INSPECTED',inspect_pid=os.getpid(),targets=rows,original_game_view=bool(level.editor_get_game_view()))
        elif mode=='PREPARE':
            S.require(p['stage'] in ['SOURCE_COLOUR_REVIEWED','INSPECTED'] and p.get('targets') and not p.get('prepared_packages'),'Inspected source-reviewed candidate required')
            builder=ROOT/'scripts/game/build_cliff_projection_material.py';(out/'executed-material-builder.py').write_bytes(builder.read_bytes())
            r['prepared']=F.module('_cliff_projection_material','build_cliff_projection_material.py').main(p,S)
            now=A.packages();S.require(all(now.get(k)==v for k,v in pins.items()),'Existing native asset changed during preparation')
            added={k:v for k,v in now.items() if k not in pins}
            expected_names={p['destination'].removeprefix('/Game/')+'/'+name+'.uasset' for name in ['M_CliffProjection','MI_CliffProjection']}
            S.require(set(added)==expected_names,'Exactly two isolated candidate assets required')
            p.update(stage='PREPARED',prepared_packages=added,prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix())
            expected_pins=dict(pins,**added)
        elif mode=='PREPARE_SLOPE':
            S.require(p['stage'] in ['PREPARED','INSPECTED'] and p['native_visual_cycles_used']==1 and p.get('visual_verdict')=='REJECTED_CYCLE_1','Restored first trial required')
            builder=ROOT/'scripts/game/build_cliff_slope_material.py';(out/'executed-material-builder.py').write_bytes(builder.read_bytes())
            r['prepared']=F.module('_cliff_slope_material','build_cliff_slope_material.py').main(p,S,F)
            now=A.packages();S.require(all(now.get(k)==v for k,v in expected_pins.items()),'Existing assets changed during slope preparation')
            added={k:v for k,v in now.items() if k not in expected_pins};dest=r['prepared']['destination'].removeprefix('/Game/')
            S.require(set(added)=={dest+'/'+name+'.uasset' for name in ['M_CliffSlope','MI_CliffSlope','T_CliffEroded_Base','T_CliffEroded_Normal']},'Four isolated slope assets required')
            p['prepared_packages'].update(added);expected_pins.update(added)
            p.update(stage='PREPARED',candidate_material=r['prepared']['material'],slope_prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode in ['PREVIEW','RESTORE']:
            preview=mode=='PREVIEW'
            S.require(p['stage']==('PREPARED' if preview else 'PREVIEW'),'Expected bounded preview state')
            S.require(not preview or p['native_visual_cycles_used']<p['native_visual_cycle_cap'],'Native visual cycle cap reached')
            material=U.load_asset(p.get('candidate_material',p['destination']+'/MI_CliffProjection') if preview else p['material']);S.require(material,'Scoped material required')
            for row in p['targets']:
                c=U.find_object(None,row['component']);S.require(c and c.static_mesh.get_path_name()==row['mesh'],'Inspected component required')
                # Runtime-style component override, deliberately no editor transaction
                # or package Modify: held preview must not write the production map.
                c.set_material(0,material)
            p['stage']='PREVIEW' if preview else 'PREPARED'
            if preview:p['native_visual_cycles_used']+=1
            level.editor_set_game_view(True)
        elif mode=='SHOW':level.editor_set_game_view(True)
        elif mode=='CLOSE':
            S.require(p['stage']!='PREVIEW','Restore transient preview before closing')
            level.editor_set_game_view(p.get('original_game_view',bool(level.editor_get_game_view())))
        after=O.observe(U,N);compare_saved_baseline(after,expected_world(p,base));S.require(A.packages()==expected_pins,'Unexpected native package change');N.C.equal(D.policies(),policies,'Foliage policies')
        S.require(not O.dirty_package_names(U),'Read-only inspection left dirty assets')
        r.update(result='CLIFF_PROJECTION_'+mode+'_PASS',packages=expected_pins,actors=len(after['actors']),policies=policies,dirty_after=O.dirty_package_names(U))
        F.world_file(out/'world-after.json.gz',after);F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Cliff operation failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))

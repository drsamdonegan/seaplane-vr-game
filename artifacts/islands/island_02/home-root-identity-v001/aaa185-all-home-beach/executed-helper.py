"""Home-only identity-root specialization; preserve original wind, bounds and LODs."""
from pathlib import Path
import json, gzip, re, os, copy, runpy, traceback
H = Path(__file__).parent
KEY = '_home_root_identity_185'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def normal(value):
    return json.loads(re.sub(r'0x[0-9A-Fa-f]+', 'ADDR', json.dumps(value)))

def main(N, mode, run_id):
    U=N.U; E=U.MaterialEditingLibrary
    ed=U.get_editor_subsystem(U.UnrealEditorSubsystem)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    V=N.module('make_navigation_scene'); O=N.module('assign_production_cockpit')
    W=N.module('new_island_water_native'); P=N.module('probe_production_water')
    cfg=read(H/'config.json')
    assert os.getpid()==read(N.ROOT/cfg['owner_receipt'])['pid']
    s=getattr(U,KEY,None)
    if mode in ('STATUS','CANCEL'):
        assert s and s.get('timing')
        if mode=='CANCEL' and s['timing']['active']:s['timing']['finish']('Explicit cancellation')
        return json.dumps(s['timing']['record'])
    assert not s or not s.get('timing',{}).get('active')
    N.clean_world(mode=='OPEN')
    out=H/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    result=dict(mode=mode,pid=os.getpid())
    def observe():return normal(O.observe(U,V))
    def properties(c):
        return dict(lod_scale=c.get_lod_distance_scale(),cutoff=c.get_editor_property('world_position_offset_disable_distance'),wind=c.get_editor_property('evaluate_world_position_offset'),shadow=c.get_editor_property('cast_shadow'),custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data=list(c.get_editor_property('per_instance_sm_custom_data')))
    def verify():
        N.clean_world(False)
        V.C.equal(observe(),s.get('after',s['before']),'Only declared home root material bindings')
        assert N.sha(N.ROOT/cfg['map_file'])==cfg['map_sha256']
        for row in s['groups']:
            V.C.equal(properties(U.find_object(None,row['path'])),row['properties'],'Original wind/bounds/LOD/custom-data component settings')
    def select(variant):
        assert variant in ('baseline','pilot','all')
        expected=copy.deepcopy(s['before']);changes=[]
        for row in s['groups']:
            c=U.find_object(None,row['path'])
            mapping=s['candidates'] if variant=='all' or (variant=='pilot' and row['label']==cfg['pilot_group']) else {}
            for i,original in enumerate(row['materials']):
                target=mapping.get(original,original)
                if c.get_material(i).get_path_name()!=target:c.set_material(i,U.load_asset(target))
                if target!=original:changes.append(dict(component=row['path'],slot=i,before=original,after=target))
            dest=expected['actors'][c.get_owner().get_path_name()]['components'][row['path']]
            for field in ('materials','override_materials'):dest[field]=[mapping.get(p,p) for p in dest[field]]
        s['after']=expected;s['selected']=variant;verify()
        return changes
    def prepare(paths):
        proof=read(H/'materials.json') if (H/'materials.json').exists() else {}
        for path in paths:
            if path in s['candidates']:continue
            original=U.load_asset(path);signature,graph=W.graph_proof(N,original)
            assert signature==s['original_materials'][path]['signature']
            rows={row['node']:row for row in graph['nodes']}
            normal_node=rows[graph['outputs']['MP_NORMAL']['node']]
            assert '(WidthDelta == 0.0 && Depth == 0.0)) return Original;' in normal_node['properties']['code']
            normal_edge=normal_node['input_source_outputs'][normal_node['input_pin_names'].index('Original')]
            wpo_node=rows[graph['outputs']['MP_WORLD_POSITION_OFFSET']['node']]
            assert wpo_node['class']=='MaterialExpressionAdd'
            wind_edge=wpo_node['input_source_outputs'][wpo_node['input_pin_names'].index('B')]
            assert 'return float3(x,y,0.0)*h*h;' in rows[wind_edge['node']]['properties']['code']
            assert normal_edge['status']==wind_edge['status']=='NATIVE_HELPER_RETURN'
            dest=cfg['asset_directory']+'/'+path.split('.')[-1]+'_HomeIdentity01'
            assert not U.EditorAssetLibrary.does_asset_exist(dest)
            mat=U.EditorAssetLibrary.duplicate_asset(path,dest);assert mat
            for prop,edge in ((U.MaterialProperty.MP_NORMAL,normal_edge),(U.MaterialProperty.MP_WORLD_POSITION_OFFSET,wind_edge)):
                node=U.find_object(None,edge['node'].replace(path,mat.get_path_name()))
                assert node and E.connect_material_property(node,edge['output'],prop)
            errors=list(E.recompile_material(mat));assert not errors,errors
            assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            actual_signature,actual=W.graph_proof(N,mat)
            expected=copy.deepcopy(graph)
            expected['outputs']['MP_NORMAL']={k:normal_edge[k] for k in ('node','output')}
            expected['outputs']['MP_WORLD_POSITION_OFFSET']={k:wind_edge[k] for k in ('node','output')}
            V.C.equal(json.loads(json.dumps(actual).replace(mat.get_path_name(),path)),expected,'Only normal and WPO identity bypass outputs changed')
            flags={k:P.encode(mat.get_editor_property(k)) for k in s['original_materials'][path]['flags']}
            V.C.equal(flags,s['original_materials'][path]['flags'],'Displacement caps and material flags preserved')
            s['candidates'][path]=mat.get_path_name()
            def stats(m):
                st=E.get_statistics(m)
                return {k:P.encode(getattr(st,k)) for k in ('num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers','num_vertex_texture_samples','num_pixel_texture_samples')}
            proof[path]=dict(candidate=mat.get_path_name(),signature=actual_signature,graph=actual,flags=flags,compile_errors=errors,statistics_before=stats(original),statistics_after=stats(mat),normal_bypass=normal_edge,wind_bypass=wind_edge)
            N.write(H/'materials.json',proof)
        verify()
    try:
        if mode=='OPEN':
            assert not s
            before=observe();expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())))
            V.C.equal(before,expected,'Current delivered H182 world')
            s=dict(before=before,after=before,groups=[],original_materials={},candidates={},selected='baseline',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view())
            setattr(U,KEY,s)
            original_graphs=read(H.with_name('home-wind-distance-v001')/'original-root-graphs.json')
            for row in read(H.with_name('home-render-cost-v001')/'visible-home-instances.json'):
                if not row['label'].startswith('NAV_Veg_'):continue
                c=U.find_object(None,row['component']);props=properties(c)
                assert props['custom_floats']==0 and props['custom_data']==[] and props['cutoff']==0
                s['groups'].append(dict(row,path=row['component'],properties=props))
                for path in row['materials']:
                    if path not in original_graphs or path in s['original_materials']:continue
                    mat=U.load_asset(path);signature,graph=W.graph_proof(N,mat)
                    assert signature==original_graphs[path]['signature']
                    for node in E.get_material_expressions(mat):
                        if isinstance(node,U.MaterialExpressionPerInstanceCustomData):
                            assert node.get_editor_property('const_default_value')==0
                            assert not any(E.get_inputs_for_material_expression(mat,node))
                    flags={k:P.encode(mat.get_editor_property(k)) for k in ('max_world_position_offset_displacement','always_evaluate_world_position_offset','dithered_lod_transition','two_sided','blend_mode','shading_model')}
                    s['original_materials'][path]=dict(signature=signature,flags=flags)
            assert len(s['groups'])==21 and len(s['original_materials'])==6
            N.write(H/'inspection.json',dict(groups=s['groups'],materials=s['original_materials']));verify()
            result.update(result='HOME_IDENTITY_ROOT_INPUTS_INSPECTED',groups=21,materials=6)
        elif mode in ('PREPARE_PILOT','PREPARE_ALL'):
            assert s and s['selected']=='baseline';verify()
            pilot=next(r for r in s['groups'] if r['label']==cfg['pilot_group'])
            paths=[p for p in pilot['materials'] if p in s['original_materials']] if mode=='PREPARE_PILOT' else list(s['original_materials'])
            prepare(paths);result.update(result='HOME_IDENTITY_ROOT_MATERIALS_SAVED_UNASSIGNED',materials=len(s['candidates']))
        elif mode.startswith('SELECT_'):
            assert s;verify();changes=select(mode[7:].lower());N.write(out/'assignments.json',changes)
            result.update(result='HOME_IDENTITY_PREVIEW_SELECTED',selected=s['selected'],slots=len(changes))
        elif mode.startswith('POSE_'):
            assert s;verify();name=mode[5:].lower()
            v=next(v for v in read(N.ROOT/'gates/journey-package/runtime-home-refresh-review-1/review-plan.json')['views'] if v['name']==name)
            p=U.Vector(*v['position_cm']);pitch,yaw,roll=v['rotation_deg'];rot=U.Rotator(pitch=pitch,yaw=yaw,roll=roll)
            ed.set_level_viewport_camera_info(p,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports()
            result.update(result='POSE_SET',position_cm=N.xyz(p),rotation=[pitch,yaw,roll])
        elif mode=='TIMING_ALL':
            assert s and len(s['candidates'])==6 and s['selected']=='baseline';verify()
            return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,verify,select)
        elif mode=='CLOSE':
            assert s;select('baseline');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify()
            ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game'])
            result.update(result='HOME_IDENTITY_ORIGINAL_WORLD_RESTORED_CLOSED');N.write(out/'result.json',result)
            U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(result)
        else:raise ValueError(mode)
        N.write(out/'result.json',result);return json.dumps(result)
    except Exception:
        result.update(error=traceback.format_exc());N.write(out/'result.json',result);raise

"""Bounded current-island ground inspection through serial Unreal MCP."""
from pathlib import Path
import gzip,json,os,re,time,traceback

OUTPUT=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
KEY='_island02_ground_streak_diagnostic'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def prepare(N,p,out):
    U=N.U;E=U.MaterialEditingLibrary;N.clean_world();W=N.module('new_island_water_native')
    inspected=read(OUTPUT/p['inspection_run']/'result.json')
    if inspected['result']!='GROUND_STREAK_INSPECT_PASS' or inspected['pid']!=os.getpid():raise RuntimeError('Same-editor ground inspection required')
    source=U.load_asset(p['parent']);mi=U.load_asset(p['material']);signature,graph=W.graph_proof(N,source)
    if signature!=inspected['graph_signature']:raise RuntimeError('Inspected graph changed')
    targets={}
    for variant in ('NO_LITTER','NO_SLOPE'):
        parent_path=p['diagnostic_directory']+'/M_'+variant;instance_path=p['diagnostic_directory']+'/MI_'+variant
        if U.EditorAssetLibrary.does_asset_exist(parent_path) or U.EditorAssetLibrary.does_asset_exist(instance_path):raise RuntimeError('Fresh diagnostic assets required')
        parent=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),parent_path)
        node=next(n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Ground coverage, tint and tile breakup')
        old=str(node.get_editor_property('code'))
        token='smoothstep(.18,.38,m)*smoothstep(.86,.97,N.z)' if variant=='NO_LITTER' else 'smoothstep(.86,.97,N.z)'
        if old.count(token)!=1:raise RuntimeError('Inspected mask expression required')
        code=old.replace(token,'0' if variant=='NO_LITTER' else '1');node.set_editor_property('code',code)
        candidate_signature,candidate=W.graph_proof(N,parent)
        expected=json.loads(json.dumps(graph).replace(source.get_path_name(),parent.get_path_name()))
        next(r for r in expected['nodes'] if r['node']==node.get_path_name())['properties']['code']=code
        if candidate!=expected:raise RuntimeError('Only diagnostic mask expression may change')
        errors=E.recompile_material(parent)
        if errors is None or list(errors):raise RuntimeError('Diagnostic compile failed: '+str(errors))
        if not U.EditorAssetLibrary.save_loaded_asset(parent,False):raise RuntimeError('Diagnostic parent save failed')
        instance=U.EditorAssetLibrary.duplicate_asset(mi.get_path_name(),instance_path)
        E.set_material_instance_parent(instance,parent);E.update_material_instance(instance)
        if not U.EditorAssetLibrary.save_loaded_asset(instance,False):raise RuntimeError('Diagnostic instance save failed')
        N.write(out/(variant+'-graph.json'),candidate)
        packages={}
        for asset in (parent_path,instance_path):
            path='unreal/SeaplaneVR/Content/'+asset.removeprefix('/Game/')+'.uasset';packages[path]=N.sha(N.ROOT/path)
        targets[variant]=dict(material=instance.get_path_name(),graph_signature=candidate_signature,packages=packages,compile_errors=list(errors))
    if W.graph_proof(N,source)[0]!=signature:raise RuntimeError('Original graph changed')
    N.clean_world()
    return dict(result='GROUND_DIAGNOSTICS_PREPARED_UNASSIGNED',targets=targets,source_signature=signature)

def review(N,p,mode,run_id):
    U=N.U
    if getattr(U,KEY,{}).get('active'):raise RuntimeError('Ground diagnostic already active')
    edge=mode.startswith('EDGE')
    prepared=read(OUTPUT/p['edge_prepare_run' if edge else 'prepare_run']/'result.json')
    if prepared['result']!='GROUND_DIAGNOSTICS_PREPARED_UNASSIGNED':raise RuntimeError('Prepared diagnostic required')
    target=prepared['targets']['EDGE' if edge else mode]
    view='whole_island' if mode=='EDGE_AERIAL' else p['view']
    for path,digest in target['packages'].items():
        if N.sha(N.ROOT/path)!=digest:raise RuntimeError('Diagnostic package changed')
    N.clean_world();terrain=read(N.ROOT/'scripts/game'/p['terrain_config']);preserved,before=N.preserve_home(terrain,True)
    mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    if N.sha(mapfile)!=p['expected_map_sha256']:raise RuntimeError('Saved current map required')
    packages=N.packages();original=U.load_asset(p['material']);replacement=U.load_asset(target['material']);bindings=[]
    for row in read(OUTPUT/p['inspection_run']/'terrain-bindings.json'):
        c=U.load_object(None,row['component'])
        for slot in row['materials']:
            if slot['role'].endswith('ground'):
                if c.get_material(slot['slot'])!=original:raise RuntimeError('Original binding required')
                bindings.append((c,slot['slot']))
    if len(bindings)!=17:raise RuntimeError('Exactly17ground slots required')
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    camera=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    out=OUTPUT/run_id;out.mkdir(exist_ok=False)
    r=dict(result='RUNNING',mode=mode,pid=os.getpid(),map_sha256=p['expected_map_sha256'],scope='Finite diagnostic only; seventeen ground bindings restored after actual capture.')
    state=dict(active=True,run=run_id,result=r,handle=None,started=time.perf_counter());setattr(U,KEY,state)
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            for c,slot in bindings:c.set_material(slot,original)
            editor.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game);perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle)
            N.clean_world();preservation,after=N.preserve_home(terrain,True)
            N.module('make_navigation_scene').C.equal(after,before,'Ground diagnostic restoration')
            if preservation!=preserved or N.packages()!=packages or N.sha(mapfile)!=p['expected_map_sha256']:raise RuntimeError('Ground diagnostic preservation failed')
        except Exception:failures.append(traceback.format_exc())
        r.update(result='GROUND_DIAGNOSTIC_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures)
        N.write(out/'result.json',r)
    state['finish']=finish
    try:
        for c,slot in bindings:c.set_material(slot,replacement)
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
        terrain['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views']
        r['capture']=N.capture_view(terrain,out,view)
        def tick(delta):
            if not state['active']:return
            image=out/(view+'.png')
            if image.exists() and image.stat().st_size>0:finish()
            elif time.perf_counter()-state['started']>60:finish('Diagnostic capture watchdog')
        state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
        return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
    except Exception:
        finish(traceback.format_exc());raise

def inspect(N,p,out):
    U=N.U;E=U.MaterialEditingLibrary;N.clean_world()
    terrain=json.loads((N.ROOT/'scripts/game'/p['terrain_config']).read_text())
    canopy=json.loads((N.ROOT/'scripts/game'/p['canopy_config']).read_text())
    pipeline=json.loads((N.ROOT/'scripts/game/new_island_art_pipeline.json').read_text())
    if pipeline['candidate_config']!=p['terrain_config'] or canopy['terrain_config']!=p['terrain_config']:
        raise RuntimeError('Pinned current terrain required')
    mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    if N.sha(mapfile)!=p['expected_map_sha256']:raise RuntimeError('Saved current map required')
    preserved,world=N.preserve_home(terrain,True)
    parent=U.load_asset(p['parent']);mi=U.load_asset(p['material'])
    if not isinstance(mi,U.MaterialInstanceConstant) or mi.get_editor_property('parent')!=parent:raise RuntimeError('Pinned ground instance required')
    signature,graph=N.module('new_island_water_native').graph_proof(N,parent)
    N.write(out/'ground-graph.json',graph)
    R=N.module('probe_production_water');params={}
    for kind in ('scalar','vector','texture'):
        getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
        params[kind]={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
    N.write(out/'ground-parameters.json',params)
    S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);records=[];arrays=[]
    actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if terrain['actor_tag'] in [str(t) for t in a.tags]]
    if len(actors)!=18:raise RuntimeError('Current18terrain actors required')
    for actor in actors:
        c=actor.static_mesh_component;mesh=c.static_mesh
        pose=N.pose(c.get_world_transform())
        # Native section normals have local coordinates. This saved layout has yaw only.
        if max(abs(v-1) for v in pose['scale'])>1e-6 or max(abs(v) for v in pose['quaternion_xyzw'][:2])>1e-6:
            raise RuntimeError('Inspection assumes yaw-only unit-scale terrain')
        row=dict(actor=actor.get_path_name(),component=c.get_path_name(),mesh=mesh.get_path_name(),pose=pose,materials=[],sections=[])
        for index,slot in enumerate(mesh.get_editor_property('static_materials')):
            role=str(slot.get_editor_property('material_slot_name')).lower();material=c.get_material(index)
            row['materials'].append(dict(slot=index,role=role,material=material.get_path_name()))
            if not role.endswith('ground'):continue
            if material!=mi:raise RuntimeError('Ground binding differs')
            for section in range(mesh.get_num_sections(0)):
                if S.get_lod_material_slot(mesh,0,section)!=index:continue
                v,t,n,uv=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)[:4]
                name=mesh.get_name()+'-ground-'+str(section)+'.json.gz'
                payload=dict(vertices_cm=[N.xyz(q) for q in v],triangles=list(t),normals=[N.xyz(q) for q in n],uv=[[q.x,q.y] for q in uv])
                (out/name).write_bytes(gzip.compress(json.dumps(payload).encode()))
                item=dict(file=name,vertices=len(v),triangles=len(t)//3,section=section,slot=index,sha256=N.sha(out/name))
                arrays.append(item);row['sections'].append(item)
        # Inspect only rock triangles touching ground vertices to diagnose slot seams.
        ground_points=set()
        for item in row['sections']:
            payload=json.loads(gzip.decompress((out/item['file']).read_bytes()))
            ground_points.update(tuple(round(x,3) for x in q) for q in payload['vertices_cm'])
        for section in range(mesh.get_num_sections(0)):
            index=S.get_lod_material_slot(mesh,0,section)
            if not row['materials'][index]['role'].endswith('rock'):continue
            v,t,n=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)[:3]
            shared={i for i,q in enumerate(v) if tuple(round(x,3) for x in N.xyz(q)) in ground_points}
            selected=[t[k+j] for k in range(0,len(t),3) if any(t[k+j] in shared for j in range(3)) for j in range(3)]
            if not selected:continue
            ids=sorted(set(selected));remap={q:i for i,q in enumerate(ids)}
            name=mesh.get_name()+'-rock-boundary-'+str(section)+'.json.gz'
            payload=dict(vertices_cm=[N.xyz(v[i]) for i in ids],normals=[N.xyz(n[i]) for i in ids],triangles=[remap[i] for i in selected],shared=[remap[i] for i in shared if i in remap])
            (out/name).write_bytes(gzip.compress(json.dumps(payload).encode()))
            row.setdefault('rock_boundaries',[]).append(dict(file=name,triangles=len(selected)//3,shared=len(payload['shared']),sha256=N.sha(out/name)))
        records.append(row)
    if not arrays:raise RuntimeError('No ground sections')
    N.write(out/'terrain-bindings.json',records);N.write(out/'geometry-files.json',arrays)
    current,after=N.preserve_home(terrain,True)
    N.module('make_navigation_scene').C.equal(after,world,'Read-only current ground inspection')
    if current!=preserved or N.sha(mapfile)!=p['expected_map_sha256']:raise RuntimeError('Read-only preservation failed')
    N.clean_world()
    enums={name:[a for a in dir(getattr(U,name)) if a.isupper()] for name in ('MaterialSamplerType','TextureCompressionSettings','TextureMipGenSettings','TextureAddress')}
    return dict(result='GROUND_STREAK_INSPECT_PASS',preservation=current,graph_signature=signature,sections=len(arrays),capabilities=enums,
                ground_triangles=sum(r['triangles'] for r in arrays),map_sha256=p['expected_map_sha256'],scope=p['intent'])

def main(N,mode,run_id):
    p=json.loads((N.ROOT/'scripts/game/new_island_ground_streak_v1.json').read_text())
    if mode.startswith('RUNTIME_'):return N.module('new_island_ground_feather_review').main(N,mode.removeprefix('RUNTIME_'),run_id,p)
    if mode in ('STATUS','CANCEL'):
        state=getattr(N.U,KEY,{})
        if not state or state['run']!=run_id:raise ValueError('Exact current ground diagnostic required')
        if mode=='CANCEL' and state['active']:state['finish']('Explicit cancel')
        return json.dumps(dict(active=state['active'],result=state['result']['result']))
    if mode in p['runs'] and run_id==p['runs'][mode]:return review(N,p,mode,run_id)
    expected=p['inspection_run'] if mode=='INSPECT' else p['prepare_run'] if mode=='PREPARE' else p['edge_prepare_run'] if mode=='EDGE_PREPARE' else p.get('retention_inspection_run') if mode=='RETAIN_INSPECT' else None
    if not expected or run_id!=expected:raise ValueError('Exact bounded ground operation required')
    out=OUTPUT/run_id;out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        action=inspect if mode=='INSPECT' else prepare if mode=='PREPARE' else N.module('new_island_ground_feather_native').retain_inspect if mode=='RETAIN_INSPECT' else N.module('new_island_ground_feather_native').prepare
        r.update(action(N,p,out));N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

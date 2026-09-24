"""Inspect and correct island-only cliff/ground transitions through Unreal MCP."""
from pathlib import Path
import gzip
import json
import math
import os
import re
import time
import traceback
import shutil

KEY='_island02_water_surface_diagnostic'

def inspect(N,out):
    U=N.U;E=U.MaterialEditingLibrary;S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    N.clean_world()
    p=json.loads((N.ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    preservation,_=N.preserve_home(p,True)
    materials={};geometry=[];bindings=[]
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if p['actor_tag'] not in [str(t) for t in actor.tags]:continue
        c=actor.static_mesh_component;mesh=c.static_mesh
        for index,slot in enumerate(mesh.get_editor_property('static_materials')):
            material=c.get_material(index)
            role=str(slot.get_editor_property('material_slot_name')).lower()
            bindings.append(dict(actor=actor.get_path_name(),mesh=mesh.get_path_name(),slot=index,role=role,material=material.get_path_name()))
            parent=material.get_editor_property('parent') if isinstance(material,U.MaterialInstance) else material
            if parent.get_path_name() not in materials:
                nodes=[]
                for node in E.get_material_expressions(parent):
                    row=dict(name=node.get_name(),kind=node.get_class().get_name(),
                             inputs=[v.get_name() if v else None for v in E.get_inputs_for_material_expression(parent,node)])
                    if isinstance(node,U.MaterialExpressionCustom):row.update(code=str(node.get_editor_property('code')),description=str(node.get_editor_property('description')))
                    if isinstance(node,(U.MaterialExpressionTextureSample,U.MaterialExpressionTextureObject)):
                        texture=node.get_editor_property('texture');row['texture']=texture.get_path_name() if texture else None
                    nodes.append(row)
                materials[parent.get_path_name()]=nodes
            if not role.endswith(('ground','seabed','sand')):continue
            sections=[]
            for section in range(mesh.get_num_sections(0)):
                if S.get_lod_material_slot(mesh,0,section)!=index:continue
                v,t,n,uv=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)[:4]
                row=dict(mesh=mesh.get_path_name(),role=role,section=section,
                    vertices_cm=[N.xyz(q) for q in v],triangles=list(t),normals=[N.xyz(q) for q in n])
                sections.append(row)
                stats=dict(triangles=len(t)//3,steep_faces=0,steep_with_upward_smoothed_normals=0,
                           minimum_z_cm=min(q.z for q in v),maximum_z_cm=max(q.z for q in v))
                for i in range(0,len(t),3):
                    a,b,d=[v[t[i+k]] for k in range(3)]
                    x,y,z=(b.y-a.y)*(d.z-a.z)-(b.z-a.z)*(d.y-a.y),(b.z-a.z)*(d.x-a.x)-(b.x-a.x)*(d.z-a.z),(b.x-a.x)*(d.y-a.y)-(b.y-a.y)*(d.x-a.x)
                    length=math.sqrt(x*x+y*y+z*z)
                    face_z=abs(z)/max(length,1e-12)
                    smoothed=sum(n[t[i+k]].z for k in range(3))/3
                    if face_z<.62:
                        stats['steep_faces']+=1
                        if smoothed>.62:stats['steep_with_upward_smoothed_normals']+=1
                geometry.append(dict(mesh=mesh.get_path_name(),role=role,**stats))
            if sections:
                name=mesh.get_name()+'-'+role+'.json.gz'
                (out/name).write_bytes(gzip.compress(json.dumps(sections).encode()))
    N.write(out/'materials.json',materials);N.write(out/'bindings.json',bindings);N.write(out/'geometry-stats.json',geometry)
    N.clean_world();after,_=N.preserve_home(p,True)
    if after!=preservation:raise RuntimeError('Inspection changed protected scene')
    return dict(result='SURFACE_TRANSITION_INSPECT_PASS',preservation=after,parents=list(materials),section_stats=geometry)


def water_inventory(N,out):
    U=N.U;N.clean_world();rows=[]
    p=json.loads((N.ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    centre=N.local_world(p,[0,160,0])
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        for c in actor.get_components_by_class(U.StaticMeshComponent):
            if not c.static_mesh:continue
            origin,extent,radius=U.SystemLibrary.get_component_bounds(c)
            if abs(origin.x-centre.x)>extent.x+18000 or abs(origin.y-centre.y)>extent.y+18000:continue
            if extent.z>50 or max(extent.x,extent.y)<10000:continue
            row=N.mesh_record(c)
            row.update(actor=actor.get_path_name(),label=actor.get_actor_label(),
                       centre_cm=N.xyz(origin),extent_cm=N.xyz(extent),visible=c.get_editor_property('visible'),
                       hidden_in_game=c.get_editor_property('hidden_in_game'),actor_hidden=actor.is_hidden_ed())
            rows.append(row)
    N.write(out/'flat-surfaces.json',rows)
    preserved,_=N.preserve_home(p,True)
    return dict(result='WATER_SURFACE_INVENTORY_PASS',surfaces=rows,preservation=preserved)


def debug_prepare(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');N.clean_world()
    terrain=json.loads((N.ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    preserved,before=N.preserve_home(terrain,True);water=W.recipe()
    source=U.load_asset(water['candidate_parent']);signature,graph=W.graph_proof(N,source)
    destination='/Game/SeaplaneVR/Islands/Island02/WaterDiagnostic_V1/M_DepthChannels'
    if U.EditorAssetLibrary.does_asset_exist(destination):raise RuntimeError('Fresh isolated diagnostic material required')
    mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),destination)
    if not mat:raise RuntimeError('Diagnostic copy failed')
    nodes={n.get_name():n for n in E.get_material_expressions(mat)}
    customs={str(n.get_editor_property('description')):n for n in nodes.values() if isinstance(n,U.MaterialExpressionCustom)}
    G=N.module('build_forest_floor_materials').Graph;g=G(mat)
    debug=g.custom('Diagnostic only: screen depth, bounded depth, opacity',
        'return float3(saturate(Raw.x/2000),saturate(Bounded.x/2000),saturate(A));',
        dict(Raw=nodes['MaterialExpressionCustom_3'],Bounded=customs['Island02 local column depth'],A=customs['Surface foam coverage']),3)
    one=g.node('Constant',r=1.0)
    for node,prop in [(debug,U.MaterialProperty.MP_EMISSIVE_COLOR),(one,U.MaterialProperty.MP_OPACITY),(one,U.MaterialProperty.MP_REFRACTION)]:
        if not E.connect_material_property(node,'',prop):raise RuntimeError('Diagnostic output connection failed')
    mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT)
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Diagnostic compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Diagnostic save failed')
    if W.graph_proof(N,source)[0]!=signature:raise RuntimeError('Original water changed')
    restored,after=N.preserve_home(terrain,True);N.module('make_navigation_scene').C.equal(after,before,'Unassigned diagnostic preparation')
    N.clean_world();N.write(out/'source-graph.json',graph)
    return dict(result='WATER_DIAGNOSTIC_PREPARED_UNASSIGNED',preservation=restored,material=mat.get_path_name(),
                package_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/WaterDiagnostic_V1/M_DepthChannels.uasset'),
                compile_errors=list(errors),channels='Red=screen vertical depth/20m; green=bounded optical depth/20m; blue=actual opacity. Tonemapped diagnostic only.')


def path_prepare(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');N.clean_world()
    terrain=json.loads((N.ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    preserved,before=N.preserve_home(terrain,True);water=W.recipe()
    source=U.load_asset(water['candidate_parent']);signature,graph=W.graph_proof(N,source)
    parent_path='/Game/SeaplaneVR/Islands/Island02/Water_V4/M_Island02_Water'
    instance_path='/Game/SeaplaneVR/Islands/Island02/Water_V4/MI_Island02_Water'
    if U.EditorAssetLibrary.does_asset_exist(parent_path) or U.EditorAssetLibrary.does_asset_exist(instance_path):raise RuntimeError('Fresh local path candidate required')
    mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),parent_path)
    if not mat:raise RuntimeError('Path parent copy failed')
    node=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Island02 local column depth')
    old=str(node.get_editor_property('code'));token='min(Old.y,depth/cosine)'
    if old.count(token)!=1:raise RuntimeError('Inspected bounded path expression required')
    new=old.replace(token,'Old.y');node.set_editor_property('code',new)
    candidate_signature,candidate=W.graph_proof(N,mat)
    expected=json.loads(json.dumps(graph).replace(source.get_path_name(),mat.get_path_name()))
    next(r for r in expected['nodes'] if r['node']==node.get_path_name())['properties']['code']=new
    if candidate!=expected:raise RuntimeError('Only local optical path clamp may change')
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Path compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Path material save failed')
    mi=U.EditorAssetLibrary.duplicate_asset(water['candidate_material'],instance_path)
    if not mi:raise RuntimeError('Path instance copy failed')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    if not U.EditorAssetLibrary.save_loaded_asset(mi,False):raise RuntimeError('Path instance save failed')
    if W.graph_proof(N,source)[0]!=signature:raise RuntimeError('Source water changed')
    restored,after=N.preserve_home(terrain,True);N.module('make_navigation_scene').C.equal(after,before,'Unassigned path preparation')
    N.clean_world();N.write(out/'source-graph.json',graph);N.write(out/'candidate-graph.json',candidate)
    packages={}
    for asset in [parent_path,instance_path]:
        path='unreal/SeaplaneVR/Content/'+asset.removeprefix('/Game/')+'.uasset';packages[path]=N.sha(N.ROOT/path)
    return dict(result='WATER_PATH_PREPARED_UNASSIGNED',preservation=restored,material=mi.get_path_name(),parent=mat.get_path_name(),
                packages=packages,source_graph_signature=signature,graph_signature=candidate_signature,old_code=old,new_code=new,
                compile_errors=list(errors),scope='Remove only the island optical ray-length cap; retain measured vertical depth, original home branch, all waves, foam, colours and settings. Finite native review still required.')


def path_refine(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');N.clean_world()
    terrain=json.loads((N.ROOT/'scripts/game/new_island_massing_v11.json').read_text());preserved,before=N.preserve_home(terrain,True)
    config=N.ROOT/'scripts/game/new_island_water_path.json';p=json.loads(config.read_text())
    prepared=json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native')/'aaa04-water-path-prepare-1/result.json').read_text())
    for path,digest in prepared['packages'].items():
        if N.sha(N.ROOT/path)!=digest:raise RuntimeError('Exact first path candidate required')
        shutil.copy2(N.ROOT/path,out/Path(path).name)
    mat=U.load_asset(prepared['parent']);signature,graph=W.graph_proof(N,mat)
    if signature!=prepared['graph_signature']:raise RuntimeError('Prepared path graph required')
    nodes={n.get_name():n for n in E.get_material_expressions(mat)}
    custom={str(n.get_editor_property('description')):n for n in nodes.values() if isinstance(n,U.MaterialExpressionCustom)}
    old=custom['Island02 clear lagoon transmission'];uv=custom['Island02 optical atlas world coordinates']
    low,high=p['deep_ray_vertical_fade_cm'];border=json.loads((N.ROOT/'scripts/game/new_island_water_depth.json').read_text())['border_blend_uv']
    code=f'float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));return lerp(A,1,smoothstep({low},{high},Raw.x)*smoothstep(0,{border},edge));'
    G=N.module('build_forest_floor_materials').Graph;g=G(mat)
    fix=g.custom('Island02 deep ray extinction',code,dict(A=old,Raw=nodes['MaterialExpressionCustom_3'],UV=uv),1)
    downstream=[custom['Coverage-weighted water and foam colour'],custom['Surface foam coverage']]
    for n in downstream:g.link(fix,n,'A')
    new_signature,after=W.graph_proof(N,mat);by_name={r['node']:r for r in after['nodes']}
    for row in graph['nodes']:
        expected=row
        if row['node'] in [n.get_path_name() for n in downstream]:expected=json.loads(json.dumps(row).replace(old.get_path_name(),fix.get_path_name()))
        if expected!=by_name[row['node']]:raise RuntimeError('Unexpected deep-path graph change')
    if len(after['nodes'])!=len(graph['nodes'])+1 or after['outputs']!=graph['outputs'] or after['settings']!=graph['settings']:raise RuntimeError('Only one local extinction node and two links allowed')
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Deep path compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Deep path save failed')
    p.update(stage='PREPARED_UNASSIGNED',candidate_parent=prepared['parent'],candidate_material=prepared['material'],graph_signature=new_signature,
             source_graph_signature=prepared['source_graph_signature'],path_code=prepared['new_code'],extinction_code=code,packages={path:N.sha(N.ROOT/path) for path in prepared['packages']})
    N.write(config,p);N.write(out/'source-graph.json',graph);N.write(out/'candidate-graph.json',after)
    restored,world_after=N.preserve_home(terrain,True);N.module('make_navigation_scene').C.equal(world_after,before,'Unassigned path refinement');N.clean_world()
    return dict(result='WATER_PATH_REFINED_UNASSIGNED',preservation=restored,compile_errors=list(errors),**p)


def water_hide(N,run_id,refraction_off=False,reflection_off=False,depth_debug=False,path_trial=False,whole=False,view_override=None):
    U=N.U
    if getattr(U,KEY,{}).get('active'):raise RuntimeError('Water diagnostic already active')
    root=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
    inspected=json.loads((root/'aaa03-shore-surface-inspect-1/result.json').read_text())
    if inspected['pid']!=os.getpid() or inspected['result']!='WATER_SURFACE_INVENTORY_PASS':raise RuntimeError('Same-editor water inspection required')
    row=next(v for v in inspected['surfaces'] if v['label']=='GEN_Sea')
    c=U.load_object(None,row['path'])
    if N.mesh_record(c)['materials']!=row['materials'] or not c.get_editor_property('visible') or c.get_editor_property('hidden_in_game'):
        raise RuntimeError('Inspected visible water plane required')
    original_material=c.get_material(0)
    debug_material=None
    if depth_debug:
        prepared=json.loads((root/'aaa03-shore-depth-prepare-1/result.json').read_text())
        if prepared['result']!='WATER_DIAGNOSTIC_PREPARED_UNASSIGNED':raise RuntimeError('Prepared diagnostic required')
        debug_material=U.load_asset(prepared['material'])
    if path_trial:
        refined=root/'aaa04-water-path-refine-1/result.json'
        prepared=json.loads((refined if refined.exists() else root/'aaa04-water-path-prepare-1/result.json').read_text())
        if prepared['result'] not in ('WATER_PATH_PREPARED_UNASSIGNED','WATER_PATH_REFINED_UNASSIGNED'):raise RuntimeError('Prepared path trial required')
        for file,digest in prepared['packages'].items():
            if N.sha(N.ROOT/file)!=digest:raise RuntimeError('Path trial package changed')
        debug_material=U.load_asset(prepared.get('candidate_material',prepared.get('material')))
    N.clean_world();p=json.loads((N.ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    preservation,before=N.preserve_home(p,True)
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    original=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
    throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvar='r.ReflectionEnvironment' if reflection_off else 'r.RefractionQuality'
    cvar_off=refraction_off or reflection_off
    original_cvar=U.SystemLibrary.get_console_variable_int_value(cvar)
    if cvar_off and original_cvar!=(1 if reflection_off else 2):raise RuntimeError('Inspected normal rendering quality required')
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';map_sha=N.sha(map_file)
    out=root/run_id;out.mkdir(exist_ok=False)
    (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    r=dict(result='RUNNING',pid=os.getpid(),component=row['path'],scope='Temporary rendering diagnostic only; no water or terrain asset edit',
           hidden_components=0 if cvar_off or debug_material else 1,disabled_cvar=cvar if cvar_off else None,depth_debug=depth_debug,path_trial=path_trial,
           original_cvar=original_cvar,map_sha256=map_sha,helper_sha256=N.sha(Path(__file__)))
    state=dict(active=True,run=run_id,out=out,result=r,handle=None,started=time.perf_counter())
    setattr(U,KEY,state)
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            c.set_visibility(True,False);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game)
            if debug_material:c.set_material(0,original_material)
            if cvar_off:
                U.SystemLibrary.execute_console_command(N.clean_world(),cvar+' '+str(original_cvar))
                if U.SystemLibrary.get_console_variable_int_value(cvar)!=original_cvar:raise RuntimeError('Rendering CVar restoration differs')
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle)
            N.clean_world();restored,after=N.preserve_home(p,True)
            N.module('make_navigation_scene').C.equal(after,before,'Water visibility diagnostic restoration')
            if restored!=preservation or N.sha(map_file)!=map_sha:raise RuntimeError('Water diagnostic changed saved state')
            (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
        except Exception:failures.append(traceback.format_exc())
        r.update(result='WATER_VIS_DIAGNOSTIC_RESTORED' if not error and not failures else 'FAIL',
                 error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'])
        N.write(out/'result.json',r)
    state['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
        if cvar_off:
            U.SystemLibrary.execute_console_command(N.clean_world(),cvar+' 0')
            if U.SystemLibrary.get_console_variable_int_value(cvar)!=0:raise RuntimeError('Rendering diagnostic not applied')
        elif debug_material:c.set_material(0,debug_material)
        else:c.set_visibility(False,False)
        p['review_cameras_local_m']=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
        view='cliff_crown_transition' if (cvar_off or debug_material) and not whole else 'whole_island'
        if view_override:view=view_override
        r['capture']=N.module('new_island_water_native').home_view(N,out) if view=='home_water' else N.capture_view(p,out,view)
        def tick(delta):
            if not state['active']:return
            elapsed=time.perf_counter()-state['started']
            image=out/(view+'.png')
            if image.exists() and image.stat().st_size>0:finish()
            elif elapsed>30:finish('Capture watchdog expired')
        state['handle']=U.register_slate_post_tick_callback(tick)
        N.write(out/'result.json',r)
        return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
    except Exception:
        finish(traceback.format_exc());raise


def main(N,mode,run_id):
    if mode in ('WATER_STATUS','WATER_CANCEL'):
        state=getattr(N.U,KEY,{})
        if not state or state['run']!=run_id:raise RuntimeError('Exact current diagnostic required')
        if mode=='WATER_CANCEL' and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['result']['result']))
    if mode=='WATER_HIDE' and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return water_hide(N,run_id)
    if mode=='REFRACTION_OFF' and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return water_hide(N,run_id,True)
    if mode=='REFLECTION_OFF' and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return water_hide(N,run_id,False,True)
    if mode=='DEPTH_DEBUG' and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return water_hide(N,run_id,False,False,True)
    if mode in ('PATH_CLOSE','PATH_WHOLE') and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return water_hide(N,run_id,path_trial=True,whole=mode=='PATH_WHOLE')
    if mode in ('PATH_ENTRANCE','PATH_HOME') and re.fullmatch(r'[a-z0-9-]{1,70}',run_id):return water_hide(N,run_id,path_trial=True,view_override='home_water' if mode=='PATH_HOME' else 'entrance_taxi')
    if mode not in ('INSPECT','WATER_INSPECT','DEPTH_PREPARE','PATH_PREPARE','PATH_REFINE') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared surface transition operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        r.update({'INSPECT':inspect,'WATER_INSPECT':water_inventory,'DEPTH_PREPARE':debug_prepare,'PATH_PREPARE':path_prepare,'PATH_REFINE':path_refine}[mode](N,out));N.write(out/'result.json',r)
        return json.dumps({k:v for k,v in r.items() if k!='section_stats'})
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

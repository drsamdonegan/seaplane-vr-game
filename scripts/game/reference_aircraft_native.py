"""Serial Unreal MCP import and aircraft-only integration into the current saved map.

The existing map is inspected in this editor lifetime. No historical map is copied
over environment work. Assets use a new versioned directory and the existing
aircraft's cockpit/input anchors remain in their proven local coordinate frame.
"""
from pathlib import Path
import copy, hashlib, importlib.util, json, os, re, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2];P=json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text());OUT=ROOT/P['output'];DEST=P['destination'];MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
STATE=ROOT/'gates/reference-aircraft-state.json'
ALIASES={'FloatFittingsL':'StrutL1','FloatFittingsR':'StrutR1','WindscreenGlass':'StrutL2'}
HIDE=['StrutL3','StrutR2','StrutR3','PropDisc']
ANCHORS=['seat_base_in_physics','seat_eye_in_physics','stick_grip_in_physics','throttle_grip_in_physics','approach_in_physics','exit_left_in_physics','exit_right_in_physics']

def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def canonical(value):
    # Some engine struct reprs include a process-local address. Preserve their
    # actual values while allowing an exact saved-world comparison after restart.
    if isinstance(value,dict):return {k:canonical(v) for k,v in value.items()}
    if isinstance(value,list):return [canonical(v) for v in value]
    if isinstance(value,str) and value.startswith("<Struct '"):return re.sub(r'\(0x[0-9a-fA-F]+\)', '(native)',value)
    return value
def module(name,file):s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
T=module('_reference_import','import_journey_traversal.py');N=module('_reference_world','make_navigation_scene.py');O=module('_reference_observer','assign_production_cockpit.py');D=module('_reference_design','mass_properties/unreal_mass.py')
E=U.MaterialEditingLibrary
def save(asset):assert U.EditorAssetLibrary.save_loaded_asset(asset,False),'Explicit asset save failed: '+asset.get_path_name()
def packages():return {f.relative_to(ROOT/'unreal/SeaplaneVR/Content').as_posix():sha(f) for f in (ROOT/'unreal/SeaplaneVR/Content').rglob('*') if f.suffix in ['.uasset','.umap']}
def planes():
    matches=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if isinstance(a,U.SeaplaneJourneyAircraft)];assert len(matches)==1;return matches[0]
def comp(actor,name):
    rows=[c for c in actor.get_components_by_class(U.SceneComponent) if c.get_name()==name];assert len(rows)==1,'Exact component required '+name;return rows[0]
def anchors(actor):return {name:N.A.transform(actor.get_editor_property(name)) for name in ANCHORS}
def data():return U.load_asset(DEST+'/DA_ReferenceAircraft')
def material(kind='Surface'):return U.load_asset(DEST+'/M_Reference_'+kind)

def texture_import(replace=False):
    facts={}
    for kind in ['Base','ORM','Normal']:
        name='T_Reference_'+kind;assert U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name)==replace,'Unexpected existing texture'
        task=U.AssetImportTask();task.filename=str(OUT/(name+'.png'));task.destination_path=DEST;task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=replace;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;t=U.load_asset(task.imported_object_paths[0]);assert t.get_name()==name
        for key,value in dict(srgb=kind=='Base',compression_settings=U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_BC7,flip_green_channel=kind=='Normal',virtual_texture_streaming=False).items():t.set_editor_property(key,value)
        save(t);facts[kind]=dict(size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb'),normal_green_flipped=t.get_editor_property('flip_green_channel'));assert facts[kind]['size']==[P['atlas_size']]*2
    return facts

def materials():
    facts={}
    for kind in ['Surface','Glass']:
        assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_Reference_'+kind)
        mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_Reference_'+kind,DEST,U.Material,U.MaterialFactoryNew());assert mat
        mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_DEFAULT_LIT)
        if kind=='Surface':
            for i,channel in enumerate(['Base','ORM','Normal']):
                n=E.create_material_expression(mat,U.MaterialExpressionTextureSample,-420,i*220);n.set_editor_property('texture',U.load_asset(DEST+'/T_Reference_'+channel));n.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_COLOR if channel=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL if channel=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
                for pin,prop in ([('RGB','BASE_COLOR')] if channel=='Base' else [('RGB','NORMAL')] if channel=='Normal' else [('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]):assert E.connect_material_property(n,pin,getattr(U.MaterialProperty,'MP_'+prop))
        else:
            mat.set_editor_property('blend_mode',U.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('two_sided',True)
            n=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector,-400,0);n.set_editor_property('constant',U.LinearColor(.32,.48,.5,1));assert E.connect_material_property(n,'',U.MaterialProperty.MP_BASE_COLOR)
            for i,(name,value) in enumerate([('OPACITY',.16),('ROUGHNESS',.2),('SPECULAR',.5)]):
                n=E.create_material_expression(mat,U.MaterialExpressionConstant,-400,150+i*100);n.set_editor_property('r',value);assert E.connect_material_property(n,'',getattr(U.MaterialProperty,'MP_'+name))
        errors=E.recompile_material(mat);assert errors is not None and not list(errors),'Material compile failed '+str(errors);save(mat);facts[kind]=dict(compile_errors=list(errors),asset=mat.get_path_name())
    return facts

def import_mesh(row,collision=False,replace=False):
    name=row['name'];exists=U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name);assert exists==replace,'Unexpected existing mesh '+name
    file=OUT/(name+'.fbx');override,settings=T.pipeline(file);T.common.enable_interchange_fbx()
    task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=replace;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1,task.imported_object_paths;mesh=U.load_asset(task.imported_object_paths[0]);assert isinstance(mesh,U.StaticMesh) and mesh.get_name()==name
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);b=sub.get_lod_build_settings(mesh,0)
    for key,value in dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False).items():b.set_editor_property(key,value)
    sub.set_lod_build_settings(mesh,0,b)
    if collision:
        body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    else:
        mesh.set_material(0,material(row['material']));sub.enable_section_collision(mesh,False,0,0)
        if row['part']=='Hull':
            sock=U.new_object(U.StaticMeshSocket,outer=mesh);sock.set_editor_property('socket_name','MooringSocket');sock.set_editor_property('relative_location',U.Vector(300,0,-52));sock.set_editor_property('relative_rotation',U.Rotator());sock.set_editor_property('relative_scale',U.Vector(1,1,1));mesh.add_socket(sock)
    save(mesh);return mesh_facts(row,collision)

def mesh_facts(row,collision=False):
    mesh=U.load_asset(DEST+'/'+row['name']);assert isinstance(mesh,U.StaticMesh);bounds=T.common.mesh_bounds(mesh);facts=T.common.collision_facts(mesh)
    assert not mesh.get_editor_property('nanite_settings').get_editor_property('enabled')
    if collision:assert facts['convex_count']==facts['simple_count']==row['convex_count'] and 'USE_SIMPLE_AS_COMPLEX' in facts['complexity'].upper()
    else:
        assert mesh.get_material(0)==material(row['material']) and mesh.get_num_sections(0)==1 and facts['simple_count']==0
        assert mesh.get_num_triangles(0)==row['triangles'],(row['part'],mesh.get_num_triangles(0),row['triangles'])
        for key,wanted in zip(['min_cm','max_cm'],row['bounds_unreal_cm']):assert max(abs(a-b) for a,b in zip(bounds[key],wanted))<.05,(row['name'],bounds,wanted)
    return dict(asset=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),bounds=bounds,collision=facts)

def build_data(actor,replace=False):
    assert U.EditorAssetLibrary.does_asset_exist(DEST+'/DA_ReferenceAircraft')==replace;old=actor.get_editor_property('data');original=D.design(old);asset=data() if replace else U.EditorAssetLibrary.duplicate_loaded_asset(old,DEST+'/DA_ReferenceAircraft');assert asset
    if replace:assert old==asset, 'Only the inspected reference aircraft may be revised'
    physics=read(OUT/'physics.json');assert physics['result']=='PASS';asset.set_editor_property('physics_collision_mesh',U.load_asset(DEST+'/SM_Reference_Traversal'));asset.set_editor_property('buoyancy_geometry_version',1);asset.set_editor_property('buoyancy_vertices_m',[U.Vector(*v) for v in physics['vertices_m']]);asset.set_editor_property('buoyancy_triangles',[U.IntVector(*v) for v in physics['triangles']]);asset.set_editor_property('propeller_station_m',U.Vector(*physics['propeller_station_m']));asset.set_editor_property('hull_half_extent_m',U.Vector(4.15,5.25,1.98))
    mass=asset.get_editor_property('mass_properties');mass.set_editor_property('enabled',True);mass.set_editor_property('reference_mass_kg',physics['mass_kg']);mass.set_editor_property('center_of_mass_body_m',U.Vector(*physics['center_of_mass_body_m']));mass.set_editor_property('principal_inertia_kgm2',U.Vector(*physics['principal_inertia_kgm2']));q=U.Quat()
    for k,v in zip(['x','y','z','w'],physics['principal_axes_body']):q.set_editor_property(k,v)
    mass.set_editor_property('principal_axes_body',q);asset.set_editor_property('mass_properties',mass);panels=[]
    for row in physics['water_panels']:
        panel=U.SeaplaneWaterPanel()
        for key,value in row.items():panel.set_editor_property(key,U.Vector(*value) if isinstance(value,list) else value)
        panels.append(panel)
    asset.set_editor_property('water_panels',panels);save(asset);after=D.design(asset);allowed={'physics_collision_mesh','buoyancy_geometry_version','buoyancy_vertices_m','buoyancy_triangles','propeller_station_m','hull_half_extent_m','mass_properties','water_panels'};assert {k:v for k,v in after.items() if k not in allowed}=={k:v for k,v in original.items() if k not in allowed};return dict(original=original,derived=after)

def bind(actor,manifest):
    protected=anchors(actor);cockpit={name:N.observe_component(U,comp(actor,name),{'hidden':False},{'instance_settings':{}}) for name in P['cockpit_parts']};body=actor.get_editor_property('physics_body');actor.modify()
    actor.set_editor_property('data',data());actor.set_editor_property('mooring_socket_in_physics',U.Transform(location=U.Vector(300,0,-52)))
    physics=read(OUT/'physics.json');where=actor.get_actor_location();where.z=physics['initial_height_cm'];rotation=actor.get_actor_rotation();rotation.pitch=physics['initial_pitch_degrees'];actor.set_actor_location_and_rotation(where,rotation,False,True)
    for row in manifest['parts']:
        c=comp(actor,ALIASES.get(row['part'],row['part']));assert isinstance(c,U.StaticMeshComponent) and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION;c.modify();c.set_static_mesh(U.load_asset(DEST+'/'+row['name']));c.set_editor_property('override_materials',[]);c.set_material(0,material(row['material']))
    query=actor.get_editor_property('traversal_collision');query.modify();query.set_static_mesh(U.load_asset(DEST+'/SM_Reference_Traversal'));query.set_editor_property('relative_location',U.Vector());query.set_editor_property('relative_rotation',U.Rotator());query.set_editor_property('relative_scale3d',U.Vector(1,1,1))
    # Finish all mesh/material assignments before setting the persisted pivots:
    # an assignment may reconstruct other Blueprint components from their templates.
    for row in manifest['parts']:
        c=comp(actor,ALIASES.get(row['part'],row['part']));c.modify()
        # Editor property writes register persistent instance overrides. Runtime
        # SetRelativeTransform alone can be reset by later construction reruns.
        c.set_editor_property('relative_location',U.Vector(*row['pivot_unreal_cm']));c.set_editor_property('relative_rotation',U.Rotator());c.set_editor_property('relative_scale3d',U.Vector(1,1,1));c.set_editor_property('visible',True);c.set_editor_property('hidden_in_game',False)
        if row['material']=='Glass':c.set_cast_shadow(False)
    for name in HIDE:c=comp(actor,name);c.modify();c.set_visibility(False,False);c.set_hidden_in_game(True,False)
    assert anchors(actor)==protected
    # World poses move with the new floating height; local cockpit parts stay exact.
    for name,before in cockpit.items():
        after=N.observe_component(U,comp(actor,name),{'hidden':False},{'instance_settings':{}})
        assert {k:v for k,v in before.items() if k!='world_transform'}=={k:v for k,v in after.items() if k!='world_transform'},'Protected cockpit changed '+name
    assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level(),'Explicit map save failed'
    for row in manifest['parts']:
        c=comp(actor,ALIASES.get(row['part'],row['part']));actual=c.get_relative_transform().translation;assert max(abs(a-b) for a,b in zip([actual.x,actual.y,actual.z],row['pivot_unreal_cm']))<.001,'Persistent pivot differs '+row['part']
    return dict(anchors=anchors(actor),height_cm=where.z,pitch_degrees=rotation.pitch,data=data().get_path_name())

def main(mode,run_id):
    assert mode in ['INSPECT','TEXTURES','MATERIALS','MESHES','COLLISION','DATA','REVISE_FLOATS','REVISE_NOSE','FIT_COCKPIT','FIT_COCKPIT_BIND','REFRESH_FINISH','BIND','AUDIT','CHECK','VIEW','SIDE_VIEW','COCKPIT_VIEW','PILOT_VIEW'] and re.fullmatch('[a-zA-Z0-9_-]{1,80}',run_id)
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False);report=dict(mode=mode,result='FAIL',pid=os.getpid())
    try:
        assert Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong loaded project'
        # Reimporting a mesh can mark its referencing map dirty without changing
        # actor state. BIND still compares every other actor before saving it.
        if mode=='BIND':assert set(O.dirty_package_names(U)) <= {MAP}, 'Unrelated unsaved work'
        else:N.clean(U)
        assert N.world(U).get_outermost().get_path_name()==MAP
        actor=planes();before=canonical(O.observe(U,N));write(run/'world-before.json',before);manifest=read(OUT/'manifest.json');assert all(sha(OUT/name)==value for name,value in manifest['files'].items()),'Export source changed after manifest'
        if mode=='INSPECT':
            state=dict(actor=actor.get_path_name(),baseline_world=str(run/'world-before.json'),baseline_packages=packages(),anchors=anchors(actor),manifest_sha256=sha(OUT/'manifest.json'),stage='INSPECTED',data_source=actor.get_editor_property('data').get_path_name());write(STATE,state);write(run/'data-before.json',D.design(actor.get_editor_property('data')));report.update(aircraft=state['actor'],anchors=state['anchors'],existing_assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False)),overlap_api=U.SystemLibrary.component_overlap_components.__doc__)
        else:
            state=read(STATE);assert state['actor']==actor.get_path_name() and state['manifest_sha256']==sha(OUT/'manifest.json');assert anchors(actor)==state['anchors'];baseline=canonical(read(Path(state['baseline_world'])))
            assert {k:v for k,v in before['actors'].items() if k!=state['actor']}=={k:v for k,v in baseline['actors'].items() if k!=state['actor']},'Environment changed since this editor inspection'
            if mode=='TEXTURES':report['textures']=texture_import()
            elif mode=='REFRESH_FINISH':
                assert actor.get_editor_property('data')==data()
                report['texture_before']={kind:dict(asset=U.load_asset(DEST+'/T_Reference_'+kind).get_path_name(),srgb=U.load_asset(DEST+'/T_Reference_'+kind).get_editor_property('srgb')) for kind in ['Base','ORM','Normal']};write(run/'texture-before.json',report['texture_before']);report['textures']=texture_import(True)
            elif mode=='MATERIALS':report['materials']=materials()
            elif mode=='MESHES':report['meshes']=[import_mesh(row) for row in manifest['parts']]
            elif mode=='COLLISION':report['collision']=import_mesh(read(OUT/'collision.json'),True)
            elif mode=='DATA':report['data']=build_data(actor);write(run/'data-after.json',report['data']['derived'])
            elif mode=='REVISE_FLOATS':
                rows=[row for row in manifest['parts'] if row['part'] in ['FloatL','FloatR']];assert len(rows)==2
                report['mesh_before']={row['name']:dict(bounds=T.common.mesh_bounds(U.load_asset(DEST+'/'+row['name'])),collision=T.common.collision_facts(U.load_asset(DEST+'/'+row['name']))) for row in rows+[read(OUT/'collision.json')]}
                write(run/'mesh-before.json',report['mesh_before']);write(run/'data-before.json',D.design(data()))
                report['texture_before']={kind:dict(asset=U.load_asset(DEST+'/T_Reference_'+kind).get_path_name(),srgb=U.load_asset(DEST+'/T_Reference_'+kind).get_editor_property('srgb')) for kind in ['Base','ORM','Normal']};write(run/'texture-before.json',report['texture_before']);report['textures']=texture_import(True)
                report['meshes']=[import_mesh(row,replace=True) for row in rows];report['collision']=import_mesh(read(OUT/'collision.json'),True,True)
                report['data']=build_data(actor,True);write(run/'data-after.json',report['data']['derived'])
            elif mode=='REVISE_NOSE':
                parts=['Hull','FloatL','FloatR','FloatFittingsL','FloatFittingsR','FloatStrutL','FloatStrutR','Pylon']
                rows=[row for row in manifest['parts'] if row['part'] in parts];assert len(rows)==len(parts)
                report['mesh_before']={row['name']:dict(bounds=T.common.mesh_bounds(U.load_asset(DEST+'/'+row['name'])),collision=T.common.collision_facts(U.load_asset(DEST+'/'+row['name']))) for row in rows+[read(OUT/'collision.json')]}
                write(run/'mesh-before.json',report['mesh_before']);write(run/'data-before.json',D.design(data()))
                report['meshes']=[import_mesh(row,replace=True) for row in rows]
                report['collision']=import_mesh(read(OUT/'collision.json'),True,True)
                report['data']=build_data(actor,True);write(run/'data-after.json',report['data']['derived'])
            elif mode=='FIT_COCKPIT':
                rows=[row for row in manifest['parts'] if row['part'] in ['Hull','Windscreen','WindscreenGlass']];assert len(rows)==3
                report['mesh_before']={row['name']:dict(bounds=T.common.mesh_bounds(U.load_asset(DEST+'/'+row['name'])),collision=T.common.collision_facts(U.load_asset(DEST+'/'+row['name']))) for row in rows}
                protected_data=D.design(data());protected_contacts=sha(ROOT/'unreal/SeaplaneVR/Content'/((DEST+'/SM_Reference_Traversal').removeprefix('/Game/')+'.uasset'))
                report['textures']=texture_import(True)
                report['meshes']=[import_mesh(row,replace=True) for row in rows]
                assert protected_data==D.design(data())
                assert protected_contacts==sha(ROOT/'unreal/SeaplaneVR/Content'/((DEST+'/SM_Reference_Traversal').removeprefix('/Game/')+'.uasset'))
                report['physics_and_contacts_exact']=True
            elif mode=='FIT_COCKPIT_BIND':
                # Visual reimports need no gameplay rebind. Retain even redundant
                # saved material overrides, which SetMaterial can otherwise clear.
                original=baseline['actors'][state['actor']]['components']
                for row in manifest['parts']:
                    c=comp(actor,ALIASES.get(row['part'],row['part']));expected=original[c.get_path_name()]
                    assert before['actors'][state['actor']]['components'][c.get_path_name()]['materials']==expected['materials']
                    c.modify();c.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in expected['override_materials']])
                assert canonical(O.observe(U,N))==baseline,'Cockpit fit changed saved gameplay state'
                assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level()
                state['stage']='BOUND';state['bound_world']=str(run/'world-after.json');write(STATE,state)
                report['world_and_aircraft_state_exact']=True
            elif mode=='BIND':report['binding']=bind(actor,manifest);state['stage']='BOUND';state['bound_world']=str(run/'world-after.json');write(STATE,state)
            elif mode=='AUDIT':
                report['meshes']=[mesh_facts(row) for row in manifest['parts']];report['collision']=mesh_facts(read(OUT/'collision.json'),True);report['data']=D.design(data());assert state['stage']=='BOUND' and actor.get_editor_property('data')==data()
                assert before==canonical(read(Path(state['bound_world']))),'Saved aircraft component state differs'
            elif mode=='CHECK':
                query=actor.get_editor_property('traversal_collision');types=[getattr(U.ObjectTypeQuery,'OBJECT_TYPE_QUERY'+str(i)) for i in range(1,7)];hits=U.SystemLibrary.component_overlap_components(query,query.get_world_transform(),types,U.PrimitiveComponent,[actor]) or []
                report['berth_overlaps']=[dict(component=h.get_path_name(),profile=str(h.get_collision_profile_name()),object_type=str(h.get_collision_object_type())) for h in hits]
            elif mode in ['VIEW','SIDE_VIEW','COCKPIT_VIEW','PILOT_VIEW']:
                eye_local,target_local={'VIEW':((800,-1000,430),(0,0,10)),'SIDE_VIEW':((0,-1200,10),(0,0,10)),'COCKPIT_VIEW':((350,-320,265),(118,0,52)),'PILOT_VIEW':((85,0,108),(220,0,62))}[mode]
                world=actor.get_actor_transform();eye=U.MathLibrary.transform_location(world,U.Vector(*eye_local));target=U.MathLibrary.transform_location(world,U.Vector(*target_local));U.EditorLevelLibrary.set_level_viewport_camera_info(eye,U.MathLibrary.find_look_at_rotation(eye,target));U.get_editor_subsystem(U.LevelEditorSubsystem).editor_set_game_view(True)
        after=canonical(O.observe(U,N));write(run/'world-after.json',after);assert {k:v for k,v in before['actors'].items() if k!=actor.get_path_name()}=={k:v for k,v in after['actors'].items() if k!=actor.get_path_name()},'Unrelated scene mutation'
        if mode not in ['BIND','FIT_COCKPIT_BIND','VIEW','SIDE_VIEW','COCKPIT_VIEW','PILOT_VIEW']:assert before==after,'Unexpected scene mutation during asset operation'
        if mode in ['REVISE_FLOATS','REVISE_NOSE','FIT_COCKPIT','REFRESH_FINISH'] and O.dirty_package_names(U):
            assert set(O.dirty_package_names(U))=={MAP};assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level()
        N.clean(U);current=packages();allowed_prefix=DEST.removeprefix('/Game/')+'/';changed=[k for k,v in current.items() if state['baseline_packages'].get(k)!=v];assert all(k.startswith(allowed_prefix) or k==MAP.removeprefix('/Game/')+'.umap' for k in changed),'Unrelated package change'
        assert all(k in current for k in state['baseline_packages']),'Unexpected deleted package';report.update(result='PASS',changed_packages=changed,actors=len(after['actors']));write(run/'packages.json',current)
    except Exception as error:report.update(error=str(error),traceback=traceback.format_exc())
    write(run/'result.json',report);assert report['result']=='PASS',report.get('error','Operation failed')+'; '+str(run/'result.json');return json.dumps(dict(result=report['result'],mode=mode,receipt=str(run/'result.json')))

"""Serial Unreal MCP workshop import/author/review; never edits the island map."""
import importlib.util,json,math,traceback,re
from pathlib import Path
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
C=json.loads((ROOT/'scripts/game/repair_prototype.json').read_text())
OUT=Path(C['source']);DEST=C['destination'];MAP=C['map']
E=U.MaterialEditingLibrary

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(asset):assert U.EditorAssetLibrary.save_loaded_asset(asset,False),asset.get_path_name()
def current():return U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
def actors():return U.get_editor_subsystem(U.EditorActorSubsystem)
def inspect():
    return {'map':current().get_path_name(),'actors':[{'label':a.get_actor_label(),'class':a.get_class().get_name()} for a in actors().get_all_level_actors()],
            'selected':[a.get_actor_label() for a in actors().get_selected_level_actors()],
            'dirty':[p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())],
            'workshop_exists':U.EditorAssetLibrary.does_asset_exist(MAP),'assets':list(U.EditorAssetLibrary.list_assets(DEST,True,False))}

def presentation_inspect():
    result=[]
    for a in actors().get_all_level_actors():
        if isinstance(a,(U.Light,U.TextRenderActor,U.SeaplaneMaintenanceBay)):
            row={'label':a.get_actor_label(),'pose':str(a.get_actor_transform())}
            for c in a.get_components_by_class(U.TextRenderComponent):
                row['text']={'pose':str(c.get_world_transform()),'value':str(c.get_editor_property('text')),'material':str(c.get_editor_property('text_material'))}
            result.append(row)
    return result
def material(name,color,metallic=0,roughness=.6):
    path=DEST+'/M_Repair_'+name
    if U.EditorAssetLibrary.does_asset_exist(path):return U.load_asset(path)
    m=U.AssetToolsHelpers.get_asset_tools().create_asset('M_Repair_'+name,DEST,U.Material,U.MaterialFactoryNew())
    n=E.create_material_expression(m,U.MaterialExpressionConstant3Vector,-400,0)
    n.set_editor_property('constant',U.LinearColor(*color,1));assert E.connect_material_property(n,'',U.MaterialProperty.MP_BASE_COLOR)
    for i,(prop,value) in enumerate((('METALLIC',metallic),('ROUGHNESS',roughness))):
        n=E.create_material_expression(m,U.MaterialExpressionConstant,-400,100+i*100);n.set_editor_property('r',value)
        assert E.connect_material_property(n,'',getattr(U.MaterialProperty,'MP_'+prop))
    errors=E.recompile_material(m);assert errors is not None and not list(errors),list(errors);save(m);return m
def imports():
    assert not U.EditorAssetLibrary.list_assets(DEST,True,False),'Use a new revision rather than overwriting imported prototype assets'
    finishes={
     'red':([.28,.012,.007],.25,.43),'alloy':([.28,.30,.31],.85,.4),'steel':([.075,.085,.095],.9,.35),
     'rubber':([.012,.016,.014],0,.72),'ceramic':([.74,.71,.61],0,.32),'fouled':([.052,.044,.030],.1,.83),
     'brass':([.34,.21,.06],.8,.35),'green':([.06,.22,.09],.15,.5),
     'floor':([.12,.14,.15],0,.84),'wood':([.16,.085,.03],0,.72),'board':([.016,.032,.026],0,.78)}
    mats={name:material(name,*values) for name,values in finishes.items()}
    importer=module('_repair_import',ROOT/'scripts/game/import_journey_traversal.py');importer.common.enable_interchange_fbx()
    manifest=json.loads((OUT/'manifest.json').read_text());result=[]
    for row in manifest['parts']:
        override,_=importer.pipeline(OUT/row['file'])
        task=U.AssetImportTask();task.filename=str(OUT/row['file']);task.destination_path=DEST;task.destination_name=row['asset']
        task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1,task.imported_object_paths
        mesh=U.load_asset(task.imported_object_paths[0]);assert isinstance(mesh,U.StaticMesh)
        slots=mesh.get_editor_property('static_materials')
        for i,slot in enumerate(slots):
            role=str(slot.get_editor_property('imported_material_slot_name')).removeprefix('WB_')
            if role not in mats:role=str(slot.get_editor_property('material_slot_name')).removeprefix('WB_')
            assert role in mats,(row['asset'],i,role);mesh.set_material(i,mats[role])
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);sub.remove_collisions(mesh)
        settings=sub.get_lod_build_settings(mesh,0)
        settings.set_editor_property('recompute_normals',False);settings.set_editor_property('recompute_tangents',False)
        settings.set_editor_property('generate_lightmap_u_vs',False);sub.set_lod_build_settings(mesh,0,settings)
        save(mesh);assert mesh.get_num_triangles(0)==row['triangles'],(row['asset'],mesh.get_num_triangles(0),row['triangles'])
        result.append({'asset':mesh.get_path_name(),'triangles':mesh.get_num_triangles(0),'bounds':importer.common.mesh_bounds(mesh)})
    return result
def spawn(cls,name,p=(0,0,0),rot=None):
    a=actors().spawn_actor_from_class(cls,U.Vector(*p),rot or U.Rotator());assert a;a.set_actor_label(name);return a
def mesh_actor(name,mesh,p,scale=(1,1,1),mat=None,collision=False):
    a=spawn(U.StaticMeshActor,name,p);c=a.static_mesh_component;c.set_static_mesh(U.load_asset(mesh) if isinstance(mesh,str) else mesh)
    c.set_editor_property('relative_scale3d',U.Vector(*scale))
    c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS if collision else U.CollisionEnabled.NO_COLLISION)
    if mat:c.set_material(0,mat)
    return a
def box(name,p,size,mat,collision=True):
    a=mesh_actor(name,'/Engine/BasicShapes/Cube.Cube',p,[s/100 for s in size],U.load_asset(DEST+'/M_Repair_'+mat),collision)
    if name in ('Floor','Platform') or name.startswith('Service step '):a.static_mesh_component.set_collision_profile_name('IslandTraversalQuery')
    return a
def text(name,value,p,size=3.2,yaw=-90):
    a=spawn(U.TextRenderActor,name,p,U.Rotator(pitch=0,yaw=yaw,roll=0));c=a.text_render
    c.set_text(value);c.set_world_size(size);c.set_horizontal_alignment(U.HorizTextAligment.EHTA_CENTER)
    c.set_text_render_color(U.Color(235,223,194,255));return a
def create():
    assert not U.EditorAssetLibrary.does_asset_exist(MAP),'Workshop map already exists; inspect it before revisions'
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);assert level.new_level(MAP)
    current().get_world_settings().set_editor_property('default_game_mode',U.SeaplaneWorkshopGameMode)
    bay=spawn(U.SeaplaneMaintenanceBay,'Engine repair playtest',C['bay_origin_cm'])
    for key in ('grab_reach_cm','pointer_reach_cm','snap_reach_cm','snap_angle_degrees'):bay.set_editor_property(key,C[key])
    origin=C['bay_origin_cm'];add=lambda p:[p[i]+origin[i] for i in range(3)]
    old=json.loads((ROOT/'artifacts/aircraft/reference-v1/manifest.json').read_text())
    for row in old['parts']:
        if row['part'] in ('Nacelle','PropHub'):continue
        mesh_actor('Airframe '+row['part'],'/Game/SeaplaneVR/Aircraft/Reference_V1/'+row['name'],add(row['pivot_unreal_cm']))
    prop=bay.get_editor_property('propeller');prop.set_static_mesh(U.load_asset('/Game/SeaplaneVR/Aircraft/Reference_V1/SM_Reference_PropHub'))
    prop.set_editor_property('relative_location',U.Vector(382,0,8))
    mapping={'Cowling':'cowling','IgnitionLead':'ignition_lead','OldPlug':'old_plug','NewPlug':'new_plug','LatchA':'latch_a','LatchB':'latch_b'}
    for row in json.loads((OUT/'manifest.json').read_text())['parts']:
        mesh=U.load_asset(DEST+'/'+row['asset'])
        if row['part'] not in mapping:mesh_actor('Engine '+row['part'],mesh,add(row['pivot_unreal_cm']));continue
        comp=bay.get_editor_property(mapping[row['part']]);comp.set_static_mesh(mesh)
        pose=row['pivot_unreal_cm'] if row['part']!='NewPlug' else [300,-172,8]
        comp.set_editor_property('relative_location',U.Vector(*pose));comp.set_editor_property('relative_rotation',U.Rotator())
    for propname,role in [('test_button','green'),('reset_button','brass')]:
        comp=bay.get_editor_property(propname);comp.set_static_mesh(U.load_asset('/Engine/BasicShapes/Cube.Cube'))
        comp.set_editor_property('relative_location',U.Vector(*C[propname]));comp.set_editor_property('relative_scale3d',U.Vector(.12,.12,.06))
        comp.set_material(0,U.load_asset(DEST+'/M_Repair_'+role))
    guide=bay.get_editor_property('socket_guide');guide.set_static_mesh(U.load_asset('/Engine/BasicShapes/Sphere.Sphere'))
    guide.set_material(0,U.load_asset('/Game/SeaplaneVR/Locomotion/M_TeleportPreview'))
    board=C['instruction_board'];caption=bay.get_editor_property('instructions')
    caption.set_editor_property('relative_location',U.Vector(*board['position_in_bay']));caption.set_editor_property('relative_rotation',U.Rotator(pitch=0,yaw=board['yaw'],roll=0))
    caption.set_world_size(board['text_size']);caption.set_text('REPAIR PLAYTEST\nReplace the fouled spark plug.\nGrip to pick up. Release near a socket to fit.\nR2 / F: latches and test controls.')
    for key,role in [('floor','floor'),('platform','wood'),('bench','wood')]:box(key.title(),C[key]['center'],C[key]['size'],role)
    for i in range(5):box('Service step '+str(i+1),[135+i*14,-155,(i+1)*24/2],[28,105,(i+1)*24],'wood')
    for x in (210,335):box('Platform leg '+str(x),[x,-212,67],[10,10,134],'steel')
    for x in (245,310):box('Bench leg '+str(x),[x,-172,190],[6,6,70],'steel')
    box('Instruction board',add([245,-96,82]),[115,4,56],'board',False)
    for label,p in [('TEST ENGINE',[242,-188,21]),('RESET JOB',[220,-188,21]),('LEAD',[255,-187,10]),('OLD PLUG',[278,-187,10]),('NEW PLUG',[300,-187,10])]:text(label,label,add(p),3.4)
    for x in (255,278,300):box('Tray '+str(x),add([x,-172,4]),[19,24,2],'steel',False)
    for y in (-125,125):box('Float support '+str(y),[0,y,30],[150,52,60],'wood')
    start=C['player_start'];spawn(U.PlayerStart,'Repair player start',start['position'],U.Rotator(pitch=0,yaw=start['yaw'],roll=0))
    sun=spawn(U.DirectionalLight,'Workshop daylight',(0,0,800),U.Rotator(pitch=-40,yaw=80,roll=0));sun.light_component.set_editor_property('intensity',5.0)
    sun.light_component.set_editor_property('atmosphere_sun_light',True)
    spawn(U.SkyAtmosphere,'Workshop sky')
    sky=spawn(U.SkyLight,'Workshop fill',(0,0,700));sky.light_component.set_editor_property('real_time_capture',True)
    sky.light_component.set_editor_property('intensity',1.0)
    for name,p,energy in [('Service softbox',[360,-230,490],8500),('Fill softbox',[0,-500,520],7000)]:
        lamp=spawn(U.RectLight,name,p,U.Rotator(pitch=-70,yaw=90,roll=0));lamp.light_component.set_editor_property('intensity',energy)
        lamp.light_component.set_editor_property('source_width',180);lamp.light_component.set_editor_property('source_height',180)
    for name,v in C['views'].items():
        p=U.Vector(*v['position']);t=U.Vector(*v['target']);cam=spawn(U.CameraActor,'Repair review '+name,v['position'],U.MathLibrary.find_look_at_rotation(p,t))
        cam.camera_component.set_editor_property('field_of_view',58.0)
        cam.set_editor_property('tags',[U.Name('RepairReview'+name.title())])
    assert level.save_current_level();return verify()

def fix_presentation():
    assert current().get_path_name().split('.')[0]==MAP
    for a in actors().get_all_level_actors():
        if isinstance(a,U.TextRenderActor):a.set_actor_rotation(U.Rotator(pitch=0,yaw=-90,roll=0),False)
        elif isinstance(a,U.SeaplaneMaintenanceBay):
            a.get_editor_property('instructions').set_editor_property('relative_rotation',U.Rotator(pitch=0,yaw=-90,roll=0))
        elif isinstance(a,U.PlayerStart):a.set_actor_rotation(U.Rotator(pitch=0,yaw=C['player_start']['yaw'],roll=0),False)
        elif a.get_actor_label()=='Workshop daylight':
            a.set_actor_rotation(U.Rotator(pitch=-40,yaw=80,roll=0),False);a.light_component.set_editor_property('intensity',5.0)
        elif isinstance(a,U.RectLight):a.set_actor_rotation(U.Rotator(pitch=-70,yaw=90,roll=0),False)
    assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level()
    return presentation_inspect()

def fix_reach():
    assert current().get_path_name().split('.')[0]==MAP
    for a in actors().get_all_level_actors():
        if a.get_actor_label() in ('Floor','Platform') or a.get_actor_label().startswith('Service step '):
            a.static_mesh_component.set_collision_profile_name('IslandTraversalQuery')
        if isinstance(a,U.PlayerStart):a.set_actor_location(U.Vector(*C['player_start']['position']),False,False)
        elif isinstance(a,U.SeaplaneMaintenanceBay):a.get_editor_property('instructions').set_world_size(C['instruction_board']['text_size'])
        elif isinstance(a,U.TextRenderActor):a.text_render.set_world_size(3.4)
        elif a.get_actor_label()=='Platform':
            a.set_actor_location(U.Vector(*C['platform']['center']),False,False)
            a.static_mesh_component.set_editor_property('relative_scale3d',U.Vector(*[s/100 for s in C['platform']['size']]))
    assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level()
    return verify()
def verify():
    assert current().get_path_name().split('.')[0]==MAP
    bays=[a for a in actors().get_all_level_actors() if isinstance(a,U.SeaplaneMaintenanceBay)];assert len(bays)==1
    bay=bays[0];rows=[]
    for name in ('cowling','ignition_lead','old_plug','new_plug','latch_a','latch_b','test_button','reset_button','propeller'):
        c=bay.get_editor_property(name);mesh=c.get_editor_property('static_mesh');assert mesh,name
        rows.append({'component':name,'mesh':mesh.get_path_name(),'location':str(c.get_relative_transform().translation)})
    walking=[a for a in actors().get_all_level_actors() if a.get_actor_label() in ('Floor','Platform') or a.get_actor_label().startswith('Service step ')]
    assert len(walking)==7
    for a in walking:assert str(a.static_mesh_component.get_collision_profile_name())=='IslandTraversalQuery',a.get_actor_label()
    result={'status':'PASS','map':MAP,'bay':bay.get_actor_label(),'components':rows,'actors':len(actors().get_all_level_actors()),
            'walking_surfaces':[a.get_actor_label() for a in walking],
            'scope':'Saved prototype geometry and walking collision profiles; physical headset feel remains untested'}
    (OUT/'native-setup.json').write_text(json.dumps(result,indent=2));return result
def view(name):
    assert name in C['views'];v=C['views'][name];p=U.Vector(*v['position']);t=U.Vector(*v['target'])
    U.get_editor_subsystem(U.UnrealEditorSubsystem).set_level_viewport_camera_info(p,U.MathLibrary.find_look_at_rotation(p,t))
    return {'view':name,'position':v['position'],'target':v['target']}

def main(mode,run_id):
    assert re.fullmatch(r'[a-z0-9-]{1,70}',run_id)
    assert Path(U.Paths.project_dir()).resolve()==ROOT/'unreal/SeaplaneVR'
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);assert not level.is_in_play_in_editor()
    receipt=OUT/(run_id+'.json');assert not receipt.exists()
    try:
        if mode=='INSPECT':result=inspect()
        elif mode=='PRESENTATION_INSPECT':result=presentation_inspect()
        elif mode=='FIX_PRESENTATION':result=fix_presentation()
        elif mode=='FIX_REACH':result=fix_reach()
        elif mode=='IMPORT':result=imports()
        elif mode=='CREATE':result=create()
        elif mode=='VERIFY':result=verify()
        elif mode=='REOPEN':
            assert not inspect()['dirty'];assert level.load_level(MAP);result=verify()
        elif mode.startswith('VIEW_'):
            result=view(mode[5:].lower());U.get_editor_subsystem(U.LevelEditorSubsystem).editor_set_game_view(True)
            result['image']=str(OUT/(run_id+'.png'))
            U.AutomationLibrary.take_high_res_screenshot(1280,900,result['image'])
        elif mode=='CLOSE':
            assert not inspect()['dirty'];result={'closed':True};U.SystemLibrary.execute_console_command(current(),'QUIT_EDITOR')
        else:raise ValueError('Unknown bounded workshop operation')
        report={'result':'PASS','mode':mode,'data':result}
    except Exception:report={'result':'FAIL','mode':mode,'error':traceback.format_exc()}
    receipt.write_text(json.dumps(report,indent=2));return json.dumps(report)

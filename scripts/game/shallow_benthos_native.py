"""Small serial native import/placement of surveyed submerged decoration."""
from pathlib import Path
import gzip,json,os,re,traceback,copy
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
B=module('_benthos_shared','cliff_material_finish.py');A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
H=module('_benthos_hism','place_foliage_rollout.py');I=module('_benthos_import','import_navigation_runtime.py')
PROFILE=ROOT/'scripts/game/shallow_benthos.json'

def verify(p,base):
    observed=O.observe(U,N);old=copy.deepcopy(observed)
    for path in p.get('created',[]):
        S.require(path in old['actors'],'Declared benthos actor');a=old['actors'].pop(path)
        actor=U.load_object(None,path);name=actor.get_actor_label().removeprefix('ShallowBenthos_');group=p['groups'][name];comp=H.live_hism(actor)
        S.require(comp.static_mesh.get_path_name().split('.')[0]==group['mesh'].split('.')[0] and comp.get_instance_count()==len(group['instances']),'Declared benthos mesh and count')
        bound=A.I.common.mesh_bounds(comp.static_mesh)
        for index,row in enumerate(group['instances']):
            t=comp.get_instance_transform(index,True);v=t.translation
            S.require(max(abs(x-y) for x,y in zip([v.x,v.y,v.z],row['location_cm']))<.001 and abs(t.scale3d.z-row['scale'])<1e-5,'Actual world instance matches surveyed placement')
            S.require(v.z+bound['max_cm'][2]*t.scale3d.z<-29.9,'Actual highest geometry below sea')
        for c in a['components'].values():
            if c.get('observable_render_eligible'):S.require('NO_COLLISION' in str(c.get('collision_enabled','')).upper() or 'NO_COLLISION' in str(c).upper(),'Render-only submerged detail')
    S.compare_world(old,base,N.C);return observed

def build(p):
    dest=p['destination'];existing=U.EditorAssetLibrary.list_assets(dest,True,False)
    allowed={dest+'/'+n for n in ['M_Seagrass','M_Coral','SM_Seagrass_01']}
    S.require(not existing or (p.get('resume_first_material') and all(x.split('.')[0] in allowed for x in existing)),'Fresh assets or inspected partial-import recovery only')
    E=U.MaterialEditingLibrary;Graph=module('_benthos_graph','build_forest_floor_materials.py').Graph
    mats={}
    for kind in ['Seagrass','Coral']:
        m=U.load_asset(dest+'/M_'+kind)
        if m and len(E.get_material_expressions(m))>1:
            S.require(isinstance(E.get_material_property_input_node(m,U.MaterialProperty.MP_BASE_COLOR),U.MaterialExpressionVertexColor),'Previously compiled vertex-colour graph')
            mats[kind]=m;continue
        if m:
            S.require(p.get('resume_first_material') and kind=='Seagrass' and [x.get_class().get_name() for x in E.get_material_expressions(m)]==['MaterialExpressionVertexColor'] and E.get_material_property_input_node(m,U.MaterialProperty.MP_BASE_COLOR) is None,'Exact failed graph before connection recovery')
        else:m=U.AssetToolsHelpers.get_asset_tools().create_asset('M_'+kind,dest,U.Material,U.MaterialFactoryNew())
        m.set_editor_property('two_sided',True)
        m.set_editor_property('used_with_instanced_static_meshes',True)
        g=Graph(m);nodes=E.get_material_expressions(m);vc=nodes[0] if nodes else g.node('VertexColor');g.out(vc,'BASE_COLOR');g.out(g.node('Constant',r=.84),'ROUGHNESS');g.out(g.node('Constant',r=.16),'SPECULAR')
        if kind=='Seagrass':
            alpha=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(vc,alpha,'','A')
            sway=g.custom('Gentle submerged leaf sway','float w=H*H;float phase=T*.85+P.x*.015+P.y*.011;return float3(sin(phase)*2.5,cos(phase*.71)*1.5,0)*w;',dict(H=alpha,T=g.node('Time'),P=g.node('WorldPosition')),3);g.out(sway,'WORLD_POSITION_OFFSET')
        errors=E.recompile_material(m);S.require(errors is not None and not list(errors),'Benthos material compile '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(m,False),'Explicit benthos material save');mats[kind]=m
    source=ROOT/p['source'];manifest=S.read(source/'manifest.json');rows=[];I.common.enable_interchange_fbx()
    for r in manifest['assets']:
        file=source/(r['name']+'.fbx');S.require(S.sha(file)==r['sha256'],'Authored source pin')
        mesh=U.load_asset(dest+'/'+r['name'])
        if not mesh:
            override,settings=I.pipeline(file);task=U.AssetImportTask();task.filename=str(file);task.destination_path=dest;task.automated=True;task.save=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require(len(task.imported_object_paths)==1,'One benthos mesh per FBX');mesh=U.load_asset(task.imported_object_paths[0])
        S.require(isinstance(mesh,U.StaticMesh),'Benthos static mesh')
        if mesh.get_name()!=r['name']:S.require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),dest+'/'+r['name']),'Normalize imported mesh name');mesh=U.load_asset(dest+'/'+r['name'])
        bounds=I.common.mesh_bounds(mesh);S.require(mesh.get_num_triangles(0)==r['triangles'],'Authored triangle count')
        lo,hi=r['bounds_cm'];expected=[[lo[0],-hi[1],lo[2]],[hi[0],-lo[1],hi[2]]]
        S.require(max(abs(x-y) for row,old in zip([bounds['min_cm'],bounds['max_cm']],expected) for x,y in zip(row,old))<.03,'Authored centimetres and Blender-to-Unreal Y handedness')
        mesh.set_material(0,mats['Seagrass' if 'Seagrass' in r['name'] else 'Coral']);S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit benthos mesh save')
        rows.append(dict(mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),bounds=bounds))
    for name,g in p['groups'].items():
        if 'Shore' not in name:continue
        original=U.load_asset(g.get('input_mesh',g['mesh']));g['input_mesh']=original.get_path_name();mat=U.EditorAssetLibrary.duplicate_asset(original.get_material(0).get_path_name(),dest+'/M_'+name)
        S.require(mat,'Isolated instanced rock material');mat.set_editor_property('used_with_instanced_static_meshes',True)
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Rock instance material compile');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save instanced rock material')
        mesh=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest+'/'+name);S.require(mesh,'Isolated rock mesh with original LODs');mesh.set_material(0,mat);S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Save instanced rock mesh');g['mesh']=mesh.get_path_name()
    if p.get('submerged_shading'):shade(p)
    return rows

def preview(p):
    sub=U.get_editor_subsystem(U.EditorActorSubsystem);selection=sub.get_selected_level_actors();bp=U.EditorAssetLibrary.load_blueprint_class(H.c.BP);created=[];p['created']=created
    for name,g in p['groups'].items():
        if not g['instances']:continue
        mesh=U.load_asset(g['mesh']);S.require(mesh and mesh.get_num_sections(0)==1,'Inspected single-material instance mesh')
        actor=sub.spawn_actor_from_class(bp,U.Vector(),U.Rotator());S.require(actor,'Benthos instance owner');created.append(actor.get_path_name());F.write(PROFILE,p)
        actor.set_actor_label('ShallowBenthos_'+name);actor.set_editor_property('tags',[U.Name('environment:shallow-benthos-v1')]);actor.set_editor_property('hidden',False);actor.set_folder_path(U.Name('SeaplaneVR/Environment/ShallowBenthos'))
        slot=str(mesh.get_editor_property('static_materials')[0].get_editor_property('imported_material_slot_name'))
        spec=dict(derivative_mesh_proposed=mesh.get_path_name(),material_mapping={slot:mesh.get_material(0).get_path_name()})
        settings=dict(cast_shadow=False,instancing_seed=114,start_cull_distance_cm=18000,end_cull_distance_cm=22000)
        transforms=[U.Transform(U.Vector(*r['location_cm']),U.Rotator(pitch=0,yaw=r['yaw'],roll=0),U.Vector(r['scale'],r['scale'],r['scale'])) for r in g['instances']]
        H.populate_hism(actor,spec,settings,transforms,[])
        c=H.live_hism(actor);S.require(c.get_instance_count()==len(transforms) and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'All render-only instances retained')
    sub.set_selected_level_actors(selection);return created

def shade(p):
    E=U.MaterialEditingLibrary;Graph=module('_benthos_shade_graph','build_forest_floor_materials.py').Graph;rows=[]
    for name in ['M_Seagrass','M_Coral','M_SM_ShoreLedge_01','M_SM_ShoreBoulder_01']:
        mat=U.load_asset(p['destination']+'/'+name);S.require(mat,'Declared benthos material')
        original=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);S.require(original,'Inspected base colour output')
        g=Graph(mat);pos=g.node('WorldPosition')
        decode=('float3 c=lerp(C/12.92,pow((C+.055)/1.055,2.4),step(.04045,C));' if name in ['M_Seagrass','M_Coral'] else 'float3 c=C;')
        colour=g.custom('Submerged irradiance and authored vertex colour',decode+'float depth=max(-P.z,0);return c*exp(-depth/float3(350,1800,2600));',dict(C=original,P=pos),3)
        g.out(colour,'BASE_COLOR');errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Submerged colour compile');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit submerged material save');rows.append(dict(material=mat.get_path_name(),original_output=original.get_name(),vertex_srgb_decode=name in ['M_Seagrass','M_Coral']))
    return rows

def main(mode,run_id):
    if mode in ['COST_BEACH','COST_CLOSE']:
        p=S.read(PROFILE);base=json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()));out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh benthos timing');out.mkdir(parents=True)
        def binding(name):
            for path in p['created']:H.live_hism(U.load_object(None,path)).set_visibility(name=='candidate',False)
        return module('_benthos_cost','cliff_material_cost.py').main(mode.split('_')[1].lower(),run_id,p,base,out,verify,binding)
    S.require(mode in ['INSPECT','IMPORT','PREVIEW','RESTORE','SAVE','AUDIT','READ_IMPORT','SHADE'] and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Fixed benthos operation')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh benthos evidence');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        baseline=ROOT/p['baseline'];base=json.loads(gzip.decompress((baseline/'world-after.json.gz').read_bytes()));pins=S.read(baseline/'result.json')['packages'];packages=A.packages()
        S.require(all(packages.get(k)==v for k,v in p.get('saved_packages',pins).items()),'Protected saved content')
        S.require(all(k.startswith(p['destination'][6:]+'/') for k in set(packages)-set(pins)),'Only declared benthos assets added')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production map no PIE')
        allowed_dirty={S.MAP} if p['stage']=='PREVIEW' else ({p['destination']+'/M_Seagrass',p['destination']+'/SM_Seagrass_01'} if p.get('resume_first_material') and mode=='IMPORT' else set())
        if mode=='READ_IMPORT':allowed_dirty|={x for x in O.dirty_package_names(U) if x.startswith(p['destination']+'/')}
        S.require(set(O.dirty_package_names(U))<=allowed_dirty,'Only declared preview or exact failed graph dirty');F.world_file(out/'world-before.json.gz',verify(p,base))
        if mode=='READ_IMPORT':
            r['assets']=[]
            for path in U.EditorAssetLibrary.list_assets(p['destination'],True,False):
                obj=U.load_asset(path);row=dict(path=path,class_name=obj.get_class().get_name())
                if isinstance(obj,U.StaticMesh):
                    row.update(bounds=A.I.common.mesh_bounds(obj),triangles=obj.get_num_triangles(0))
                    if 'Seagrass' in path or 'Coral' in path:
                        dynamic=U.new_object(U.DynamicMesh);dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(obj,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0),False)
                        S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Native benthos colour read')
                        dynamic,colours,valid,gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);S.require(valid and not gaps,'Complete imported benthos vertex colours');colours=U.GeometryScript_List.convert_color_list_to_array(colours)
                        row['colour_range']={key:[min(getattr(c,key) for c in colours),max(getattr(c,key) for c in colours)] for key in ['r','g','b','a']}
                r['assets'].append(row)
        elif mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Initial benthos inspection');r['blueprint']=H.blueprint_primitive_scope();r['existing_meshes']={n:A.I.common.mesh_bounds(U.load_asset(g['mesh'])) for n,g in p['groups'].items() if 'Shore' in n};p['stage']='INSPECTED'
        elif mode=='IMPORT':S.require(p['stage']=='INSPECTED','Inspected benthos scope');r['assets']=build(p);p['stage']='IMPORTED'
        elif mode=='PREVIEW':S.require(p['stage']=='IMPORTED','Imported benthos');r['created']=preview(p);p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='SHADE':S.require(p['stage']=='PREVIEW' and not p.get('submerged_shading'),'One inspected colour-space correction');r['materials']=shade(p);p['submerged_shading']=True
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Declared preview');sub=U.get_editor_subsystem(U.EditorActorSubsystem)
            for path in p['created']:S.require(sub.destroy_actor(U.load_object(None,path)),'Remove declared preview actor')
            p['created']=[];p['stage']='RESTORED';S.require(level.save_current_level(),'Restore map');p['saved_packages']=A.packages()
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved'),'Reviewed benthos');S.require(level.save_current_level(),'Save benthos map');p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh benthos audit')
        F.world_file(out/'world-after.json.gz',verify(p,base))
        after_packages=A.packages();S.require(all(after_packages.get(k)==v for k,v in p.get('saved_packages',pins).items()),'Protected packages after operation')
        S.require(all(k.startswith(p['destination'][6:]+'/') for k in set(after_packages)-set(pins)),'Declared additions after operation')
        if mode!='READ_IMPORT':S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'No unintended dirty content after operation')
        r.update(result='SHALLOW_BENTHOS_'+mode+'_PASS',packages=after_packages,stage=p['stage'],dirty=O.dirty_package_names(U));F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Benthos failure'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

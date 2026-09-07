"""Serial Unreal MCP: inspected render-only aircraft exterior candidate."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/aircraft_fittings.json'
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
F=module('_aircraft_finish_shared','pine_forest_trial.py');S,N,O,I=F.S,F.N,F.O,F.I
E=U.MaterialEditingLibrary
ACTOR=S.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_S21_JourneyFixture_C_0'
MAPFILE='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
def packages():
    root=ROOT/'unreal/SeaplaneVR/Content';return {f.relative_to(root).as_posix():S.sha(f) for f in root.rglob('*') if f.suffix in ['.uasset','.umap']}
def source(p):return S.read(ROOT/p['source_directory']/'manifest.json')
def owned_paths(p):return [p['destination']+'/'+n for n in ['M_S21_Fittings','T_S21_Fittings_Base','T_S21_Fittings_ORM','T_S21_Fittings_Normal']+['SM_S21_Fittings_'+part for part in p['parts']]]
def component(actor,part):
    found=[c for c in actor.get_components_by_class(U.StaticMeshComponent) if c.get_name()==part];S.require(len(found)==1,'Exact exterior component required '+part);return found[0]
def components(actor,p):
    rows={}
    for part in p['parts']:
        c=component(actor,part);S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics(),'Render-only scope required '+part)
        S.require(not c.get_editor_property('use_default_collision'),'Explicit existing component collision required '+part)
        rows[part]=dict(path=c.get_path_name(),mesh=c.static_mesh.get_path_name(),uses_default_collision=c.get_editor_property('use_default_collision'),profile=str(c.get_collision_profile_name()))
    return rows
def dump_meshes(meshes,out):
    rows=[]
    for part,mesh in meshes.items():
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);d=mesh.get_static_mesh_description(0);S.require(d,'Native mesh description required');triangles=[]
        for index in range(d.get_triangle_count()):
            t=U.TriangleID();t.set_editor_property('id_value',index);S.require(d.is_triangle_valid(t),'Dense source triangles required');corners=[]
            for corner in d.get_triangle_vertex_instances(t):
                v=d.get_vertex_position(d.get_vertex_instance_vertex(corner));uv=d.get_vertex_instance_uv(corner,0) if sub.get_num_uv_channels(mesh,0)>0 else U.Vector2D()
                corners.append([v.x,v.y,v.z,uv.x,uv.y])
            triangles.append(corners)
        sections=[]
        for index in range(mesh.get_num_sections(0)):
            v,indices,n,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,index)
            sections.append(dict(slot=sub.get_lod_material_slot(mesh,0,index),indices=list(indices),vertices=[[a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y] for a,b,c in zip(v,n,uv)]))
        rows.append(dict(part=part,mesh=mesh.get_path_name(),source_triangles=triangles,render_sections=sections,bounds=I.common.mesh_bounds(mesh)))
    file=out/'meshes.json.gz';F.world_file(file,rows);return dict(file=file.relative_to(ROOT).as_posix(),sha256=S.sha(file))
def part_material_paths(p,part):
    surface=p['destination']+'/M_S21_Fittings.M_S21_Fittings'
    return ['/Game/SeaplaneVR/Aircraft/SurfaceLook_V1/M_S21_ClearGlass.M_S21_ClearGlass',surface] if part=='Windscreen' else [surface]

def verify_world(p,observed,applied):
    baseline=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));expected=copy.deepcopy(baseline)
    if applied:
        mat=p['destination']+'/M_S21_Fittings.M_S21_Fittings'
        for part in p['parts']:
            c=expected['actors'][ACTOR]['components'][ACTOR+'.'+part];mesh=p['destination']+'/SM_S21_Fittings_'+part
            materials=part_material_paths(p,part);c.update(mesh=mesh+'.'+mesh.rsplit('/',1)[-1],materials=materials,override_materials=materials)
    S.compare_world(observed,expected,N.C)
def texture_facts(p):
    assets={kind:U.load_asset(p['destination']+'/T_S21_Fittings_'+kind) for kind in ['Base','ORM','Normal']}
    U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll');rows={}
    for kind,t in assets.items():
        S.require(isinstance(t,U.Texture2D),'Texture required '+kind)
        actual=dict(size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb'),green_flip=t.get_editor_property('flip_green_channel'),compression=str(t.get_editor_property('compression_settings')),virtual=t.get_editor_property('virtual_texture_streaming'))
        S.require(actual['size']==[p['atlas_size']]*2 and actual['srgb']==(kind=='Base') and actual['green_flip']==(kind=='Normal') and not actual['virtual'],'Texture facts differ '+str(actual))
        S.require(t.get_editor_property('compression_settings')==(U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_BC7),'Texture compression differs')
        rows[kind]=actual
    return rows
def import_textures(p):
    S.require(all(not U.EditorAssetLibrary.does_asset_exist(p['destination']+'/T_S21_Fittings_'+kind) for kind in ['Base','ORM','Normal']),'Inspect partial texture import')
    for kind in ['Base','ORM','Normal']:
        name='T_S21_Fittings_'+kind;task=U.AssetImportTask();task.filename=str(ROOT/p['source_directory']/(name+'.png'));task.destination_path=p['destination'];task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One texture required');t=U.load_asset(task.imported_object_paths[0]);S.require(t.get_path_name().split('.')[0]==p['destination']+'/'+name,'Texture identity differs')
        for key,value in dict(srgb=kind=='Base',compression_settings=U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_BC7,flip_green_channel=kind=='Normal',virtual_texture_streaming=False).items():t.set_editor_property(key,value)
        S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Texture save failed')
    return texture_facts(p)
def material_facts(p):
    mat=U.load_asset(p['destination']+'/M_S21_Fittings');S.require(isinstance(mat,U.Material),'Exterior material required')
    S.require(mat.get_editor_property('shading_model')==U.MaterialShadingModel.MSM_DEFAULT_LIT and mat.get_editor_property('blend_mode')==U.BlendMode.BLEND_OPAQUE and mat.get_editor_property('tangent_space_normal') and not mat.get_editor_property('two_sided'),'Opaque painted surface required')
    nodes=E.get_material_expressions(mat);S.require(len(nodes)==4,'Three texture samples and one specular constant required');rows={}
    expected={'BASE_COLOR':('Base','RGB'),'NORMAL':('Normal','RGB'),'AMBIENT_OCCLUSION':('ORM','R'),'ROUGHNESS':('ORM','G'),'METALLIC':('ORM','B')}
    for prop,(kind,pin) in expected.items():
        node=E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+prop));S.require(isinstance(node,U.MaterialExpressionTextureSample) and node.get_editor_property('texture')==U.load_asset(p['destination']+'/T_S21_Fittings_'+kind),'Texture graph differs '+prop)
        S.require(E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+prop))==pin,'Texture output differs '+prop);rows[prop]=dict(texture=node.get_editor_property('texture').get_path_name(),output=pin)
    spec=E.get_material_property_input_node(mat,U.MaterialProperty.MP_SPECULAR);S.require(isinstance(spec,U.MaterialExpressionConstant) and abs(spec.get_editor_property('r')-p['paint_specular'])<1e-6,'Specular differs')
    stats=E.get_statistics(mat);rows['shader']={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']};S.require(rows['shader']['num_pixel_shader_instructions']>0,'Completed shader required');return rows
def build_material(p):
    S.require(not U.EditorAssetLibrary.does_asset_exist(p['destination']+'/M_S21_Fittings'),'Inspect existing material');texture_facts(p)
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_S21_Fittings',p['destination'],U.Material,U.MaterialFactoryNew())
    for key,value in dict(shading_model=U.MaterialShadingModel.MSM_DEFAULT_LIT,blend_mode=U.BlendMode.BLEND_OPAQUE,tangent_space_normal=True,two_sided=False).items():mat.set_editor_property(key,value)
    for i,kind in enumerate(['Base','ORM','Normal']):
        node=E.create_material_expression(mat,U.MaterialExpressionTextureSample,-450,i*240);node.set_editor_property('texture',U.load_asset(p['destination']+'/T_S21_Fittings_'+kind));node.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if kind=='Base' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        for pin,prop in ([('RGB','BASE_COLOR')] if kind=='Base' else [('RGB','NORMAL')] if kind=='Normal' else [('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]):S.require(E.connect_material_property(node,pin,getattr(U.MaterialProperty,'MP_'+prop)),'Material link failed')
    spec=E.create_material_expression(mat,U.MaterialExpressionConstant,-450,720);spec.set_editor_property('r',p['paint_specular']);S.require(E.connect_material_property(spec,'',U.MaterialProperty.MP_SPECULAR),'Specular link failed')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Material compile failed '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed');return dict(compile_errors=list(errors),facts=material_facts(p))
def mesh_facts(p,m):
    rows=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in m['parts']:
        mesh=U.load_asset(p['destination']+'/'+row['name']);S.require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==1,'One exterior LOD required')
        b=sub.get_lod_build_settings(mesh,0);bounds=I.common.mesh_bounds(mesh);collision=I.common.collision_facts(mesh)
        S.require(mesh.get_num_triangles(0)==row['triangles'] and mesh.get_num_sections(0)==len(row['export_material_slots']) and sub.get_num_uv_channels(mesh,0)==1,'Exterior mesh topology/UV count differs '+row['part'])
        S.require([str(slot.get_editor_property('imported_material_slot_name')) for slot in mesh.get_editor_property('static_materials')]==row['export_material_slots'],'Fittings imported roles differ')
        S.require([mesh.get_material(i).get_path_name() for i in range(len(row['export_material_slots']))]==part_material_paths(p,row['part']),'Fittings material assignments differ')
        S.require(all(not sub.is_section_collision_enabled(mesh,0,i) for i in range(mesh.get_num_sections(0))) and collision['simple_count']==0 and not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'No render mesh collision/Nanite required')
        build={k:b.get_editor_property(k) for k in ['use_full_precision_u_vs','recompute_normals','recompute_tangents','generate_lightmap_u_vs']};S.require(build==dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False),'Mesh build differs')
        for key,wanted in zip(['min_cm','max_cm'],row['bounds_unreal_local_cm']):S.require(max(abs(x-y) for x,y in zip(bounds[key],wanted))<.02,'Local mesh bounds differ')
        rows.append(dict(part=row['part'],mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),bounds=bounds,collision=collision,build=build))
    return rows
def import_meshes(p,m):
    S.require(all(not U.EditorAssetLibrary.does_asset_exist(p['destination']+'/'+row['name']) for row in m['parts']),'Inspect partial mesh import')
    I.common.enable_interchange_fbx();sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);reports=[]
    for row in m['parts']:
        file=ROOT/p['source_directory']/(row['name']+'.fbx');override,settings=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=p['destination'];task.destination_name=row['name'];task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);S.require(len(task.imported_object_paths)==1,'One render mesh required')
        mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name().split('.')[0]==p['destination']+'/'+row['name'],'Mesh identity differs');S.require([str(slot.get_editor_property('imported_material_slot_name')) for slot in mesh.get_editor_property('static_materials')]==row['export_material_slots'],'Inspect imported role order before assigning')
        for index,path in enumerate(part_material_paths(p,row['part'])):mesh.set_material(index,U.load_asset(path));sub.enable_section_collision(mesh,False,0,index)
        b=sub.get_lod_build_settings(mesh,0)
        for key,value in dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False).items():b.set_editor_property(key,value)
        sub.set_lod_build_settings(mesh,0,b);S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed');reports.append(dict(part=row['part'],pipeline=settings))
    return dict(imports=reports,facts=mesh_facts(p,m))
def main(mode,run_id):
    S.require(mode in ['INSPECT','TEXTURES','MATERIAL','MESHES','READBACK','PREVIEW','SAVE','RESTORE','AUDIT','VIEW','FINISH'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed mode/fresh ID required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(PROFILE);m=source(p);S.require(S.sha(ROOT/p['source_directory']/'manifest.json')==p['source_manifest_sha256'] and all(S.sha(ROOT/p['source_directory']/k)==v for k,v in m['files'].items()),'Source pins differ')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE editor required')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before);dirty=O.dirty_package_names(U);S.require(set(dirty)<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Inspect unexpected dirtiness')
        actor=N.actors(U)[0][ACTOR];r.update(helper_sha256=S.sha(Path(__file__)),components=components(actor,p),dirty_before=dirty,selected=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()])
        if mode=='INSPECT':
            S.require(p['stage']=='EXPORTED' and S.read(ROOT/'gates/aircraft-fittings/source-1/fbx-verification.json')['result']=='PASS','Verified first source required')
            baseline=ROOT/'gates/mcp/aircraft-exterior-fresh-audit-1';S.compare_world(before,json.loads(gzip.decompress((baseline/'world-after.json.gz').read_bytes())),N.C)
            current=packages();S.require(current==S.read(baseline/'result.json')['packages'],'Current saved package baseline differs')
            r['destination_assets']=U.EditorAssetLibrary.list_assets(p['destination'],True,False);S.require(not r['destination_assets'],'Candidate destination must be empty')
            r['old_meshes']=dump_meshes({part:component(actor,part).static_mesh for part in p['parts']},out)
            p.update(stage='NATIVE_READY',baseline_world=(out/'world-before.json.gz').relative_to(ROOT).as_posix(),baseline_world_sha256=S.sha(out/'world-before.json.gz'),baseline_packages=(out/'packages.json').relative_to(ROOT).as_posix(),original_game_view=bool(level.editor_get_game_view()),original_components=r['components'])
            F.write(out/'packages.json',current);F.write(PROFILE,p)
        else:
            S.require(S.sha(ROOT/p['baseline_world'])==p['baseline_world_sha256'],'Baseline pin differs');verify_world(p,before,p['stage'] in ['PREVIEW','SAVED_PARTIAL'])
            if mode=='TEXTURES':S.require(p['stage']=='NATIVE_READY','Inspected import required');r['textures']=import_textures(p);p['stage']='TEXTURES_READY'
            elif mode=='MATERIAL':S.require(p['stage']=='TEXTURES_READY','Prepared textures required');r['material']=build_material(p);p['stage']='MATERIAL_READY'
            elif mode=='MESHES':S.require(p['stage']=='MATERIAL_READY','Prepared shader required');r['meshes']=import_meshes(p,m);p['stage']='IMPORTED'
            elif mode=='READBACK':
                S.require(p['stage']=='IMPORTED','Unassigned mesh verification required');r['meshes']=dump_meshes({part:U.load_asset(p['destination']+'/SM_S21_Fittings_'+part) for part in p['parts']},out)
            elif mode=='PREVIEW':
                check=S.read(ROOT/'gates/aircraft-fittings/native-verification.json');S.require(p['stage']=='IMPORTED' and p['visual_cycles_used']==0 and p['maximum_visual_cycles']==3 and check['result']=='PASS','Verified first native visual candidate required')
                S.require(all(S.sha(ROOT/'unreal/SeaplaneVR/Content'/k)==v for k,v in check['candidate_packages'].items()),'Verified native bytes differ')
                p['stage']='PREVIEW';p['visual_cycles_used']=1;F.write(PROFILE,p);actor.modify()
                for part in p['parts']:
                    c=component(actor,part);c.modify();S.require(c.set_static_mesh(U.load_asset(p['destination']+'/SM_S21_Fittings_'+part)),'Component mesh assignment failed')
                    for index,path in enumerate(part_material_paths(p,part)):c.set_material(index,U.load_asset(path))
                level.editor_set_game_view(True)
            elif mode=='SAVE':
                S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED','Reviewed preview required');S.require(level.save_current_level(),'Explicit map save failed');p.update(stage='SAVED_PARTIAL',save_pid=os.getpid(),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix())
            elif mode=='RESTORE':
                S.require(p['stage']=='PREVIEW','Existing preview required');baseline=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));actor.modify()
                for part in p['parts']:
                    old=baseline['actors'][ACTOR]['components'][ACTOR+'.'+part];c=component(actor,part);c.modify();S.require(c.set_static_mesh(U.load_asset(old['mesh'])),'Mesh restoration failed');c.set_editor_property('override_materials',[U.load_asset(path) if path else None for path in old['override_materials']])
                S.require(level.save_current_level(),'Restoration save failed');p['stage']='REJECTED'
            elif mode=='AUDIT':
                S.require(p['stage']=='SAVED_PARTIAL' and p['save_pid']!=os.getpid(),'Fresh saved process required');r.update(textures=texture_facts(p),material=material_facts(p),meshes=mesh_facts(p,m));saved=ROOT/p['saved_receipt'];S.compare_world(O.observe(U,N),json.loads(gzip.decompress((saved.parent/'world-after.json.gz').read_bytes())),N.C)
            elif mode=='VIEW':level.editor_set_game_view(True)
            elif mode=='FINISH':level.editor_set_game_view(p['original_game_view'])
            verify_world(p,O.observe(U,N),p['stage'] in ['PREVIEW','SAVED_PARTIAL']);r['components_after']=components(actor,p);F.write(PROFILE,p)
            if mode in ['TEXTURES','MATERIAL','MESHES','SAVE','RESTORE','AUDIT']:
                current=packages();prior=S.read(ROOT/p['baseline_packages']);S.require(all(current[k]==v for k,v in prior.items() if k!=MAPFILE or p['stage'] not in ['SAVED_PARTIAL','REJECTED']),'Protected native package changed');S.require(set(current)-set(prior)<={a.removeprefix('/Game/')+'.uasset' for a in owned_paths(p)},'Unexpected new package');r['packages']=current
                if mode=='AUDIT':S.require(current==S.read(ROOT/p['saved_receipt'])['packages'],'Fresh package bytes differ')
        after=O.observe(U,N);F.world_file(out/'world-after.json.gz',after);r.update(actors=len(after['actors']),dirty_after=O.dirty_package_names(U),result='AIRCRAFT_FITTINGS_'+mode+'_PASS')
        S.require(set(r['dirty_after'])<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected resulting dirtiness')
    except Exception as e:r.update(result='FAIL',error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Aircraft operation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

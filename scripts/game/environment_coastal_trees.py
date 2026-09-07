"""Small coastal vegetation import/placement through serial Unreal MCP calls."""
from pathlib import Path
import hashlib, importlib.util, json, math, os, re, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(v,m):
    if not v:raise RuntimeError(m)
def module(n,p):
    s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def material(p,role,textures):
    E=U.MaterialEditingLibrary
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_Coastal_'+role,p['destination'],U.Material,U.MaterialFactoryNew())
    require(mat,'Material creation failed')
    leaf=role=='Leaves'
    for k,v in {'two_sided':leaf,'blend_mode':U.BlendMode.BLEND_MASKED if leaf else U.BlendMode.BLEND_OPAQUE,
                'shading_model':U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if leaf else U.MaterialShadingModel.MSM_DEFAULT_LIT,
                'opacity_mask_clip_value':p['leaf_alpha_clip']}.items():mat.set_editor_property(k,v)
    nodes={}
    for kind,prop in [('Base',U.MaterialProperty.MP_BASE_COLOR),('Normal',U.MaterialProperty.MP_NORMAL),('Rough',U.MaterialProperty.MP_ROUGHNESS)]+([('Alpha',U.MaterialProperty.MP_OPACITY_MASK)] if leaf else []):
        node=E.create_material_expression(mat,U.MaterialExpressionTextureSample,-500,150*len(nodes));nodes[kind]=node
        node.set_editor_property('texture',textures[role+'_'+kind])
        node.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if kind=='Base' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        require(E.connect_material_property(node,'RGB' if kind in ['Base','Normal'] else 'R',prop),'Material texture connection failed')
    if leaf:
        tint=E.create_material_expression(mat,U.MaterialExpressionMultiply,-200,600)
        tint.set_editor_property('const_b',p['leaf_subsurface'])
        require(E.connect_material_expressions(nodes['Base'],'RGB',tint,'A'),'Subsurface colour input failed')
        require(E.connect_material_property(tint,'',U.MaterialProperty.MP_SUBSURFACE_COLOR),'Subsurface output failed')
    errors=E.recompile_material(mat);require(errors is not None and not list(errors),'Shader compile failed: '+str(errors))
    require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed')
    return mat

def import_assets(p,manifest,world):
    dest=p['destination'];require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Inspect existing candidate before importing')
    src=(ROOT/p['source_blend']).parent/'textures';textures={};material_rows={}
    for role,prefix in [('Trunk','island_tree_01'),('Leaves','island_tree_01_leaves'),('Branches','island_tree_01_branches')]:
        for kind,suffix in [('Base','diff'),('Normal','nor_dx'),('Rough','rough')]+([('Alpha','alpha')] if role=='Leaves' else []):
            file=src/(prefix+'_'+suffix+'_2k'+('.jpg' if role=='Trunk' and kind=='Base' else '.exr' if role=='Trunk' and kind=='Rough' else '.png'))
            require(file.is_file(),'Missing licensed texture: '+str(file))
            name='T_Coastal_'+role+'_'+kind;task=U.AssetImportTask();task.filename=str(file);task.destination_path=dest;task.destination_name=name
            task.automated=True;task.replace_existing=False;task.save=False;task.factory=U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);require(len(task.imported_object_paths)==1,'One texture expected')
            tex=U.load_asset(task.imported_object_paths[0]);require(isinstance(tex,U.Texture2D),'Texture2D required')
            if tex.get_name()!=name:require(U.EditorAssetLibrary.rename_asset(tex.get_path_name(),dest+'/'+name),'Texture rename failed');tex=U.load_asset(dest+'/'+name)
            tex.set_editor_property('srgb',kind=='Base')
            tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_DEFAULT if kind=='Base' else U.TextureCompressionSettings.TC_GRAYSCALE)
            tex.set_editor_property('flip_green_channel',False);tex.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
            require(U.EditorAssetLibrary.save_loaded_asset(tex,False),'Texture save failed');textures[role+'_'+kind]=tex
        material_rows[role]=material(p,role,textures)
    I=module('_coastal_import','scripts/game/import_navigation_runtime.py');I.common.DEST=dest;I.common.enable_interchange_fbx()
    source=ROOT/p['source_directory'];override,settings=I.pipeline(source/(p['asset_name']+'.fbx'))
    task=U.AssetImportTask();task.filename=str(source/(p['asset_name']+'.fbx'));task.destination_path=dest;task.automated=True;task.save=False;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    require(len(task.imported_object_paths)==1,'One tree mesh expected');mesh=U.load_asset(task.imported_object_paths[0]);require(isinstance(mesh,U.StaticMesh),'Mesh import failed')
    require(mesh.get_name()==p['asset_name'],'Unexpected imported mesh name')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in manifest['lods'][1:]:require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'],'Custom LOD import failed')
    slots=[str(v.get_editor_property('imported_material_slot_name')) for v in mesh.get_editor_property('static_materials')]
    mapping={'island_tree_01':'Trunk','island_tree_01_leaves':'Leaves','island_tree_01_branches':'Branches'}
    require(set(slots)==set(mapping),'Imported material role names differ: '+str(slots))
    for i,slot in enumerate(slots):mesh.set_material(i,material_rows[mapping[slot]])
    for row in manifest['lods']:
        lod=row['lod'];require(mesh.get_num_triangles(lod)==row['triangles'],'Native LOD triangle count differs')
        for section in range(mesh.get_num_sections(lod)):
            slot=sub.get_lod_material_slot(mesh,lod,section)
            sub.enable_section_collision(mesh,slots[slot]!='island_tree_01_leaves',lod,section)
    mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    require(sub.set_lod_screen_sizes(mesh,p['lod_screens']),'LOD screen-size save failed')
    require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed')
    return {'mesh':mesh.get_path_name(),'slots':slots,'textures':{k:v.get_path_name() for k,v in textures.items()},'materials':{k:v.get_path_name() for k,v in material_rows.items()}}

def main(mode,run_id):
    require(mode in ['IMPORT','REPAIR','SURVEY','PREVIEW','REFINE','SAVE','AUDIT','RESTORE','CLEARANCE'],'Unknown coastal tree operation')
    require(re.fullmatch('[a-zA-Z0-9_-]{1,70}',run_id),'Fresh safe run ID required')
    out=ROOT/'gates/mcp'/run_id;require(not out.exists(),'Preserve previous receipt');out.mkdir(parents=True)
    r={'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        p=read(ROOT/'scripts/game/environment_coastal_trees.json');source=ROOT/p['source_directory'];manifest=read(source/'manifest.json')
        for file,digest in manifest['files'].items():require(sha(source/file)==digest,'Authored tree changed: '+file)
        N=module('_coastal_world','scripts/game/make_navigation_scene.py');O=module('_coastal_observe','scripts/game/assign_production_cockpit.py');Q=module('_coastal_probe','scripts/game/probe_journey_spawn.py')
        world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem)
        require(world.get_outermost().get_path_name()==MAP and not level.is_in_play_in_editor(),'Production editor required')
        require(set(O.dirty_package_names(U))<=({MAP} if mode in ['SAVE','RESTORE','CLEARANCE','SURVEY','REFINE','AUDIT'] else set()),'Unrelated dirty packages')
        before=O.observe(U,N);r['world_before']=before
        owned=[a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('EF4_Coastal_')]
        if mode=='IMPORT':r['imported']=import_assets(p,manifest,world)
        elif mode=='REPAIR':
            mesh=U.load_asset(p['destination']+'/'+p['asset_name']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
            require(mesh.get_num_triangles(3)==11972,'Inspected prior LOD3 differs')
            require(sub.import_lod(mesh,3,str(source/'SM_CoastalTree_01_LOD3.fbx'))==3,'Repaired LOD3 import failed')
            require(mesh.get_num_triangles(3)==manifest['lods'][3]['triangles'],'Repaired triangle count differs')
            for lod in range(4):
                for section in range(mesh.get_num_sections(lod)):
                    slot=sub.get_lod_material_slot(mesh,lod,section);sub.enable_section_collision(mesh,slot!=1,lod,section)
            require(sub.set_lod_screen_sizes(mesh,p['lod_screens']),'Preserved thresholds failed')
            require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Repaired mesh save failed')
        elif mode in ['SURVEY','PREVIEW','REFINE']:
            require(mode!='PREVIEW' or not owned,'Preview already exists')
            mesh=U.load_asset(p['destination']+'/'+p['asset_name']);require(mesh,'Missing prepared tree')
            # Ground-only rays avoid water, foliage crowns and gameplay actors.
            grounds=[a for a in actors.get_all_level_actors() if any('SM_NAV_' in str(c.get_editor_property('static_mesh')) for c in a.get_components_by_class(U.StaticMeshComponent))]
            ignored=[a for a in actors.get_all_level_actors() if a not in grounds];r['survey']=[];r['created']=[]
            for index,(x,y,yaw,scale) in enumerate(p.get('survey_candidates_cm',p['placement_candidates_cm']) if mode=='SURVEY' else p['placement_candidates_cm']):
                hit=U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,20000),U.Vector(x,y,-100),U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False)
                row=Q.hit_record(U,hit);valid=row['blocking_hit'] and row['impact_point_cm'][2]>30 and row['impact_normal'][2]>.65
                r['survey'].append({'index':index,'candidate':[x,y,yaw,scale],'accepted':valid,'hit':row})
                if not valid or mode=='SURVEY':continue
                z=row['impact_point_cm'][2]-p['root_sink_cm'];a=next((v for v in owned if v.get_actor_label()=='EF4_Coastal_'+str(index).zfill(2)),None) if mode=='REFINE' else actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(x,y,z),U.Rotator(roll=0,pitch=0,yaw=yaw))
                require(a,'Tree spawn/identity failed');a.set_actor_location_and_rotation(U.Vector(x,y,z),U.Rotator(roll=0,pitch=0,yaw=yaw),False,True);a.set_actor_label('EF4_Coastal_'+str(index).zfill(2));a.set_actor_scale3d(U.Vector(scale,scale,scale));a.set_editor_property('tags',[U.Name(p['scene_tag'])])
                c=a.static_mesh_component;c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(mesh);c.set_collision_profile_name('BlockAll');c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);c.set_editor_property('can_ever_affect_navigation',False)
                if mode=='PREVIEW':r['created'].append(a.get_path_name())
            require(sum(v['accepted'] for v in r['survey'])>=6,'Too few supported trees; inspect survey')
        else:
            require(owned,'Missing tree preview');r['trees']={}
            mesh=U.load_asset(p['destination']+'/'+p['asset_name']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
            require(mesh.get_num_lods()==4,'Four authored LODs required')
            r['lod_triangles']=[mesh.get_num_triangles(i) for i in range(4)];r['lod_screens']=list(sub.get_lod_screen_sizes(mesh))
            r['section_collision']=[[sub.is_section_collision_enabled(mesh,lod,section) for section in range(mesh.get_num_sections(lod))] for lod in range(4)]
            r['section_materials']=[[sub.get_lod_material_slot(mesh,lod,section) for section in range(mesh.get_num_sections(lod))] for lod in range(4)]
            require(r['section_materials'][0]==[0,1,2] and r['section_collision'][0]==[True,False,True],'LOD0 wood-only collision differs')
            require(all(sorted(v)==[0,1,2] for v in r['section_materials']),'All LODs must retain trunk, leaves and branches')
            require(all(flags==[slot!=1 for slot in slots] for flags,slots in zip(r['section_collision'],r['section_materials'])),'Wood-only section collision differs')
            require(r['lod_triangles']==[v['triangles'] for v in manifest['lods']],'Saved LODs differ')
            require(all(abs(a-b)<1e-6 for a,b in zip(r['lod_screens'],p['lod_screens'])),'Saved LOD thresholds differ')
            require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Unexpected Nanite')
            I=module('_coastal_facts','scripts/game/import_navigation_runtime.py');r['bounds']=I.common.mesh_bounds(mesh)
            for actual,wanted in zip([r['bounds']['min_cm'],r['bounds']['max_cm']],[[min(v['bounds_unreal_cm'][0][axis] for v in manifest['lods']) for axis in range(3)],[max(v['bounds_unreal_cm'][1][axis] for v in manifest['lods']) for axis in range(3)]]):
                require(max(abs(a-b) for a,b in zip(actual,wanted))<.05,'Native source bounds/axes differ')
            r['material_bindings']=[mesh.get_material(i).get_path_name() for i in range(3)]
            require(r['material_bindings']==[p['destination']+'/M_Coastal_'+role+'.M_Coastal_'+role for role in ['Trunk','Leaves','Branches']],'Saved material bindings differ')
            for a in owned:
                require(a.static_mesh_component.static_mesh==mesh,'Tree binding differs')
                rotation=a.get_actor_rotation();require(abs(rotation.pitch)<1e-4 and abs(rotation.roll)<1e-4,'Tree is not upright')
                r['trees'][a.get_actor_label()]={'path':a.get_path_name(),'location':Q.xyz(a.get_actor_location()),'scale':Q.xyz(a.get_actor_scale3d())}
                if mode=='RESTORE':require(actors.destroy_actor(a),'Preview removal failed')
            if mode=='CLEARANCE':
                ignored=[a for a in actors.get_all_level_actors() if a not in owned];r['queries']=[]
                tree=next(a for a in owned if a.get_actor_label()=='EF4_Coastal_00');origin=tree.get_actor_location()
                yaw=math.radians(tree.get_actor_rotation().yaw);scale=tree.get_actor_scale3d().x
                def rotate(v):return U.Vector(v[0]*math.cos(yaw)-v[1]*math.sin(yaw),v[0]*math.sin(yaw)+v[1]*math.cos(yaw),v[2])
                centre=origin+rotate(manifest['positive_trunk_local_unreal_cm'])*scale;normal=rotate(manifest['positive_trunk_normal_unreal'])
                positive=U.SystemLibrary.line_trace_single_by_profile(world,centre+normal*200,centre-normal*100,U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False)
                r['positive_trunk']=Q.hit_record(U,positive);require(r['positive_trunk']['blocking_hit'],'Positive tree trunk control missed')
                for name,start,end,size in [('departure_additions',U.Vector(0,-13274.336,1000),U.Vector(0,76725.665,1000),U.Vector(1750,250,1000)),('dock_additions',U.Vector(7965,-19000,210),U.Vector(8500,-16200,210),U.Vector(35,35,90))]:
                    hit=U.SystemLibrary.box_trace_single_by_profile(world,start,end,size,U.Rotator(),U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False)
                    row=Q.hit_record(U,hit);r['queries'].append({'name':name,'hit':row});require(not row['blocking_hit'],'Tree obstructs route: '+name)
            if mode in ['SAVE','RESTORE']:require(level.save_current_level(),'Explicit level save failed')
        after=O.observe(U,N);comparison=json.loads(json.dumps(after))
        for path in r.get('created',[]):comparison['actors'].pop(path)
        if mode=='REFINE':
            before_comparison=json.loads(json.dumps(before))
            for a in owned:
                before_comparison['actors'].pop(a.get_path_name());comparison['actors'].pop(a.get_path_name())
            N.C.equal(before_comparison,comparison,'Other world fields preserved by tree pose refinement')
        elif mode!='RESTORE':N.C.equal(before,comparison,'Existing world fields preserved')
        r['world_after']=after;r['dirty_after']=O.dirty_package_names(U);r['result']='COASTAL_TREE_'+mode
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n',encoding='utf-8')
    require(r['result']!='FAIL',r.get('error','Tree operation failed'))
    return json.dumps({'result':r['result'],'pid':os.getpid(),'receipt':str(out/'result.json'),'created':r.get('created',[]),'dirty_after':r['dirty_after']})

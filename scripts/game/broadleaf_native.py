"""Serial Unreal MCP preparation of a source-reviewed, unassigned coastal crown."""
from pathlib import Path
import gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_broadleaf_shared',ROOT/'scripts/game/aircraft_fittings_native.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
S,N,O,F,I=A.S,A.N,A.O,A.F,A.I
E=U.MaterialEditingLibrary
PROFILE=ROOT/'scripts/game/broadleaf_forest.json'
ROLES=['Trunk','Leaves','Branches']
def asset(p,name):return p['destination']+'/'+name
def texture_path(p,role,kind):return asset(p,'T_Crown_'+role+'_'+kind)
def texture_facts(p):
    result={};loaded={}
    for role in ROLES:
        for kind in ['Base','Normal','Rough']+(['Alpha'] if role=='Leaves' else []):loaded[role+'_'+kind]=U.load_asset(texture_path(p,role,kind))
    S.require(all(isinstance(t,U.Texture2D) for t in loaded.values()),'Prepared textures missing')
    U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll')
    for key,t in loaded.items():
        role,kind=key.split('_');v=dict(path=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')),green_flip=t.get_editor_property('flip_green_channel'),virtual=t.get_editor_property('virtual_texture_streaming'))
        S.require(v['size']==[2048,2048] and v['srgb']==(kind=='Base') and v['green_flip']==(kind=='Normal') and not v['virtual'],'Texture encoding differs '+key)
        result[key]=v
    return result
def import_textures(p):
    folder=ROOT/'artifacts/environment/forest-source/island_tree_02';pins=S.read(folder/'provenance.json')['files']
    for role,prefix in [('Trunk','island_tree_02'),('Leaves','island_tree_02_leaves'),('Branches','island_tree_02_branches')]:
        for kind,suffix in [('Base','diff'),('Normal','nor_gl'),('Rough','rough')]+([('Alpha','alpha')] if role=='Leaves' else []):
            ext='.jpg' if role=='Trunk' and kind=='Base' else '.exr' if role=='Trunk' else '.png';file=folder/'textures'/(prefix+'_'+suffix+'_2k'+ext)
            S.require(S.sha(file)==pins['textures/'+file.name]['sha256'],'Pinned texture differs')
            path=texture_path(p,role,kind);S.require(not U.EditorAssetLibrary.does_asset_exist(path),'Inspect partial texture import')
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=p['destination'];task.destination_name=path.rsplit('/',1)[-1];task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One texture expected');t=U.load_asset(task.imported_object_paths[0])
            S.require(t.get_path_name().split('.')[0]==path,'Texture identity differs')
            for key,value in dict(srgb=kind=='Base',compression_settings=U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_BC7 if kind=='Base' else U.TextureCompressionSettings.TC_GRAYSCALE,flip_green_channel=kind=='Normal').items():t.set_editor_property(key,value)
            t.set_virtual_texture_streaming(False);U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll');S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Texture save failed')
    return texture_facts(p)
def build_materials(p):
    texture_facts(p);rows={}
    for role in ROLES:
        name='M_Crown_'+role;S.require(not U.EditorAssetLibrary.does_asset_exist(asset(p,name)),'Inspect partial material creation')
        mat=U.AssetToolsHelpers.get_asset_tools().create_asset(name,p['destination'],U.Material,U.MaterialFactoryNew());leaf=role=='Leaves'
        for key,value in dict(two_sided=leaf,blend_mode=U.BlendMode.BLEND_MASKED if leaf else U.BlendMode.BLEND_OPAQUE,shading_model=U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if leaf else U.MaterialShadingModel.MSM_DEFAULT_LIT,opacity_mask_clip_value=p['leaf_alpha_clip'],used_with_instanced_static_meshes=True).items():mat.set_editor_property(key,value)
        coord=E.create_material_expression(mat,U.MaterialExpressionTextureCoordinate,-900,0);coord.set_editor_property('u_tiling',15.0 if role=='Branches' else 1.0);coord.set_editor_property('v_tiling',3.4 if role=='Branches' else 1.0)
        nodes={}
        for kind in ['Base','Normal','Rough']+(['Alpha'] if leaf else []):
            node=E.create_material_expression(mat,U.MaterialExpressionTextureSample,-650,len(nodes)*180);nodes[kind]=node;node.set_editor_property('texture',U.load_asset(texture_path(p,role,kind)));node.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if kind=='Base' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
            S.require(E.connect_material_expressions(coord,'',node,'UVs'),'UV connection failed')
        base=nodes['Base'];base_pin='RGB'
        if leaf:
            tint=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector,-420,0);tint.set_editor_property('constant',U.LinearColor(*p['leaf_tint']))
            gain=E.create_material_expression(mat,U.MaterialExpressionMultiply,-180,0);S.require(E.connect_material_expressions(base,'RGB',gain,'A') and E.connect_material_expressions(tint,'',gain,'B'),'Leaf tint connection failed');base,base_pin=gain,''
            ss=E.create_material_expression(mat,U.MaterialExpressionMultiply,40,600);ss.set_editor_property('const_b',p['leaf_subsurface']);S.require(E.connect_material_expressions(base,base_pin,ss,'A') and E.connect_material_property(ss,'',U.MaterialProperty.MP_SUBSURFACE_COLOR),'Transmission connection failed')
            S.require(E.connect_material_property(nodes['Alpha'],'R',U.MaterialProperty.MP_OPACITY_MASK),'Opacity connection failed')
        S.require(E.connect_material_property(base,base_pin,U.MaterialProperty.MP_BASE_COLOR),'Base connection failed')
        S.require(E.connect_material_property(nodes['Rough'],'R',U.MaterialProperty.MP_ROUGHNESS),'Roughness connection failed')
        normal=nodes['Normal'];normal_pin='RGB'
        if role=='Branches':
            flat=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector,-420,400);flat.set_editor_property('constant',U.LinearColor(0,0,1,1));mix=E.create_material_expression(mat,U.MaterialExpressionLinearInterpolate,-180,400);mix.set_editor_property('const_alpha',.5)
            S.require(E.connect_material_expressions(flat,'',mix,'A') and E.connect_material_expressions(normal,'RGB',mix,'B'),'Normal strength connection failed');normal,normal_pin=mix,''
        S.require(E.connect_material_property(normal,normal_pin,U.MaterialProperty.MP_NORMAL),'Normal connection failed')
        specular=E.create_material_expression(mat,U.MaterialExpressionConstant,-150,750);specular.set_editor_property('r',p['specular'][role]);S.require(E.connect_material_property(specular,'',U.MaterialProperty.MP_SPECULAR),'Specular connection failed')
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Material compile failed '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed');rows[role]=dict(path=mat.get_path_name(),compile_errors=list(errors))
    return rows
def import_mesh(p,m):
    name=m['lods'][0]['name'];S.require(not U.EditorAssetLibrary.does_asset_exist(asset(p,name)),'Inspect partial mesh import');I.common.enable_interchange_fbx();source=ROOT/p['source_directory'];override,settings=I.pipeline(source/(name+'.fbx'))
    task=U.AssetImportTask();task.filename=str(source/(name+'.fbx'));task.destination_path=p['destination'];task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);S.require(len(task.imported_object_paths)==1,'One crown expected');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name().split('.')[0]==asset(p,name),'Mesh identity differs')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in m['lods'][1:]:S.require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'],'LOD import failed')
    slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')];S.require(slots==m['lods'][0]['materials'],'Source role order differs')
    for index,role in enumerate(ROLES):mesh.set_material(index,U.load_asset(asset(p,'M_Crown_'+role)))
    for lod in range(4):
        for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
        build=sub.get_lod_build_settings(mesh,lod)
        for key,value in dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False).items():build.set_editor_property(key,value)
        sub.set_lod_build_settings(mesh,lod,build)
    S.require(sub.set_lod_screen_sizes(mesh,p['lod_screens']),'LOD screen save failed')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Mesh save failed');return dict(pipeline=settings,facts=mesh_facts(p,m))
def mesh_facts(p,m):
    mesh=U.load_asset(asset(p,m['lods'][0]['name']));S.require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==4,'Four native LODs required');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    tris=[mesh.get_num_triangles(i) for i in range(4)];S.require(tris==[r['triangles'] for r in m['lods']],'LOD triangles differ')
    S.require(all(mesh.get_num_sections(i)==3 and sub.get_num_uv_channels(mesh,i)==1 for i in range(4)),'Three roles and one UV channel required')
    S.require(all(not sub.is_section_collision_enabled(mesh,i,j) for i in range(4) for j in range(3)) and I.common.collision_facts(mesh)['simple_count']==0,'Forest render-only collision required')
    S.require([mesh.get_material(i).get_path_name().split('.')[0] for i in range(3)]==[asset(p,'M_Crown_'+role) for role in ROLES],'Materials differ')
    return dict(mesh=mesh.get_path_name(),triangles=tris,bounds=I.common.mesh_bounds(mesh),screens=list(sub.get_lod_screen_sizes(mesh)),collision=I.common.collision_facts(mesh))
def render_readback(p,m,lod,out):
    mesh=U.load_asset(asset(p,m['lods'][0]['name']));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);sections=[]
    for section in range(mesh.get_num_sections(lod)):
        vertices,indices,normals,uvs,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section)
        sections.append(dict(slot=sub.get_lod_material_slot(mesh,lod,section),indices=list(indices),vertices=[[v.x,v.y,v.z,n.x,n.y,n.z,uv.x,uv.y] for v,n,uv in zip(vertices,normals,uvs)]))
    file=out/'render.json.gz';F.world_file(file,dict(lod=lod,mesh=mesh.get_path_name(),sections=sections,source_manifest_sha256=S.sha(ROOT/p['source_directory']/'manifest.json')));return dict(file=file.relative_to(ROOT).as_posix(),sha256=S.sha(file))
def main(mode,run_id):
    S.require(mode in ['INSPECT','TEXTURES','MATERIALS','MESH','AUDIT','VIEW','FINISH','READBACK0','READBACK1','READBACK2','READBACK3'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Defined crown operation required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,scene_changed=False)
    try:
        p=S.read(PROFILE);m=S.read(ROOT/p['source_directory']/'manifest.json');S.require(all(S.sha(ROOT/p['source_directory']/k)==v for k,v in m['files'].items()),'Source pin differs')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean production editor required')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before);expected=json.loads(gzip.decompress((ROOT/'gates/mcp/shadow-policy-fresh-finish-1/world-after.json.gz').read_bytes()));S.compare_world(before,expected,N.C)
        r['selected']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
        if mode=='INSPECT':
            S.require(p['stage']=='EXPORTED' and S.read(ROOT/'gates/forest-source/fbx-verification.json')['result']=='PASS','Verified source required');r['destination_before']=U.EditorAssetLibrary.list_assets(p['destination'],True,False);S.require(not r['destination_before'],'Inspect existing destination')
            current=A.packages();S.require(current==S.read(ROOT/'gates/mcp/shadow-policy-fresh-finish-1/result.json')['packages'],'Native baseline differs');F.write(out/'packages.json',current);p.update(stage='NATIVE_READY',baseline_packages=(out/'packages.json').relative_to(ROOT).as_posix(),original_game_view=bool(level.editor_get_game_view()))
        elif mode=='TEXTURES':S.require(p['stage']=='NATIVE_READY','Inspected native required');r['textures']=import_textures(p);p['stage']='TEXTURES_READY'
        elif mode=='MATERIALS':S.require(p['stage']=='TEXTURES_READY','Prepared textures required');r['materials']=build_materials(p);p['stage']='MATERIALS_READY'
        elif mode=='MESH':S.require(p['stage']=='MATERIALS_READY','Prepared materials required');r['mesh']=import_mesh(p,m);p.update(stage='PREPARED_UNASSIGNED',save_pid=os.getpid())
        elif mode=='AUDIT':r.update(textures=texture_facts(p),mesh=mesh_facts(p,m))
        elif mode.startswith('READBACK'):S.require(p['stage']=='PREPARED_UNASSIGNED','Prepared crown required');r['readback']=render_readback(p,m,int(mode[-1]),out)
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode=='FINISH':level.editor_set_game_view(p['original_game_view'])
        after=O.observe(U,N);S.compare_world(after,before,N.C);F.world_file(out/'world-after.json.gz',after);current=A.packages();prior=S.read(ROOT/p['baseline_packages']);S.require(all(current[k]==v for k,v in prior.items()),'Prior native bytes changed');S.require(all(k.startswith(p['destination'].removeprefix('/Game/')+'/') for k in set(current)-set(prior)),'Unexpected new asset')
        r.update(packages=current,actors=len(after['actors']),dirty_after=O.dirty_package_names(U),result='BROADLEAF_'+mode+'_PASS');S.require(not r['dirty_after'],'Unexpected dirty package');F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Crown operation failed'));return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))

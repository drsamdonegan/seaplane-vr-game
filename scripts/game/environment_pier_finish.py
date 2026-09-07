"""Serial Unreal MCP import, preview and persistence of the fixed pier finish."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
def require(v,m):
    if not v:raise RuntimeError(m)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def module(n,p):
    s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def node(mat,cls,**props):
    n=E.create_material_expression(mat,getattr(U,'MaterialExpression'+cls),0,0)
    for k,v in props.items():n.set_editor_property(k,v)
    return n
def con(a,b,pin,out=''):require(E.connect_material_expressions(a,out,b,pin),'Shader link failed')
def output(a,p,out=''):require(E.connect_material_property(a,out,getattr(U.MaterialProperty,'MP_'+p)),'Shader output failed')
def create(p):
    dest=p['destination'];existing=U.EditorAssetLibrary.list_assets(dest,True,False)
    require(not existing or set(x.split('.')[0] for x in existing)=={dest+'/M_PierBoards'},'Inspect existing candidate first')
    at=U.AssetToolsHelpers.get_asset_tools()
    def mat(name):
        m=U.load_asset(dest+'/'+name) if U.EditorAssetLibrary.does_asset_exist(dest+'/'+name) else None
        if m:
            require(name=='M_PierBoards','Only the inspected partial graph may be resumed')
            for n in E.get_material_expressions(m):E.delete_material_expression(m,n)
            return m
        return at.create_asset(name,dest,U.Material,U.MaterialFactoryNew())
    boards=mat('M_PierBoards');uv=node(boards,'TextureCoordinate');textures={}
    for kind,name,sampler in [('Base','BaseColor','COLOR'),('Normal','Normal','NORMAL'),('ARM','ARM','MASKS')]:
        tex=U.load_asset('/Game/SeaplaneVR/Materials/DockWood_V1/T_DockWood_'+name);require(tex,'Existing scanned wood missing')
        textures[kind]=node(boards,'TextureSample',texture=tex,sampler_type=getattr(U.MaterialSamplerType,'SAMPLERTYPE_'+sampler));con(uv,textures[kind],'UVs')
    tint=node(boards,'VectorParameter',parameter_name=U.Name('PierTint'),default_value=U.LinearColor(*p['wood_tint'],1))
    color=node(boards,'Multiply');con(textures['Base'],color,'A','RGB');con(tint,color,'B','RGB')
    varied=node(boards,'Multiply');con(color,varied,'A');con(node(boards,'VertexColor'),varied,'B')
    output(varied,'BASE_COLOR');output(textures['Normal'],'NORMAL','RGB');output(textures['ARM'],'ROUGHNESS','G');output(textures['ARM'],'AMBIENT_OCCLUSION','R')
    projected=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Materials/DockWood_V1/M_DockWood_V1',dest+'/M_PierProjected')
    old=E.get_material_property_input_node(projected,U.MaterialProperty.MP_BASE_COLOR)
    tint=node(projected,'VectorParameter',parameter_name=U.Name('PierTint'),default_value=U.LinearColor(*p['wood_tint'],1))
    mul=node(projected,'Multiply');con(old,mul,'A','RGB');con(tint,mul,'B','RGB');output(mul,'BASE_COLOR')
    iron=mat('M_PierIron');output(node(iron,'Constant3Vector',constant=U.LinearColor(.018,.020,.019,1)),'BASE_COLOR')
    output(node(iron,'Constant',r=.65),'METALLIC');output(node(iron,'Constant',r=.62),'ROUGHNESS')
    for m in [boards,projected,iron]:
        errors=E.recompile_material(m);require(errors is not None and not list(errors),'Shader compile failed '+str(errors))
        require(U.EditorAssetLibrary.save_loaded_asset(m,False),'Parent save failed')
    for name,parent in [('MI_PierBoards',boards),('MI_PierProjected',projected),('MI_PierGangway',projected)]:
        mi=at.create_asset(name,dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());E.set_material_instance_parent(mi,parent)
        E.set_material_instance_vector_parameter_value(mi,'PierTint',U.LinearColor(*p['wood_tint'],1))
        if name=='MI_PierGangway':E.set_material_instance_scalar_parameter_value(mi,'DeckGrainAlongX',0)
        E.update_material_instance(mi);require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Instance save failed')
    I=module('_pier_import','scripts/game/import_navigation_runtime.py');I.common.DEST=dest;I.common.enable_interchange_fbx()
    source=ROOT/p['source_directory'];manifest=read(source/'manifest.json');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in p['parts']:
        name=row['name'];override,_=I.pipeline(source/(name+'.fbx'));task=U.AssetImportTask()
        task.filename=str(source/(name+'.fbx'));task.destination_path=dest;task.automated=True;task.save=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        require(len(task.imported_object_paths)==1,'One pier mesh expected');mesh=U.load_asset(task.imported_object_paths[0]);require(mesh.get_name()==name,'Unexpected imported name')
        require(sub.import_lod(mesh,1,str(source/(name+'_LOD1.fbx')))==1,'Pier LOD import failed')
        slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
        require(set(slots)=={'PierWood','PierIron'},'Pier material roles differ: '+str(slots))
        for i,slot in enumerate(slots):mesh.set_material(i,U.load_asset(dest+('/MI_PierBoards' if slot=='PierWood' else '/M_PierIron')))
        for lod in range(2):
            for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
        require(sub.set_lod_screen_sizes(mesh,[1,.10]),'Pier LOD thresholds failed')
        require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Pier mesh save failed')

def facts(p):
    I=module('_pier_facts','scripts/game/import_s21.py');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);source=ROOT/p['source_directory'];manifest=read(source/'manifest.json');rows=[]
    for row in p['parts']:
        mesh=U.load_asset(p['destination']+'/'+row['name']);require(isinstance(mesh,U.StaticMesh),'Pier mesh missing')
        wanted=[r for r in manifest['assets'] if r['part']==row['name']]
        require(mesh.get_num_lods()==2,'Two pier LODs required')
        for w in wanted:require(mesh.get_num_triangles(w['lod'])==w['triangles'],'Pier LOD triangles differ')
        b=I.mesh_bounds(mesh)
        for a,v in zip([b['min_cm'],b['max_cm']],wanted[0]['bounds_unreal_cm']):require(max(abs(x-y) for x,y in zip(a,v))<.04,'Pier bounds/axes differ')
        collision=I.collision_facts(mesh);require(collision['simple_count']==0,'No new collision primitives allowed')
        require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Unexpected Nanite')
        rows.append({'mesh':mesh.get_path_name(),'bounds':b,'triangles':[mesh.get_num_triangles(i) for i in range(2)],'screen_sizes':list(sub.get_lod_screen_sizes(mesh)),'materials':[mesh.get_material(i).get_path_name() for i in range(2)],'collision':collision})
    colors={}
    for name in ['MI_PierBoards','MI_PierProjected','MI_PierGangway']:
        mi=U.load_asset(p['destination']+'/'+name);c=E.get_material_instance_vector_parameter_value(mi,'PierTint');colors[name]=[c.r,c.g,c.b,c.a]
        require(max(abs(a-b) for a,b in zip(colors[name],p['wood_tint']+[1]))<1e-6,'Saved pier tint differs')
    return {'meshes':rows,'tints':colors}

def main(mode,run_id):
    require(mode in ['INSPECT','IMPORT','PREVIEW','TUNE','SAVE','AUDIT','RESTORE'],'Fixed pier mode required');require(re.fullmatch('[a-zA-Z0-9_-]{1,70}',run_id),'Fresh safe run ID required')
    out=ROOT/'gates/mcp'/run_id;require(not out.exists(),'Preserve previous receipt');out.mkdir(parents=True)
    r={'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        p=read(ROOT/'scripts/game/environment_pier_finish.json');source=ROOT/p['source_directory'];manifest=read(source/'manifest.json')
        require(not p.get('superseded_by') or mode in ['INSPECT','AUDIT'],'Pier finishing continues in the recorded overlay; legacy mutations are closed')
        for name,h in manifest['files'].items():require(hashlib.sha256((source/name).read_bytes()).hexdigest()==h,'Source changed')
        N=module('_pier_nav','scripts/game/make_navigation_scene.py');O=module('_pier_observe','scripts/game/assign_production_cockpit.py');world=N.world(U)
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);require(world.get_outermost().get_path_name()==MAP and not level.is_in_play_in_editor(),'Production editor required')
        require(set(O.dirty_package_names(U))<=({MAP} if mode in ['SAVE','TUNE','AUDIT','RESTORE'] else {p['destination']+'/M_PierBoards'} if mode=='IMPORT' else set()),'Unrelated dirty content')
        r['before']=O.observe(U,N);components={}
        for row in p['parts']+p['material_only']:
            c=U.find_object(None,row['component']);require(isinstance(c,U.StaticMeshComponent),'Expected pier component')
            require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics(),'Render component required')
            expected=row['mesh_path'] if mode in ['INSPECT','IMPORT','PREVIEW'] or 'name' not in row else p['destination']+'/'+row['name']+'.'+row['name']
            require(c.get_editor_property('static_mesh').get_path_name()==expected,'Pier mesh changed');components[row['component']]=c
        if mode=='IMPORT':create(p)
        if mode in ['PREVIEW','RESTORE']:
            for row in p['parts']+p['material_only']:
                c=components[row['component']];c.modify()
                if mode=='RESTORE':c.set_static_mesh(U.load_asset(row['mesh_path']));c.set_editor_property('override_materials',[U.load_asset(row['material'])])
                elif 'name' in row:
                    mesh=U.load_asset(p['destination']+'/'+row['name']);c.set_static_mesh(mesh);c.set_editor_property('override_materials',[mesh.get_material(i) for i in range(2)])
                else:c.set_material(0,U.load_asset(p['destination']+('/MI_PierGangway' if 'SeaplaneGangway_0' in row['component'] else '/MI_PierProjected')))
        if mode=='TUNE':
            for name in ['MI_PierBoards','MI_PierProjected','MI_PierGangway']:
                mi=U.load_asset(p['destination']+'/'+name);E.set_material_instance_vector_parameter_value(mi,'PierTint',U.LinearColor(*p['wood_tint'],1));E.update_material_instance(mi);require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Tuned wood save failed')
        if mode in ['SAVE','RESTORE']:require(level.save_current_level(),'Explicit pier map save failed')
        if mode not in ['INSPECT','RESTORE']:r['assets']=facts(p)
        r['after']=O.observe(U,N);normal=json.loads(json.dumps(r['after']))
        if mode in ['PREVIEW','RESTORE']:
            for path,c in components.items():
                a=c.get_owner().get_path_name()
                for key in ['mesh','materials','override_materials']:normal['actors'][a]['components'][path][key]=r['before']['actors'][a]['components'][path][key]
        N.C.equal(r['before'],normal,'Only reviewed pier mesh/material fields may change')
        r['dirty_after']=O.dirty_package_names(U);r['result']='PIER_FINISH_'+mode
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n',encoding='utf-8')
    require(r['result']!='FAIL',r.get('error','Pier operation failed'))
    return json.dumps({'result':r['result'],'pid':r['pid'],'receipt':str(out/'result.json'),'dirty_after':r['dirty_after']})

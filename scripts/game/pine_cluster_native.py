"""Serial Unreal MCP preparation for a five-role distant foliage candidate."""
from pathlib import Path
import gzip,hashlib,importlib.util,json,os,re,traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary
ROLES=['pine_tree_01_bark','pine_tree_01_trunk_b','pine_tree_01_twig','pine_tree_01_dead_branches','pine_tree_01_twig_cluster']
MODES={'INSPECT','STATUS','MATERIAL','IMPORT_BASE','IMPORT_NORMAL','IMPORT_PACKED','IMPORT_MESH','AUDIT','READBACK0','READBACK1','READBACK2','READBACK3'}

def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file)
    v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);return v

F=module('_cluster_forest','pine_forest_trial.py')
S,N,O=F.S,F.N,F.O
I=module('_cluster_import','import_navigation_runtime.py')
M=module('_cluster_mesh','pine_cluster_mesh.py')

def packages(p):return {p['destination']+'/'+n for n in [p['asset_name'],p['material_name'],'T_PineCluster_base','T_PineCluster_normal','T_PineCluster_packed']}
def texture_path(p,channel):return p['destination']+'/T_PineCluster_'+channel

def transient_preflight():
    material=U.new_object(U.Material);rows={}
    for name in ['TextureSample','Constant3Vector','Custom','VertexInterpolator','Multiply','ComponentMask']:
        node=E.create_material_expression(material,getattr(U,'MaterialExpression'+name));S.require(node,'Missing expression '+name)
        rows[name]=dict(inputs=list(E.get_material_expression_input_names(node)),outputs=list(E.get_material_expression_output_names(node)))
    S.require(len(rows['VertexInterpolator']['inputs'])==1,'Single vertex interpolator input required: '+str(rows))
    S.require(hasattr(U.TextureCompressionSettings,'TC_BC7'),'BC7 RGB texture compression required')
    return dict(transient_only=True,expressions=rows,BC7_available=True)

def textures(p):
    result={};world=N.world(U)
    loaded={channel:U.load_asset(texture_path(p,channel)) for channel in ['base','normal','packed']}
    S.require(all(isinstance(t,U.Texture2D) for t in loaded.values()),'All three saved atlas assets required')
    # Fresh load queues compilation; the barrier must follow loading all assets.
    U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
    for channel in ['base','normal','packed']:
        t=loaded[channel]
        v=dict(path=t.get_path_name(),srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')),
            size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],coverage=t.get_editor_property('do_scale_mips_for_alpha_coverage'),
            thresholds=[getattr(t.get_editor_property('alpha_coverage_thresholds'),k) for k in ['x','y','z','w']],
            virtual=t.get_editor_property('virtual_texture_streaming'),green_flip=t.get_editor_property('flip_green_channel'))
        S.require(v['size']==[4096,4096] and v['srgb']==(channel=='base') and not v['virtual'] and not v['green_flip'],'Texture encoding differs: '+str(v))
        S.require(t.get_editor_property('compression_settings')==U.TextureCompressionSettings.TC_BC7,'RGB BC7 storage required')
        S.require(v['coverage']==(channel=='base'),'Only base alpha may receive coverage scaling')
        if channel=='base':S.require(max(abs(a-b) for a,b in zip(v['thresholds'],[0,0,0,p['alpha_coverage_threshold']]))<1e-6,'Alpha coverage threshold differs')
        result[channel]=v
    return result

def import_texture(p,m,channel):
    path=texture_path(p,channel);S.require(not U.EditorAssetLibrary.does_asset_exist(path),'Inspect existing atlas before retry')
    task=U.AssetImportTask();task.filename=str(ROOT/m['textures'][channel]['file'])
    task.destination_path=p['destination'];task.destination_name=path.rsplit('/',1)[-1]
    task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One atlas import required')
    t=U.load_asset(task.imported_object_paths[0]);S.require(isinstance(t,U.Texture2D) and t.get_path_name().split('.')[0]==path,'Unexpected atlas identity')
    for k,v in dict(srgb=channel=='base',compression_settings=U.TextureCompressionSettings.TC_BC7,
            flip_green_channel=False,do_scale_mips_for_alpha_coverage=channel=='base',
            alpha_coverage_thresholds=U.Vector4(x=0,y=0,z=0,w=p['alpha_coverage_threshold'] if channel=='base' else 0)).items():t.set_editor_property(k,v)
    t.set_virtual_texture_streaming(False)
    U.SystemLibrary.execute_console_command(N.world(U),'Editor.AsyncTextureCompilationFinishAll')
    S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Explicit atlas save failed')
    return dict(path=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()])

def material_facts(p):
    mat=U.load_asset(p['destination']+'/'+p['material_name']);S.require(isinstance(mat,U.Material),'Cluster material missing')
    properties={k:mat.get_editor_property(k) for k in ['two_sided','tangent_space_normal','opacity_mask_clip_value','used_with_instanced_static_meshes','blend_mode','shading_model']}
    S.require(properties['two_sided'] and not properties['tangent_space_normal'] and properties['used_with_instanced_static_meshes'],'World-normal instanced foliage required')
    S.require(properties['blend_mode']==U.BlendMode.BLEND_MASKED and properties['shading_model']==U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,'Masked foliage required')
    S.require(abs(properties['opacity_mask_clip_value']-p['opacity_clip'])<1e-6,'Clip differs')
    nodes=E.get_material_expressions(mat)
    custom=[dict(code=n.get_editor_property('code'),description=n.get_editor_property('description')) for n in nodes if isinstance(n,U.MaterialExpressionCustom)]
    S.require(len(custom)==4 and sum(isinstance(n,U.MaterialExpressionVertexInterpolator) for n in nodes)==3,'Three inverse normal basis interpolators and decode required')
    return dict(path=mat.get_path_name(),properties={k:str(v) if not isinstance(v,(bool,int,float)) else v for k,v in properties.items()},custom=custom,
        outputs={prop:str(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+prop))) for prop in ['BASE_COLOR','NORMAL','ROUGHNESS','OPACITY_MASK','SUBSURFACE_COLOR']})

def build_material(p):
    textures(p);path=p['destination']+'/'+p['material_name'];S.require(not U.EditorAssetLibrary.does_asset_exist(path),'Inspect existing material before retry')
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset(p['material_name'],p['destination'],U.Material,U.MaterialFactoryNew())
    for k,v in dict(two_sided=True,tangent_space_normal=False,blend_mode=U.BlendMode.BLEND_MASKED,
            shading_model=U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,opacity_mask_clip_value=p['opacity_clip'],used_with_instanced_static_meshes=True).items():mat.set_editor_property(k,v)
    nodes=[]
    def node(name,**props):
        n=E.create_material_expression(mat,getattr(U,'MaterialExpression'+name),-1400+(len(nodes)%6)*240,(len(nodes)//6)*230);S.require(n,'Create expression failed')
        for k,v in props.items():n.set_editor_property(k,v)
        nodes.append(n);return n
    def link(a,output,b,pin):S.require(E.connect_material_expressions(a,output,b,pin),'Material link failed '+pin)
    def output(n,pin,prop):S.require(E.connect_material_property(n,pin,getattr(U.MaterialProperty,'MP_'+prop)),'Material output failed '+prop)
    def custom(code,inputs,desc):
        n=node('Custom',code=code,output_type=U.CustomMaterialOutputType.CMOT_FLOAT3,description=desc)
        entries=[]
        for name in inputs:
            entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(name));entries.append(entry)
        n.set_editor_property('inputs',entries)
        for name,(v,pin) in inputs.items():link(v,pin,n,name)
        return n
    samples={c:node('TextureSample',texture=U.load_asset(texture_path(p,c)),sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if c=='base' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR) for c in ['base','normal','packed']}
    tint=node('Constant3Vector',constant=U.LinearColor(*p['tint'],1));base=node('Multiply');link(samples['base'],'RGB',base,'A');link(tint,'',base,'B')
    output(base,'','BASE_COLOR');output(samples['base'],'A','OPACITY_MASK');output(samples['packed'],'G','ROUGHNESS')
    # Evaluate inverse-transpose basis in the vertex shader, where UE supplies the
    # actual HISM InstanceWorldToLocal. Pixel local-to-world can be component-only.
    basis=[]
    for axis in [(1,0,0),(0,1,0),(0,0,1)]:
        v=node('Constant3Vector',constant=U.LinearColor(*axis,1))
        n=custom('return mul(Axis,transpose(DFToFloat3x3(GetWorldToInstanceDF(Parameters))));',{'Axis':(v,'')},'Per-instance inverse-transpose normal basis')
        interp=node('VertexInterpolator');link(n,'',interp,'');basis.append(interp)
    normal=custom('float3 n=(Encoded*2.0-1.0)*float3(1,-1,1); return normalize(n.x*NX+n.y*NY+n.z*NZ);',
        dict(Encoded=(samples['normal'],'RGB'),NX=(basis[0],''),NY=(basis[1],''),NZ=(basis[2],'')),'Blender normal RGB decode and Unreal Y conversion')
    output(normal,'','NORMAL')
    transmission=node('Multiply');link(base,'',transmission,'A');link(samples['packed'],'R',transmission,'B')
    amount=node('Constant',r=.4);weighted=node('Multiply');link(transmission,'',weighted,'A');link(amount,'',weighted,'B');output(weighted,'','SUBSURFACE_COLOR')
    original=U.load_asset(p['near_leaves']);spec=E.get_material_property_input_node(original,U.MaterialProperty.MP_SPECULAR)
    S.require(isinstance(spec,U.MaterialExpressionConstant),'Inspect source foliage specular')
    output(node('Constant',r=spec.get_editor_property('r')),'','SPECULAR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Material compilation failed '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit material save failed')
    return dict(compile_errors=list(errors),facts=material_facts(p))

def main(mode,run_id):
    S.require(mode in MODES and re.fullmatch('[A-Za-z0-9_-]{1,70}',run_id),'Fixed mode/fresh ID required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve earlier receipt');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),mutation_started=False,native_scene_mutations=False)
    try:
        p=S.read(ROOT/'scripts/game/pine_cluster_native.json');S.require(p['phase'] in ['PREPARE_UNASSIGNED','PREPARED_UNASSIGNED'] and not p['native_scene_mutations_allowed'],'Unassigned preparation only')
        mutation=mode=='MATERIAL' or mode.startswith('IMPORT_')
        S.require(not mutation or p['phase']=='PREPARE_UNASSIGNED','Preparation finished; mutation campaign is closed')
        if p['phase']=='PREPARED_UNASSIGNED':
            S.require(all(S.sha(ROOT/'unreal/SeaplaneVR/Content'/name)==digest for name,digest in p['prepared_package_sha256'].items()),'Saved candidate package changed')
        source=ROOT/p['source_directory'];m=S.read(source/'manifest.json')
        S.require(S.sha(source/'manifest.json')==p['source_manifest_sha256'] and all(S.sha(source/n)==v for n,v in m['files'].items()),'Source pin differs')
        S.require(S.sha(ROOT/p['baseline_world'])==p['baseline_world_sha256'],'Saved world pin differs')
        S.require(not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(),'No PIE during preparation')
        before=O.observe(U,N);S.compare_world(before,json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes())),N.C)
        S.require(not O.dirty_package_names(U),'Inspect dirty packages before operation')
        F.world_file(out/'world-before.json.gz',before)
        r.update(actors=len(before['actors']),source_manifest_sha256=p['source_manifest_sha256'],helper_sha256=S.sha(Path(__file__)),mesh_helper_sha256=S.sha(ROOT/'scripts/game/pine_cluster_mesh.py'),
            assets_before=list(U.EditorAssetLibrary.list_assets(p['destination'],True,False)))
        S.require({a.split('.')[0] for a in r['assets_before']}<=packages(p),'Unexpected candidate asset')
        if mode=='INSPECT':r['preflight']=transient_preflight()
        elif mode=='STATUS':r['status']={a:U.load_asset(a).get_class().get_path_name() for a in r['assets_before']}
        else:
            if mutation:
                receipt=S.read(ROOT/'gates/mcp'/p['preflight_run_id']/'result.json')
                S.require(receipt['result']=='CLUSTER_INSPECT_PASS' and receipt['helper_sha256']==r['helper_sha256'] and receipt['mesh_helper_sha256']==r['mesh_helper_sha256'],'Current helper preflight required')
            if mode.startswith('IMPORT_') and mode!='IMPORT_MESH':
                r['mutation_started']=True;r['texture']=import_texture(p,m,mode.removeprefix('IMPORT_').lower())
            elif mode=='MATERIAL':r['mutation_started']=True;r['material']=build_material(p)
            elif mode=='IMPORT_MESH':r['mutation_started']=True;r['mesh']=M.build(p,m)
            elif mode.startswith('READBACK'):r['readback']=M.readback(p,m,int(mode[-1]),out)
            elif mode=='AUDIT':
                r['textures']=textures(p);r['material']=material_facts(p);r['mesh']=M.facts(p,m)
                r['referencers']={a:list(U.EditorAssetLibrary.find_package_referencers_for_asset(a,True)) for a in sorted(packages(p))}
                S.require(all(set(v)<=packages(p) for v in r['referencers'].values()),'Candidate has an external saved referencer')
        after=O.observe(U,N);S.compare_world(after,before,N.C);F.world_file(out/'world-after.json.gz',after)
        r['dirty_after']=O.dirty_package_names(U);S.require(not r['dirty_after'],'Explicit save did not leave clean packages')
        r['assets_after']=list(U.EditorAssetLibrary.list_assets(p['destination'],True,False));S.require({a.split('.')[0] for a in r['assets_after']}<=packages(p),'Unexpected resulting asset')
        r['result']='CLUSTER_'+mode+'_PASS'
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Preparation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),actors=r['actors'],assets=len(r['assets_after'])))

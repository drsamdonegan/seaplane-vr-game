"""Versioned extension of optical depth; keep the existing home material branch intact."""
from pathlib import Path
import copy,hashlib,json,math,os,re,traceback,shutil
ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water_depth.json'
CONSUMERS=('Depth colour with underwater path absorption','Clear shallow transmission with restrained grazing opacity','Shallow ambient optical scattering')

def recipe():return json.loads(CONFIG.read_text())

def source(N,p):
    folder=ROOT/p['source_directory'];m=json.loads((folder/'manifest.json').read_text())
    if m['result']!='ISLAND02_DEPTH_SOURCE_PASS':raise RuntimeError('Verified optical atlas required')
    if N.sha(folder/'T_Island02_Bathymetry.png')!=m['image_sha256'] or N.sha(folder/'depth.npz')!=m['arrays_sha256']:
        raise RuntimeError('Optical source changed')
    authored=folder/'authoring-config.json'
    if not authored.exists():
        if N.sha(CONFIG)!=m['recipe_sha256']:raise RuntimeError('Original atlas recipe must be preserved before changes')
        authored.write_bytes(CONFIG.read_bytes())
    if N.sha(authored)!=m['recipe_sha256']:raise RuntimeError('Pinned atlas recipe differs')
    original=json.loads(authored.read_text())
    for key in ('terrain_config','size','bounds_local_cm','maximum_depth_cm','uncovered_depth_cm','filter_sigma_pixels','border_blend_uv','minimum_ray_cosine'):
        if original[key]!=p[key]:raise RuntimeError('Version the optical source before changing '+key)
    terrain=json.loads((ROOT/p['terrain_config']).read_text());_,terrain_report=N.source(terrain)
    if terrain_report['source_sha256']!=m['terrain_source_sha256']:raise RuntimeError('Atlas terrain source differs')
    return folder,m,terrain

def normalized(value,material):return json.dumps(value,sort_keys=True).replace(material.get_path_name(),'MATERIAL')

def verify(N,material):
    U=N.U;W=N.module('new_island_water_native');p=recipe();folder,m,terrain=source(N,p)
    if material.get_path_name()!=W.full(p['candidate_parent']):raise RuntimeError('Declared depth parent required')
    for path,digest in dict(p['source_water_packages'],**p['packages']).items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Pinned depth package changed: '+path)
    if W.graph_proof(N,U.load_asset(p['input_parent']))[0]!=p['source_signature'] or W.graph_proof(N,material)[0]!=p['graph_signature']:
        raise RuntimeError('Protected original or declared depth graph differs')
    tex=U.load_asset(p['texture'])
    if tex.get_editor_property('srgb') or tex.get_editor_property('compression_settings')!=U.TextureCompressionSettings.TC_GRAYSCALE:
        raise RuntimeError('Linear depth encoding required')
    if [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]!=[p['size']]*2 or tex.get_editor_property('virtual_texture_streaming'):
        raise RuntimeError('Declared depth texture settings required')
    if any(tex.get_editor_property(k)!=U.TextureAddress.TA_CLAMP for k in ('address_x','address_y')):raise RuntimeError('Depth edge clamp required')
    return dict(result='DEPTH_WATER_VERIFY_PASS',graph_signature=p['graph_signature'],image_sha256=m['image_sha256'])

def preview(N,out):
    U=N.U;W=N.module('new_island_water_native');p=recipe();N.clean_world()
    if p['stage']!='PREPARED_UNASSIGNED':raise RuntimeError('Fresh prepared depth candidate required')
    _,_,terrain=source(N,p);water=W.recipe();W.verify_optional(N,terrain)
    preserved,before=N.preserve_home(terrain,True)
    mat=U.load_asset(p['candidate_parent']);verify(N,mat)
    component=U.load_object(None,water['component'])
    if component.get_material(0).get_path_name()!=p['input_material']:raise RuntimeError('Exact V1 sea binding required')
    shutil.copy2(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',out/'L_IslandJourney_V1-before.umap')
    (out/'water-v1-config.json').write_bytes(W.CONFIG.read_bytes())
    N.module('pine_forest_trial').world_file(out/'world-before.json.gz',before)
    with U.ScopedEditorTransaction('Compact lagoon optical depth'):
        component.get_owner().modify();component.modify();component.set_material(0,U.load_asset(p['candidate_material']))
    water.update(candidate_parent=p['candidate_parent'],candidate_material=p['candidate_material'],local_depth_config='scripts/game/new_island_water_depth.json',stage='DEPTH_PREVIEW_UNSAVED')
    water['prepared_packages'].update(p['packages']);N.write(W.CONFIG,water)
    p.update(stage='PREVIEW_UNSAVED',rollback_water_config=str(out/'water-v1-config.json'));N.write(CONFIG,p)
    verified=W.verify_optional(N,terrain,out);preserved,_=N.preserve_home(terrain,True)
    return dict(result='DEPTH_WATER_PREVIEW_UNSAVED',verification=verified,preservation=preserved,
                scope='Only shared-sea optical binding changed; native island/home comparisons and save still required')

def prepare(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');world=N.clean_world();p=recipe()
    folder,m,terrain=source(N,p);W.verify_optional(N,terrain);N.preserve_home(terrain,True)
    if U.EditorAssetLibrary.list_assets(p['destination'],True,False):raise RuntimeError('Inspect existing depth candidate assets')
    parent=U.load_asset(p['input_parent']);mi=U.load_asset(p['input_material'])
    if mi.get_editor_property('parent')!=parent:raise RuntimeError('Inspected V1 parent required')
    before_sig,before=W.graph_proof(N,parent);N.write(out/'source-graph.json',before)
    water=W.recipe()
    if before_sig!=water['graph_signature']:raise RuntimeError('Original inspected water graph required')
    p['source_water_packages']={}
    for asset in (p['input_parent'],p['input_material']):
        path='unreal/SeaplaneVR/Content/'+asset.split('.')[0].removeprefix('/Game/')+'.uasset'
        p['source_water_packages'][path]=N.sha(ROOT/path)
    task=U.AssetImportTask();task.filename=str(folder/'T_Island02_Bathymetry.png');task.destination_path=p['destination']
    task.destination_name='T_Island02_Bathymetry';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if len(task.imported_object_paths)!=1:raise RuntimeError('One depth texture required')
    tex=U.load_asset(task.imported_object_paths[0]);tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE)
    tex.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);tex.set_editor_property('address_y',U.TextureAddress.TA_CLAMP)
    tex.set_virtual_texture_streaming(False)
    U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
    if not U.EditorAssetLibrary.save_loaded_asset(tex,False):raise RuntimeError('Depth texture save failed')
    mat=U.EditorAssetLibrary.duplicate_asset(p['input_parent'],p['candidate_parent'])
    if not mat:raise RuntimeError('Depth parent copy failed')
    nodes=E.get_material_expressions(mat)
    body=next(n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Native column depth and bounded optical path')
    chosen=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description') in CONSUMERS and body in E.get_inputs_for_material_expression(mat,n)]
    if len(chosen)!=3:raise RuntimeError('Exactly three original optical consumers required')
    inputs=E.get_inputs_for_material_expression(mat,body)
    pos=next(n for n in inputs if isinstance(n,U.MaterialExpressionWorldPosition))
    eye=next(n for n in inputs if isinstance(n,U.MaterialExpressionCameraPositionWS))
    G=N.module('build_forest_floor_materials').Graph;g=G(mat)
    x,y,_=terrain['world_transform']['location_cm'];a=math.radians(terrain['world_transform']['yaw_deg']);c=math.cos(a);s=math.sin(a)
    low,high=p['bounds_local_cm'];size=[high[i]-low[i] for i in range(2)]
    uv_code=f'float2 d=P.xy-float2({x},{y});float2 local=float2(d.x*{c:.17g}+d.y*{s:.17g},-d.x*{s:.17g}+d.y*{c:.17g});return (local-float2({low[0]},{low[1]}))/float2({size[0]},{size[1]});'
    uv=g.custom('Island02 optical atlas world coordinates',uv_code,dict(P=pos),2)
    sample=g.node('TextureSample',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);g.link(uv,sample,'UVs')
    code=f'''float depth=max(B.r*B.r*{p['maximum_depth_cm']},0);
float cosine=max(abs(normalize(Eye-P).z),{p['minimum_ray_cosine']});
float2 stable=float2(min(Old.x,depth),min(Old.y,depth/cosine));
float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));
return lerp(Old,stable,smoothstep(0,{p['border_blend_uv']},edge));'''
    depth=g.custom('Island02 local column depth',code,dict(B=sample,Old=body,Eye=eye,P=pos,UV=uv),2)
    for n in chosen:g.link(depth,n,'D')
    signature,after=W.graph_proof(N,mat)
    by_name={n['node'].rsplit(':',1)[1]:n for n in after['nodes']};chosen_names={n.get_name() for n in chosen}
    for old in before['nodes']:
        name=old['node'].rsplit(':',1)[1]
        expected=json.loads(json.dumps(old).replace(parent.get_path_name(),mat.get_path_name()))
        if name in chosen_names:expected=json.loads(json.dumps(expected).replace(body.get_path_name(),depth.get_path_name()))
        if expected!=by_name[name]:raise RuntimeError('Unexpected modification to original water node: '+name)
    if len(after['nodes'])!=len(before['nodes'])+3 or normalized(before['outputs'],parent)!=normalized(after['outputs'],mat):
        raise RuntimeError('Only three added atlas nodes and three input links allowed')
    if before['settings']!=after['settings']:raise RuntimeError('Original water settings changed')
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Depth water compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Depth parent save failed')
    target=U.EditorAssetLibrary.duplicate_asset(p['input_material'],p['candidate_material'])
    if not target:raise RuntimeError('Depth instance copy failed')
    E.set_material_instance_parent(target,mat);E.update_material_instance(target)
    R=N.module('probe_production_water')
    for kind in ('scalar','vector','texture'):
        getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
        values={str(n):R.encode(getter(target,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(target)}
        if values!=water['parameters'][kind]:raise RuntimeError('Original water parameters changed')
    if not U.EditorAssetLibrary.save_loaded_asset(target,False):raise RuntimeError('Depth instance save failed')
    N.write(out/'candidate-graph.json',after);stats=E.get_statistics(mat)
    p.update(stage='PREPARED_UNASSIGNED',graph_signature=signature,uv_code=uv_code,depth_code=code,
             source_signature=before_sig,changed_consumers=sorted(chosen_names),texture=tex.get_path_name(),image_sha256=m['image_sha256'])
    p['packages']={}
    for asset in (p['candidate_parent'],p['candidate_material'],tex.get_path_name()):
        path='unreal/SeaplaneVR/Content/'+asset.split('.')[0].removeprefix('/Game/')+'.uasset';p['packages'][path]=N.sha(ROOT/path)
    N.write(CONFIG,p);N.clean_world();preserved,_=N.preserve_home(terrain,True)
    return dict(result='DEPTH_WATER_PREPARED_UNASSIGNED',preservation=preserved,graph_signature=signature,
                compile_errors=list(errors),samplers=int(stats.get_editor_property('num_samplers')),
                pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),
                scope='Three added atlas nodes and three optical input links only; all original nodes/outputs/settings/parameters retained. No scene binding changed.')

def main(N,mode,run_id):
    if mode not in ('PREPARE','PREVIEW') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared depth operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    record=dict(mode='WATER_DEPTH_'+mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    try:record.update({'PREPARE':prepare,'PREVIEW':preview}[mode](N,out));N.write(out/'result.json',record);return json.dumps(record)
    except Exception:record['error']=traceback.format_exc();N.write(out/'result.json',record);raise

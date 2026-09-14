"""Prepare the unassigned, terrain-derived litter boundary candidate."""
from pathlib import Path
import json,os
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def retain_inspect(N,p,out):
    U=N.U;N.clean_world();W=N.module('new_island_water_native')
    base=Path('D:/SeaplaneVR-Authoring/new-island');q=read(base/'aaa05-ground-feather-qualification-1/qualification.json')
    if q['result']!='GROUND_BOUNDARY_QUALIFIED_LIMITED':raise RuntimeError('Limited visual/motion/cost qualification required')
    for path,digest in q['pins'].items():
        if N.sha(Path(path))!=digest:raise RuntimeError('Qualified source/evidence changed: '+path)
    if N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')!=p['expected_map_sha256']:raise RuntimeError('Saved original map required')
    terrain=read(N.ROOT/'scripts/game'/p['terrain_config']);preserved,before=N.preserve_home(terrain,True);packages=N.packages()
    inspected=read(base/'art-native'/p['inspection_run']/'result.json')
    if inspected['pid']!=os.getpid():raise RuntimeError('Same-editor inspection required')
    for row in read(base/'art-native'/p['inspection_run']/'terrain-bindings.json'):
        c=U.load_object(None,row['component'])
        for slot in row['materials']:
            if c.get_material(slot['slot']).get_path_name()!=slot['material']:raise RuntimeError('Inspected terrain binding differs')
    ground=q['candidate'];rock='/Game/SeaplaneVR/Islands/Island02/Surface_V6/MI_Island02_Limestone'
    rows=[]
    for role,path in [('rock',rock),('ground',ground['material'])]:
        mi=U.load_asset(path);parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent)
        if role=='ground' and signature!=ground['graph_signature']:raise RuntimeError('Qualified ground graph differs')
        pins={}
        for asset in (mi,parent):
            relative='unreal/SeaplaneVR/Content/'+asset.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset'
            pins[relative]=N.sha(N.ROOT/relative)
        if role=='ground':pins.update(ground['packages'])
        R=N.module('probe_production_water');E=U.MaterialEditingLibrary;params={}
        for kind in ('scalar','vector','texture'):
            getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
            params[kind]={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
        N.write(out/(role+'-graph.json'),graph)
        rows.append(dict(role=role,instance=mi.get_path_name(),parent=parent.get_path_name(),source_parent_signature=signature,source_packages=pins,parameters=params))
    N.write(out/'existing-limestone.json',rows)
    current,after=N.preserve_home(terrain,True);N.module('make_navigation_scene').C.equal(after,before,'Read-only retention inspection')
    if current!=preserved or N.packages()!=packages:raise RuntimeError('Read-only inspection preservation failed')
    N.clean_world()
    return dict(result='GROUND_RETAIN_INSPECT_PASS',materials=rows,qualification_sha256=N.sha(base/'aaa05-ground-feather-qualification-1/qualification.json'))

def prepare(N,p,out):
    U=N.U;E=U.MaterialEditingLibrary;N.clean_world();W=N.module('new_island_water_native')
    inspected=read(Path('D:/SeaplaneVR-Authoring/new-island/art-native')/p['inspection_run']/'result.json')
    if inspected['result']!='GROUND_STREAK_INSPECT_PASS' or inspected['pid']!=os.getpid():raise RuntimeError('Same-editor ground inspection required')
    cfg=read(N.ROOT/'scripts/game'/p['edge_source_config']);folder=N.ROOT/cfg['source_directory'];source=read(folder/'manifest.json')
    if source['result']!='GROUND_BOUNDARY_SOURCE_PASS' or not source.get('packed_image_reopen_verified'):raise RuntimeError('Saved/reopened packed source required')
    if N.sha(Path(source['source']))!=source['source_sha256'] or N.sha(folder/'GroundBoundaryDistance.png')!=source['texture_sha256']:raise RuntimeError('Source pins differ')
    if N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')!=p['expected_map_sha256']:raise RuntimeError('Pinned map required')
    for path,digest in source['source_pins'].items():
        if N.sha(Path(path))!=digest:raise RuntimeError('Terrain evidence changed')
    origin=U.load_asset(p['parent']);mi=U.load_asset(p['material']);signature,graph=W.graph_proof(N,origin)
    if signature!=inspected['graph_signature']:raise RuntimeError('Inspected graph differs')
    paths=[p['edge_directory']+'/'+name for name in ('T_GroundBoundaryDistance','M_RockyRidge','MI_RockyRidge')]
    if any(U.EditorAssetLibrary.does_asset_exist(path) for path in paths):raise RuntimeError('Inspect partial edge preparation before retry')
    task=U.AssetImportTask();task.filename=str(folder/'GroundBoundaryDistance.png');task.destination_path=p['edge_directory'];task.destination_name='T_GroundBoundaryDistance'
    task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if len(task.imported_object_paths)!=1:raise RuntimeError('One boundary texture expected')
    texture=U.load_asset(task.imported_object_paths[0]);texture.set_editor_property('srgb',False)
    texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE)
    texture.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    texture.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);texture.set_editor_property('address_y',U.TextureAddress.TA_CLAMP)
    texture.set_virtual_texture_streaming(False)
    U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
    if [texture.blueprint_get_size_x(),texture.blueprint_get_size_y()]!=[source['resolution']]*2:raise RuntimeError('Texture dimensions differ')
    if not U.EditorAssetLibrary.save_loaded_asset(texture,False):raise RuntimeError('Boundary texture save failed')
    parent=U.EditorAssetLibrary.duplicate_asset(origin.get_path_name(),paths[1]);g=N.module('build_forest_floor_materials').Graph(parent)
    nodes=list(E.get_material_expressions(parent));node=next(n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Ground coverage, tint and tile breakup')
    original_row=next(r for r in graph['nodes'] if r['properties'].get('description')=='Ground coverage, tint and tile breakup')
    pos=next(n for n in nodes if n.get_name()==original_row['input_nodes_in_native_order'][0].rsplit(':',1)[1])
    o=source['world_origin_cm'];a,b=source['world_to_local_xy'];lo=source['atlas_min_local_cm'];hi=source['atlas_max_local_cm']
    code=f'float2 q=P.xy-float2({o[0]},{o[1]});float2 l=float2(dot(q,float2({a[0]},{a[1]})),dot(q,float2({b[0]},{b[1]})));return (l-float2({lo[0]},{lo[1]}))/float2({hi[0]-lo[0]},{hi[1]-lo[1]});'
    uv=g.custom('Actual V25 ground boundary coordinates',code,dict(P=pos),2)
    sample=g.node('TextureSample',texture=texture,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE);g.link(uv,sample,'UVs')
    inputs=list(node.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('Edge'));inputs.append(entry);node.set_editor_property('inputs',inputs);g.link(sample,node,'Edge','R')
    old=str(node.get_editor_property('code'));token='smoothstep(.18,.38,m)*smoothstep(.86,.97,N.z)'
    if old.count(token)!=1:raise RuntimeError('Inspected litter mask token required')
    new=old.replace(token,token+f'*smoothstep({cfg["fade_m"][0]},{cfg["fade_m"][1]},Edge*{source["distance_range_m"]})');node.set_editor_property('code',new)
    candidate_signature,candidate=W.graph_proof(N,parent)
    expected=json.loads(json.dumps(graph).replace(origin.get_path_name(),parent.get_path_name()));target=next(r for r in expected['nodes'] if r['node']==node.get_path_name())
    target['properties']['code']=new;target['input_pin_names'].append('Edge');target['input_nodes_in_native_order'].append(sample.get_path_name())
    target['input_source_outputs'].append(dict(node=sample.get_path_name(),output='R',status='NATIVE_HELPER_RETURN'))
    actual={r['node']:r for r in candidate['nodes']}
    for row in expected['nodes']:
        if row!=actual[row['node']]:raise RuntimeError('Unexpected original graph difference: '+row['node'])
    if candidate['outputs']!=expected['outputs'] or candidate['settings']!=expected['settings'] or len(candidate['nodes'])!=len(expected['nodes'])+2:raise RuntimeError('Only two boundary nodes and one mask input may change')
    errors=E.recompile_material(parent)
    if errors is None or list(errors):raise RuntimeError('Boundary compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(parent,False):raise RuntimeError('Boundary parent save failed')
    instance=U.EditorAssetLibrary.duplicate_asset(mi.get_path_name(),paths[2]);E.set_material_instance_parent(instance,parent);E.update_material_instance(instance)
    if not U.EditorAssetLibrary.save_loaded_asset(instance,False):raise RuntimeError('Boundary instance save failed')
    if W.graph_proof(N,origin)[0]!=signature:raise RuntimeError('Original material changed')
    N.clean_world();packages={}
    for asset in paths:
        path='unreal/SeaplaneVR/Content/'+asset.removeprefix('/Game/')+'.uasset';packages[path]=N.sha(N.ROOT/path)
    N.write(out/'source-graph.json',graph);N.write(out/'candidate-graph.json',candidate)
    stats=E.get_statistics(parent)
    return dict(result='GROUND_DIAGNOSTICS_PREPARED_UNASSIGNED',source_signature=signature,source_sha256=source['source_sha256'],
        targets=dict(EDGE=dict(material=instance.get_path_name(),graph_signature=candidate_signature,packages=packages,compile_errors=list(errors))),
        pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers')),
        scope='Versioned litter boundary candidate only. Actual visual, motion and affected cost qualification required before retention.')

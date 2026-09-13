"""Bounded optical colour/transmission trial, retaining the verified depth source."""
from pathlib import Path
import json,os,re,traceback,shutil
ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water_optics.json'

def recipe():return json.loads(CONFIG.read_text())

def lagoon_mask(N,p):
    if not p.get('lagoon_region'):return ''
    depth=N.module('new_island_water_depth_native').recipe();low,high=depth['bounds_local_cm'];q=p['lagoon_region']
    values=lambda v:','.join(str(x) for x in v)
    return (f"float2 lagoonLocal=UV*float2({values([high[i]-low[i] for i in range(2)])})+float2({values(low)});"
            f"float lagoonRadius=length((lagoonLocal-float2({values(q['center_local_cm'])}))/float2({values(q['radii_cm'])}));"
            f"region*=1-smoothstep({values(q['fade_radius'])},lagoonRadius);\n")

def scene(N):
    world=N.clean_world(False)
    dirty=list(N.U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(N.U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    if any(p.get_path_name()!=N.MAP for p in dirty):raise RuntimeError('Only the inspected water-preview map may be dirty')
    return world

def verify(N,material):
    U=N.U;W=N.module('new_island_water_native');p=recipe()
    depth=N.module('new_island_water_depth_native').verify(N,U.load_asset(p['input_parent']))
    if material.get_path_name()!=W.full(p['candidate_parent']):raise RuntimeError('Declared optical parent required')
    for path,digest in p['packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Pinned optical package differs: '+path)
    if W.graph_proof(N,material)[0]!=p['graph_signature']:raise RuntimeError('Declared optical graph differs')
    return dict(result='LOCAL_OPTICS_VERIFY_PASS',depth=depth,graph_signature=p['graph_signature'])

def prepare(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');p=recipe();scene(N)
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text())
    W.verify_optional(N,terrain);N.preserve_home(terrain,True)
    if p['stage']!='PLANNED' or U.EditorAssetLibrary.list_assets(p['destination'],True,False):raise RuntimeError('Fresh optical destination required')
    source=U.load_asset(p['input_parent']);N.module('new_island_water_depth_native').verify(N,source)
    original=U.load_asset(p['input_material'])
    if original.get_editor_property('parent')!=source:raise RuntimeError('Inspected depth instance required')
    before_signature,before=W.graph_proof(N,source);N.write(out/'source-graph.json',before)
    (out/'authoring-config.json').write_bytes(CONFIG.read_bytes())
    mat=U.EditorAssetLibrary.duplicate_asset(p['input_parent'],p['candidate_parent'])
    if not mat:raise RuntimeError('Optical parent copy failed')
    nodes=list(E.get_material_expressions(mat));custom={n.get_editor_property('description'):n for n in nodes if isinstance(n,U.MaterialExpressionCustom)}
    uv=custom['Island02 optical atlas world coordinates'];depth=custom['Island02 local column depth']
    colour=custom['Depth colour with underwater path absorption'];opacity=custom['Clear shallow transmission with restrained grazing opacity']
    fresnel=next(n for n in E.get_inputs_for_material_expression(mat,opacity) if isinstance(n,U.MaterialExpressionFresnel))
    g=N.module('build_forest_floor_materials').Graph(mat)
    vector=lambda v:'float3('+','.join(str(x) for x in v)+')'
    pair=lambda v:','.join(str(x) for x in v)
    mask=f"float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float region=smoothstep(0,{p['atlas_edge_blend_uv']},edge)*(1-smoothstep({pair(p['local_depth_fade_cm'])},D.x));\n"
    mask+=lagoon_mask(N,p)
    colour_code=mask+f"""float shore=smoothstep({pair(p['shore_transition_cm'])},D.x);
float deep=smoothstep({pair(p['deep_transition_cm'])},D.x);
float path=1-exp(-D.y/{p['colour_absorption_cm']});
float3 local=lerp(lerp({vector(p['shallow_colour'])},{vector(p['teal_colour'])},shore),{vector(p['deep_colour'])},deep);
return lerp(Old,lerp(local,{vector(p['deep_colour'])},path),region*{p.get('colour_strength',1.0)});"""
    opacity_code=mask+f"""float absorption=1-exp(-D.y/{p['opacity_absorption_cm']});
float opacity={p['minimum_opacity']}+{p['absorption_opacity']}*absorption;
opacity=lerp(opacity,min(opacity+0.12,0.98),F);
opacity=lerp(opacity,1,smoothstep(1800,3200,D.x));
return lerp(Old,saturate(opacity)*smoothstep(0,12,D.x),region);"""
    c=g.custom('Island02 clear teal colour',colour_code,dict(Old=colour,D=depth,UV=uv),3)
    a=g.custom('Island02 clear lagoon transmission',opacity_code,dict(Old=opacity,D=depth,UV=uv,F=fresnel),1)
    # Exact inspected downstream edges; existing optical source nodes are retained.
    g.link(c,custom['Coverage-weighted water and foam colour'],'Water')
    g.link(a,custom['Coverage-weighted water and foam colour'],'A')
    g.link(a,custom['Surface foam coverage'],'A')
    signature,after=W.graph_proof(N,mat);by_name={n['node'].rsplit(':',1)[1]:n for n in after['nodes']}
    downstream={custom[n].get_name() for n in ('Coverage-weighted water and foam colour','Surface foam coverage')}
    for row in before['nodes']:
        expected=json.loads(json.dumps(row).replace(source.get_path_name(),mat.get_path_name()));name=row['node'].rsplit(':',1)[1]
        if name in downstream:
            expected=json.loads(json.dumps(expected).replace(colour.get_path_name(),c.get_path_name()).replace(opacity.get_path_name(),a.get_path_name()))
        if expected!=by_name[name]:raise RuntimeError('Unexpected original graph change: '+name)
    normalize=lambda value,m:json.dumps(value,sort_keys=True).replace(m.get_path_name(),'MATERIAL')
    if len(after['nodes'])!=len(before['nodes'])+2 or normalize(before['outputs'],source)!=normalize(after['outputs'],mat) or before['settings']!=after['settings']:
        raise RuntimeError('Only two bounded optical nodes and three links permitted')
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Optical compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Optical parent save failed')
    target=U.EditorAssetLibrary.duplicate_asset(p['input_material'],p['candidate_material'])
    if not target:raise RuntimeError('Optical instance copy failed')
    E.set_material_instance_parent(target,mat);E.update_material_instance(target)
    if not U.EditorAssetLibrary.save_loaded_asset(target,False):raise RuntimeError('Optical instance save failed')
    p.update(stage='PREPARED_UNASSIGNED',source_signature=before_signature,graph_signature=signature,colour_code=colour_code,opacity_code=opacity_code,
             authoring_config=str(out/'authoring-config.json'),authoring_config_sha256=N.sha(out/'authoring-config.json'))
    p['packages']={}
    for asset in (p['candidate_parent'],p['candidate_material']):
        path='unreal/SeaplaneVR/Content/'+asset.removeprefix('/Game/')+'.uasset';p['packages'][path]=N.sha(ROOT/path)
    N.write(CONFIG,p);N.write(out/'candidate-graph.json',after);scene(N)
    preserved,_=N.preserve_home(terrain,True);stats=E.get_statistics(mat)
    return dict(result='LOCAL_OPTICS_PREPARED_UNASSIGNED',preservation=preserved,compile_errors=list(errors),
                samplers=int(stats.get_editor_property('num_samplers')),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),
                graph_signature=signature,scope='Two bounded optical nodes and three downstream links. Original nodes, outputs and settings unchanged; no scene binding changed.')

def preview(N,out):
    U=N.U;W=N.module('new_island_water_native');p=recipe();scene(N)
    if p['stage']!='PREPARED_UNASSIGNED':raise RuntimeError('Fresh optical preview required')
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text());water=W.recipe();W.verify_optional(N,terrain)
    preserved,before=N.preserve_home(terrain,True);verify(N,U.load_asset(p['candidate_parent']))
    sea=U.load_object(None,water['component'])
    if sea.get_material(0).get_path_name()!=W.full(p['input_material']):raise RuntimeError('Exact depth-only binding required')
    (out/'water-before-config.json').write_bytes(W.CONFIG.read_bytes());N.module('pine_forest_trial').world_file(out/'world-before.json.gz',before)
    with U.ScopedEditorTransaction('Clear compact lagoon optical response'):
        sea.get_owner().modify();sea.modify();sea.set_material(0,U.load_asset(p['candidate_material']))
    water.update(candidate_parent=p['candidate_parent'],candidate_material=p['candidate_material'],local_optics_config='scripts/game/new_island_water_optics.json',stage='OPTICS_PREVIEW_UNSAVED')
    water['prepared_packages'].update(p['packages']);N.write(W.CONFIG,water)
    p.update(stage='PREVIEW_UNSAVED',rollback_water_config=str(out/'water-before-config.json'));N.write(CONFIG,p)
    proof=W.verify_optional(N,terrain,out);preserved,_=N.preserve_home(terrain,True)
    return dict(result='LOCAL_OPTICS_PREVIEW_UNSAVED',verification=proof,preservation=preserved)

def refine_colour(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');p=recipe();scene(N)
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text());W.verify_optional(N,terrain)
    strength=p['colour_strength']
    if not 0<strength<1 or p.get('applied_colour_strength') is not None:raise RuntimeError('One bounded colour refinement required')
    mat=U.load_asset(p['candidate_parent']);before_sig,before=W.graph_proof(N,mat)
    (out/'water-before-config.json').write_bytes(W.CONFIG.read_bytes());(out/'optics-before-config.json').write_bytes(CONFIG.read_bytes())
    for path in p['packages']:shutil.copy2(ROOT/path,out/Path(path).name)
    node=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Island02 clear teal colour')
    old=node.get_editor_property('code')
    if old!=p['colour_code'] or not old.endswith(',region);'):raise RuntimeError('Inspected full-strength colour code required')
    new=old[:-len(',region);')]+f',region*{strength});'
    node.set_editor_property('code',new)
    signature,after=W.graph_proof(N,mat)
    expected=json.loads(json.dumps(before))
    next(r for r in expected['nodes'] if r['node']==node.get_path_name())['properties']['code']=new
    if expected!=after:raise RuntimeError('Only one colour strength expression may change')
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Refined water compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Refined water save failed')
    p.update(colour_code=new,graph_signature=signature,applied_colour_strength=strength,revision=2)
    for path in p['packages']:p['packages'][path]=N.sha(ROOT/path)
    N.write(CONFIG,p);water=W.recipe();water['prepared_packages'].update(p['packages']);N.write(W.CONFIG,water)
    N.write(out/'source-graph.json',before);N.write(out/'candidate-graph.json',after)
    proof=W.verify_optional(N,terrain);preserved,_=N.preserve_home(terrain,True);scene(N)
    return dict(result='LOCAL_OPTICS_COLOUR_REFINED_UNSAVED_MAP',verification=proof,preservation=preserved,compile_errors=list(errors),colour_strength=strength)

def refine_region(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');p=recipe();N.clean_world()
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text());W.verify_optional(N,terrain)
    if p.get('applied_lagoon_region') or not p.get('lagoon_region'):raise RuntimeError('One declared lagoon-region correction required')
    (out/'water-before-config.json').write_bytes(W.CONFIG.read_bytes());(out/'optics-before-config.json').write_bytes(CONFIG.read_bytes())
    for path in p['packages']:shutil.copy2(ROOT/path,out/Path(path).name)
    mat=U.load_asset(p['candidate_parent']);before_sig,before=W.graph_proof(N,mat);expected=json.loads(json.dumps(before))
    extra=lagoon_mask(N,p)
    for key,description in [('colour_code','Island02 clear teal colour'),('opacity_code','Island02 clear lagoon transmission')]:
        node=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')==description)
        old=node.get_editor_property('code')
        if old!=p[key] or 'lagoonRadius' in old:raise RuntimeError('Inspected wide optical response required')
        first,rest=old.split('\n',1);new=first+'\n'+extra+rest;node.set_editor_property('code',new);p[key]=new
        next(r for r in expected['nodes'] if r['node']==node.get_path_name())['properties']['code']=new
    signature,after=W.graph_proof(N,mat)
    if expected!=after:raise RuntimeError('Only two optical region expressions may change')
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Lagoon-region compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Lagoon-region material save failed')
    p.update(graph_signature=signature,applied_lagoon_region=p['lagoon_region'],revision=3,stage='REGION_SAVED_PENDING_REVIEW')
    for path in p['packages']:p['packages'][path]=N.sha(ROOT/path)
    N.write(CONFIG,p);water=W.recipe();water['prepared_packages'].update(p['packages']);water['stage']='REGION_SAVED_PENDING_REVIEW';N.write(W.CONFIG,water)
    N.write(out/'source-graph.json',before);N.write(out/'candidate-graph.json',after)
    proof=W.verify_optional(N,terrain);preserved,_=N.preserve_home(terrain,True);N.clean_world();stats=E.get_statistics(mat)
    return dict(result='LOCAL_OPTICS_REGION_SAVED',verification=proof,preservation=preserved,compile_errors=list(errors),
                samplers=int(stats.get_editor_property('num_samplers')),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')))

def main(N,mode,run_id):
    if mode not in ('PREPARE','PREVIEW','REFINE_COLOUR','REFINE_REGION') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared optical operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    record=dict(mode='WATER_OPTICS_'+mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    try:record.update({'PREPARE':prepare,'PREVIEW':preview,'REFINE_COLOUR':refine_colour,'REFINE_REGION':refine_region}[mode](N,out));N.write(out/'result.json',record);return json.dumps(record)
    except Exception:record['error']=traceback.format_exc();N.write(out/'result.json',record);raise

"""Match the existing optical atlas to V25 offshore depth, preserving the WaterV4 shader."""
from pathlib import Path
import json,os,re,shutil,traceback
ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water_coast.json'

def recipe():return json.loads(CONFIG.read_text())

def source(N,p):
    folder,m,terrain=N.module('new_island_water_depth_native').source(N,p)
    if m['native_expectations_sha256']!=p['native_expectations_sha256']:raise RuntimeError('Pinned atlas geometry differs')
    if N.sha(ROOT/terrain['source_directory']/'native-expectations.json')!=m['native_expectations_sha256']:raise RuntimeError('Native expectation bytes differ')
    return folder,m,terrain

def exact_graph(N,original,material,p):
    W=N.module('new_island_water_native')
    before_sig,before=W.graph_proof(N,original);signature,after=W.graph_proof(N,material)
    # A single existing sample references the versioned replacement texture. No nodes,
    # shader code, connections, settings or outputs may otherwise change.
    encoded=json.dumps(before,sort_keys=True)
    if encoded.count(p['old_texture'])!=1:raise RuntimeError('Exactly one source bathymetry sample required')
    expected=json.loads(encoded.replace(original.get_path_name(),material.get_path_name()).replace(p['old_texture'],p['texture']))
    if expected!=after:raise RuntimeError('Only the declared optical texture may change')
    return before_sig,signature,before,after

def verify(N,material):
    U=N.U;p=recipe();folder,m,terrain=source(N,p);W=N.module('new_island_water_native')
    original=U.load_asset(p['input_parent'])
    # The inherited atlas is now unassigned. A cold editor may still be compiling
    # its texture resource when the legacy dimension check runs; finish that load
    # before measuring it, without weakening the exact settings/package checks.
    U.load_asset(p['old_texture']);U.load_asset(p['texture'])
    U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
    inherited=N.module('new_island_water_path_native').verify(N,original)
    if material.get_path_name()!=p['candidate_parent']:raise RuntimeError('Declared coast parent required')
    before_sig,signature,_,_=exact_graph(N,original,material,p)
    if before_sig!=p['source_graph_signature'] or signature!=p['graph_signature']:raise RuntimeError('Reviewed graph signature differs')
    for path,digest in p['packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Pinned coast package differs: '+path)
    tex=U.load_asset(p['texture']);old=U.load_asset(p['old_texture'])
    for key in ('srgb','compression_settings','address_x','address_y','virtual_texture_streaming','filter','mip_gen_settings','lod_group'):
        if tex.get_editor_property(key)!=old.get_editor_property(key):raise RuntimeError('Inherited texture setting differs: '+key)
    if [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]!=[p['size']]*2:raise RuntimeError('Atlas dimensions differ')
    mi=U.load_asset(p['candidate_material'])
    if mi.get_editor_property('parent')!=material:raise RuntimeError('Coast instance parent differs')
    E=U.MaterialEditingLibrary;R=N.module('probe_production_water');water=W.recipe()
    for kind in ('scalar','vector','texture'):
        getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
        values={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
        if values!=water['parameters'][kind]:raise RuntimeError('Water parameters differ')
    return dict(result='COAST_DEPTH_VERIFY_PASS',inherited=inherited,source_sha256=m['terrain_source_sha256'],image_sha256=m['image_sha256'],graph_signature=signature)

def prepare(N,out):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');p=recipe();world=N.clean_world()
    folder,m,terrain=source(N,p);W.verify_optional(N,terrain);N.preserve_home(terrain,True)
    if U.EditorAssetLibrary.list_assets(p['destination'],True,False):raise RuntimeError('Inspect existing coast assets first')
    original=U.load_asset(p['input_parent']);N.module('new_island_water_path_native').verify(N,original)
    instance=U.load_asset(p['input_material'])
    if instance.get_editor_property('parent')!=original:raise RuntimeError('Inspected WaterV4 instance required')
    task=U.AssetImportTask();task.filename=str(folder/'T_Island02_Bathymetry.png');task.destination_path=p['destination']
    task.destination_name='T_Island02_Bathymetry';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if len(task.imported_object_paths)!=1:raise RuntimeError('Exactly one atlas import required')
    tex=U.load_asset(task.imported_object_paths[0]);old=U.load_asset(p['old_texture'])
    for key in ('srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group'):
        tex.set_editor_property(key,old.get_editor_property(key))
    tex.set_virtual_texture_streaming(old.get_editor_property('virtual_texture_streaming'))
    U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
    if not U.EditorAssetLibrary.save_loaded_asset(tex,False):raise RuntimeError('Atlas save failed')
    mat=U.EditorAssetLibrary.duplicate_asset(p['input_parent'],p['candidate_parent'])
    if not mat:raise RuntimeError('Coast parent copy failed')
    nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture')==old]
    if len(nodes)!=1:raise RuntimeError('Exactly one inherited bathymetry sample required')
    nodes[0].set_editor_property('texture',tex);p['texture']=tex.get_path_name()
    before_sig,signature,before,after=exact_graph(N,original,mat,p)
    N.write(out/'source-graph.json',before);N.write(out/'candidate-graph.json',after)
    errors=E.recompile_material(mat)
    if errors is None or list(errors):raise RuntimeError('Coast material compile failed: '+str(errors))
    if not U.EditorAssetLibrary.save_loaded_asset(mat,False):raise RuntimeError('Coast parent save failed')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],p['candidate_material'])
    if not mi:raise RuntimeError('Coast instance copy failed')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    if not U.EditorAssetLibrary.save_loaded_asset(mi,False):raise RuntimeError('Coast instance save failed')
    p.update(stage='PREPARED_UNASSIGNED',source_graph_signature=before_sig,graph_signature=signature,packages={})
    for asset in (p['candidate_parent'],p['candidate_material'],p['texture']):
        path='unreal/SeaplaneVR/Content/'+asset.split('.')[0].removeprefix('/Game/')+'.uasset';p['packages'][path]=N.sha(ROOT/path)
    N.write(CONFIG,p);proof=verify(N,mat);N.clean_world();preserved,_=N.preserve_home(terrain,True)
    stats=E.get_statistics(mat)
    return dict(result='COAST_WATER_PREPARED_UNASSIGNED',verification=proof,preservation=preserved,compile_errors=list(errors),
        samplers=int(stats.get_editor_property('num_samplers')),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')))

def preview(N,out):
    U=N.U;W=N.module('new_island_water_native');p=recipe();world=N.clean_world(False)
    if p['stage']!='PREPARED_UNASSIGNED':raise RuntimeError('Fresh prepared coast candidate required')
    _,_,terrain=source(N,p);water=W.recipe();W.verify_optional(N,terrain);N.preserve_home(terrain,True)
    verify(N,U.load_asset(p['candidate_parent']));component=U.load_object(None,water['component'])
    if component.get_material(0).get_path_name()!=p['input_material']:raise RuntimeError('Exact WaterV4 binding required')
    (out/'water-v4-config.json').write_bytes(W.CONFIG.read_bytes())
    shutil.copy2(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',out/'L_IslandJourney_V1-before.umap')
    with U.ScopedEditorTransaction('Match Island02 optical depth to offshore coast'):
        component.get_owner().modify();component.modify();component.set_material(0,U.load_asset(p['candidate_material']))
    water.update(candidate_parent=p['candidate_parent'],candidate_material=p['candidate_material'],local_coast_config='scripts/game/new_island_water_coast.json',stage='COAST_PREVIEW_UNSAVED')
    water['prepared_packages'].update(p['packages']);N.write(W.CONFIG,water)
    p.update(stage='PREVIEW_UNSAVED',rollback_water_config=str(out/'water-v4-config.json'));N.write(CONFIG,p)
    return dict(result='COAST_WATER_PREVIEW_UNSAVED',verification=W.verify_optional(N,terrain,out),preservation=N.preserve_home(terrain,True)[0])

def main(N,mode,run_id):
    if mode not in ('PREPARE','PREVIEW','AUDIT') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared coast operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode='WATER_COAST_'+mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        if mode=='AUDIT':r.update(verification=verify(N,N.U.load_asset(recipe()['candidate_parent'])),result='COAST_WATER_AUDIT_PASS')
        else:r.update({'PREPARE':prepare,'PREVIEW':preview}[mode](N,out))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

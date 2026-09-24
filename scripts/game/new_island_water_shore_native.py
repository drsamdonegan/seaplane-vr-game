"""Verify the qualified shoreline atlas while retaining the complete inherited water chain."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water_shore.json'

def verify(N,material):
    U=N.U;p=json.loads(CONFIG.read_text());W=N.module('new_island_water_native');C=N.module('new_island_water_coast_native')
    folder,m,terrain=C.source(N,p)
    original=U.load_asset(p['input_parent'])
    U.load_asset(p['old_texture']);tex=U.load_asset(p['texture'])
    U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
    inherited=C.verify(N,original)
    if material.get_path_name()!=p['candidate_parent']:raise RuntimeError('Declared shoreline water parent required')
    before,after,_,_=C.exact_graph(N,original,material,p)
    if before!=p['source_graph_signature'] or after!=p['graph_signature']:raise RuntimeError('Qualified shoreline water graph differs')
    for path,digest in p['packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Qualified shoreline water package differs: '+path)
    if m['image_sha256']!=p['image_sha256']:raise RuntimeError('Qualified shoreline optical image differs')
    old=U.load_asset(p['old_texture'])
    for key in ('srgb','compression_settings','address_x','address_y','virtual_texture_streaming','filter','mip_gen_settings','lod_group'):
        if tex.get_editor_property(key)!=old.get_editor_property(key):raise RuntimeError('Inherited shoreline texture setting differs: '+key)
    if [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]!=[p['size']]*2:raise RuntimeError('Shoreline atlas extent differs')
    R=N.module('probe_production_water');E=U.MaterialEditingLibrary
    for key in R.PROPERTIES+('use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections'):
        if material.get_editor_property(key)!=original.get_editor_property(key):raise RuntimeError('Inherited shoreline water setting differs: '+key)
    mi=U.load_asset(p['candidate_material'])
    if mi.get_editor_property('parent')!=material:raise RuntimeError('Shoreline water instance parent differs')
    for kind in ('scalar','vector','texture'):
        getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
        values={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
        if values!=W.recipe()['parameters'][kind]:raise RuntimeError('Shoreline water parameters differ')
    return dict(result='SHORE_DEPTH_VERIFY_PASS',inherited=inherited,source_sha256=m['terrain_source_sha256'],image_sha256=m['image_sha256'],graph_signature=after)

"""Six explicit material overrides shared by limestone and lagoon surface verification."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_shore_transition.json'

def targets(N,terrain,settings):
    relative=settings.get('local_shore_transition_config')
    if not relative:return {}
    if relative!='scripts/game/new_island_shore_transition.json':raise RuntimeError('Undeclared local shore material recipe')
    p=json.loads(CONFIG.read_text());_,source=N.source(terrain)
    if source['source_sha256']!=p['terrain_source_sha256']:raise RuntimeError('Local shore material geometry differs')
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water')
    def params(mi):
        return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
    for path,digest in p['packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Qualified local shore material changed: '+path)
    materials={}
    for kind,row in p['materials'].items():
        original=U.load_asset(row['source']);mi=U.load_asset(row['material']);mat=mi.get_editor_property('parent')
        if mat.get_path_name()!=row['parent']:raise RuntimeError('Local shore parent differs')
        if W.graph_proof(N,original.get_editor_property('parent'))[0]!=row['graph']['before'] or W.graph_proof(N,mat)[0]!=row['graph']['after']:
            raise RuntimeError('Qualified local shore graph differs')
        if params(mi)!=params(original):raise RuntimeError('Original local shore parameters differ')
        materials[kind]=mi
    result={}
    expected={(f'SM_Island02_Sector_{i:02d}',role) for i in (3,4) for role in ('rock','sand','seabed')}
    for row in p['bindings']:
        key=(row['mesh'],row['role'])
        if key in result:raise RuntimeError('Duplicate local shore material override')
        if row['kind']!=('Limestone' if row['role']=='rock' else 'Sediment'):raise RuntimeError('Local shore material role differs')
        result[key]=materials[row['kind']]
    if set(result)!=expected:raise RuntimeError('Exactly six qualified local shore material roles required')
    return result

"""Retain the reviewed island-only underwater optical path correction through MCP."""
from pathlib import Path
import gzip
import json
import os
import re
import shutil
import traceback

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water_path.json'

def verify(N,material):
    U=N.U;W=N.module('new_island_water_native');p=json.loads(CONFIG.read_text())
    original=U.load_asset(p['input_parent'])
    inherited=N.module('new_island_water_optics_native').verify(N,original)
    if material.get_path_name()!=p['candidate_parent']:raise RuntimeError('Declared path parent required')
    for path,digest in p['packages'].items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Pinned path package differs: '+path)
    source_signature,source_graph=W.graph_proof(N,original)
    signature,graph=W.graph_proof(N,material)
    if source_signature!=p['source_graph_signature'] or signature!=p['graph_signature']:raise RuntimeError('Reviewed optical graph differs')
    if source_graph['settings']!=graph['settings']:raise RuntimeError('Original water settings must remain intact')
    mi=U.load_asset(p['candidate_material'])
    if mi.get_editor_property('parent')!=material:raise RuntimeError('Declared path instance parent differs')
    return dict(result='LOCAL_WATER_PATH_VERIFY_PASS',inherited=inherited,graph_signature=signature,
                scope='Pinned reviewed local path code and one bounded extinction node; all inherited source/depth/optics verified. Movement and final performance are separate.')

def preview(N,out):
    U=N.U;W=N.module('new_island_water_native');N.clean_world();p=json.loads(CONFIG.read_text())
    if p['stage']!='PREPARED_UNASSIGNED':raise RuntimeError('Fresh reviewed path candidate required')
    terrain=json.loads((ROOT/'scripts/game/new_island_massing_v11.json').read_text());water=W.recipe()
    preserved,before=N.preserve_home(terrain,True);verify(N,U.load_asset(p['candidate_parent']))
    sea=U.load_object(None,water['component'])
    if sea.get_material(0).get_path_name()!=p['input_material']:raise RuntimeError('Exact Water V3 binding required')
    (out/'water-v3-config.json').write_bytes(W.CONFIG.read_bytes());(out/'path-before-config.json').write_bytes(CONFIG.read_bytes())
    (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    shutil.copy2(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',out/'L_IslandJourney_V1-before.umap')
    with U.ScopedEditorTransaction('Correct deep-water background leakage at Island02'):
        sea.get_owner().modify();sea.modify();sea.set_material(0,U.load_asset(p['candidate_material']))
    water.update(candidate_parent=p['candidate_parent'],candidate_material=p['candidate_material'],local_path_config='scripts/game/new_island_water_path.json',stage='PATH_PREVIEW_UNSAVED')
    water['prepared_packages'].update(p['packages']);N.write(W.CONFIG,water)
    p.update(stage='PREVIEW_UNSAVED',rollback_water_config=str(out/'water-v3-config.json'));N.write(CONFIG,p)
    proof=W.verify_optional(N,terrain,out);preserved,_=N.preserve_home(terrain,True)
    return dict(result='LOCAL_WATER_PATH_PREVIEW_UNSAVED',verification=proof,preservation=preserved)

def main(N,mode,run_id):
    if mode not in ('PREVIEW','SAVE','AUDIT') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared path operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode='WATER_PATH_'+mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        if mode=='PREVIEW':r.update(preview(N,out))
        else:
            p=json.loads(CONFIG.read_text());verification=verify(N,N.U.load_asset(p['candidate_parent']))
            r.update(N.module('new_island_art_native').surface(N,mode,out),verification=verification)
            r['result']='LOCAL_WATER_PATH_'+mode+'_PASS'
            if mode=='SAVE':
                p['stage']='SAVED_PENDING_FRESH_AUDIT';N.write(CONFIG,p)
                W=N.module('new_island_water_native');water=W.recipe();water['stage']='PATH_SAVED_PENDING_FRESH_AUDIT';N.write(W.CONFIG,water)
            stats=N.U.MaterialEditingLibrary.get_statistics(N.U.load_asset(p['candidate_parent']))
            r.update(pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers')))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise

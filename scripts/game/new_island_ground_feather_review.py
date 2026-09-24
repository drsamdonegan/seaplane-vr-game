"""Finite ground-material cost and lateral moving review with exact restoration."""
from pathlib import Path
import json,math,os
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main(N,mode,run_id,p):
    C=N.module('shore_cost_motion');U=N.U
    if mode in ('STATUS','CANCEL'):
        state=getattr(U,C.KEY,{})
        if not state or state['out'].name!=run_id:raise ValueError('Exact ground runtime required')
        if mode=='CANCEL' and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))
    if mode not in p['runtime_runs'] or p['runtime_runs'][mode]!=run_id:raise ValueError('Declared runtime required')
    if getattr(U,C.KEY,{}).get('active'):raise RuntimeError('Another runtime review is active')
    world=N.clean_world();terrain=read(N.ROOT/'scripts/game'/p['terrain_config'])
    if N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')!=p['expected_map_sha256']:raise RuntimeError('Saved current map required')
    N.preserve_home(terrain,True);base=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
    inspected=read(base/p['inspection_run']/'result.json')
    if inspected['result']!='GROUND_STREAK_INSPECT_PASS' or inspected['pid']!=os.getpid():raise RuntimeError('Same-editor inspection required')
    target=read(base/p['edge_prepare_run']/'result.json')['targets']['EDGE']
    for path,digest in target['packages'].items():
        if N.sha(N.ROOT/path)!=digest:raise RuntimeError('Candidate package differs')
    components=[];slots={}
    for row in read(base/p['inspection_run']/'terrain-bindings.json'):
        for material in row['materials']:
            if material['role'].endswith('ground'):
                c=U.load_object(None,row['component']);slot=material['slot']
                if c.get_material(slot).get_path_name()!=p['material']:raise RuntimeError('Saved ground binding differs')
                components.append(c);slots[c.get_path_name()]=slot
    if len(components)!=17:raise RuntimeError('Exactly17ground components required')
    def camera(position,target):
        pos=N.local_world(terrain,position);d=N.local_world(terrain,target)-pos
        return dict(location_cm=N.xyz(pos),rotation_deg=[math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),math.degrees(math.atan2(d.y,d.x)),0])
    view=read(N.ROOT/'scripts/game/new_island_art_views.json')['views']['whole_island']
    motion=mode=='MOTION_START';m=p['motion']
    views=dict(pier=camera(m['start'],m['target']),boarding=camera(m['end'],m['target'])) if motion else dict(pier=camera(view['position'],view['target']))
    spec=dict(views=views,corrected_material=p['material'],previous_material=target['material'],material_slots=slots,
        orders=dict(START_PIER=['previous','corrected','corrected','previous','previous','corrected']))
    if motion:spec['motion_material']='previous'
    out=base/run_id;out.mkdir(exist_ok=False);before=C.O.observe(U,C.N);C.F.world_file(out/'world-before.json.gz',before)
    r=dict(result='FAIL',pid=os.getpid(),mode=mode,helper_sha256=N.sha(Path(__file__)),runtime_config=p,
        material_meanings=dict(corrected='saved baseline SurfaceV6',previous='unassigned GroundFeatherV1 candidate'))
    return C.start('START_MOTION' if motion else 'START_PIER',run_id,out,r,spec,world,U.get_editor_subsystem(U.LevelEditorSubsystem),components,before,C.A.packages())

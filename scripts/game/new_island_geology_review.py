"""Finite lateral camera review of the pinned saved inner wall with full restoration."""
from pathlib import Path
import json,math,os,re
ROOT=Path(__file__).resolve().parents[2]

def main(N,mode,run_id):
    assert re.fullmatch(r'[a-z0-9-]{1,70}',run_id)
    C=N.module('shore_cost_motion');U=N.U
    if mode in ('STATUS','CANCEL'):
        state=getattr(U,C.KEY,{})
        if not state or state['out'].name!=run_id:raise ValueError('Exact geology motion task required')
        if mode=='CANCEL' and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))
    if mode!='MOTION_START':raise ValueError('Declared geology review mode required')
    assert not getattr(U,C.KEY,{}).get('active'),'Another motion runner is active'
    world=N.clean_world();p=json.loads((ROOT/'scripts/game/new_island_geology_review.json').read_text())
    terrain=json.loads((ROOT/'scripts/game'/p['terrain_config']).read_text())
    assert N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==p['map_sha256']
    N.verify_destination(terrain);N.preserve_home(terrain,True)
    W=N.module('new_island_water_native');water=W.recipe();W.verify_optional(N,terrain)
    views={}
    for name,key in [('pier','start_local_m'),('boarding','end_local_m')]:
        position=N.local_world(terrain,p[key]);target=N.local_world(terrain,p['target_local_m']);d=target-position
        views[name]=dict(location_cm=N.xyz(position),rotation_deg=[math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),math.degrees(math.atan2(d.y,d.x)),0])
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    before=C.O.observe(U,C.N);C.F.world_file(out/'world-before.json.gz',before)
    material=W.full(water['candidate_material']);spec=dict(views=views,orders={},corrected_material=material,previous_material=material)
    r=dict(pid=os.getpid(),mode='HERO_WALL_MOTION',result='FAIL',helper_sha256=N.sha(Path(__file__)),review_recipe=p)
    return C.start('START_MOTION',run_id,out,r,spec,world,U.get_editor_subsystem(U.LevelEditorSubsystem),
                   [U.load_object(None,water['component'])],before,C.A.packages())

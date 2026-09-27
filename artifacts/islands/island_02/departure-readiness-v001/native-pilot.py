"""AAA194 owned editor dispatch; ordinary-input pilots and read-only geometry."""
import gzip,importlib.util,json,os,re
from pathlib import Path

def main(N,mode,run_id):
    H=N.ROOT/'artifacts/islands/island_02/departure-readiness-v001'
    owner=json.loads((N.ROOT/'gates/aaa194-departure-readiness-1/editor-process.json').read_text(encoding='utf-8-sig'))
    assert os.getpid()==owner['pid']==21400
    before=json.loads((H/'before.json').read_text())
    key='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert N.sha(N.ROOT/key)==before['files'][key]
    if mode in ('WORLD','CLOSE'):
        assert not getattr(N.U,'_island02_pilot_active',False)
        assert not getattr(N.U,'_lagoon_flight_review_active',False)
        N.clean_world();O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene')
        actual=O.observe(N.U,V);data=json.dumps(actual)
        baseline=gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes()).decode()
        norm=lambda t:json.loads(re.sub(r'0x[0-9a-fA-F]+','ADDR',t))
        assert norm(data)==norm(baseline),'Current world differs from delivered baseline'
        (H/(run_id+'-world.json.gz')).write_bytes(gzip.compress(data.encode()))
        r=dict(result='CURRENT_WORLD_EXACT',pid=os.getpid(),actors=len(actual['actors']),map_sha256=N.sha(N.ROOT/key))
        N.write(H/(run_id+'.json'),r)
        if mode=='CLOSE':N.U.SystemLibrary.execute_console_command(N.clean_world(),'QUIT_EDITOR')
        return json.dumps(r)
    files={'TURN_SURVEY':'turn-survey.py','TURN':'turn-pilot.py','ARRIVE':'arrival-pilot.py','BED':'bed-survey.py'}
    assert mode in files
    file=H/files[mode];spec=importlib.util.spec_from_file_location('_aaa194_'+mode,file)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    if mode=='ARRIVE':return module.main('TAXI_BERTH',run_id)
    return module.run(N,H,run_id)

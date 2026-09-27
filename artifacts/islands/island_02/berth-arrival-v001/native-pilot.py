"""AAA193 current-world verification and bounded ordinary-input review dispatch."""
import gzip
import importlib.util
import json
import os
import re
from pathlib import Path

def main(N, mode, run_id):
    H = N.ROOT/'artifacts/islands/island_02/berth-arrival-v001'
    owner = json.loads((N.ROOT/'gates/aaa193-berth-arrival-1/editor-process.json').read_text(encoding='utf-8-sig'))
    assert os.getpid() == owner['pid'] == 4020
    before = json.loads((H/'before.json').read_text())
    key = 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert N.sha(N.ROOT/key) == before['files'][key]
    if mode in ('WORLD', 'CLOSE'):
        N.clean_world()
        O = N.module('assign_production_cockpit')
        V = N.module('make_navigation_scene')
        actual = O.observe(N.U,V)
        data = json.dumps(actual)
        baseline = gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes()).decode()
        norm = lambda text: json.loads(re.sub(r'0x[0-9a-fA-F]+','ADDR',text))
        assert norm(data) == norm(baseline), 'Current world differs from delivered baseline'
        (H/(run_id+'-world.json.gz')).write_bytes(gzip.compress(data.encode()))
        r = dict(result='CURRENT_WORLD_EXACT',pid=os.getpid(),actors=len(actual['actors']),map_sha256=N.sha(N.ROOT/key))
        N.write(H/(run_id+'.json'),r)
        if mode == 'CLOSE':
            N.U.SystemLibrary.execute_console_command(N.clean_world(),'QUIT_EDITOR')
        return json.dumps(r)
    if mode == 'TURN_SURVEY':
        spec = importlib.util.spec_from_file_location('_aaa193_survey',H/'turn-survey.py')
        module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module.run(N,H,run_id)
    if mode == 'MOTION':
        spec = importlib.util.spec_from_file_location('_aaa193_motion',H/'capture-motion.py')
        module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module.run(N,H,run_id)
    if mode == 'BED_SURVEY':
        spec = importlib.util.spec_from_file_location('_aaa193_bed',H/'bed-survey.py')
        module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module.run(N,H,run_id)
    assert mode == 'ARRIVE'
    if mode == 'ARRIVE':
        prior = json.loads(Path('D:/SeaplaneVR-Authoring/new-island/flight/aaa193-taxi-in-1/result.json').read_text())
        assert prior['result'] == 'TAXI_IN_PASS' and prior['pid'] == os.getpid()
    file = H/'arrival-pilot.py'
    spec = importlib.util.spec_from_file_location('_aaa193_pilot',file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main('TAXI_BERTH',run_id)

"""Owned arrival-only dispatch. No saved assets, poses, physics or focus edits."""
import importlib.util
import json
import os
from pathlib import Path

def main(N, mode, run_id):
    assert mode == 'ARRIVE'
    H = N.ROOT/'artifacts/islands/island_02/route-readiness-v001'
    owner = json.loads((N.ROOT/'gates/aaa192-route-readiness-2/editor-process.json').read_text(encoding='utf-8-sig'))
    assert os.getpid() == owner['pid'] == 19468
    before = json.loads((H/'before.json').read_text())
    key = 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert N.sha(N.ROOT/key) == before['files'][key]
    prior = json.loads(Path('D:/SeaplaneVR-Authoring/new-island/flight/aaa192-taxi-in-1/result.json').read_text())
    assert prior['result'] == 'TAXI_IN_PASS' and prior['pid'] == os.getpid()
    spec = importlib.util.spec_from_file_location('_aaa192_arrival', H/'arrival-pilot.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main('TAXI_BERTH', run_id)

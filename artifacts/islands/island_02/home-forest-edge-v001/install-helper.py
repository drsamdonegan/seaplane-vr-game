from pathlib import Path
import json
H=Path(__file__).absolute().parent;R=H.parents[3]
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();assert 'FOREST_EDGE1_' not in s;s=s.replace("    sub='rock-patch-v007'","    sub='rock-patch-v007'\n    if mode.startswith('FOREST_EDGE1_'):\n        sub='home-forest-edge-v001';mode=mode.removeprefix('FOREST_EDGE1_')",1);p.write_text(s)
p=H/'views.json';v=json.loads(p.read_text());v['forest_edge_near']=dict(position_cm=[29400,-28500,4080],target_cm=[26600,-28600,4020]);v['forest_edge_walk']=dict(position_cm=[26000,-30500,4030],target_cm=[26800,-27400,3970]);p.write_text(json.dumps(v,indent=2)+'\n')
print('Installed H231 dispatcher and proposed matched forest-edge cameras.')

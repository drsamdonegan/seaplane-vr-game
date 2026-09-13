"""Extract host-side verification JSON from the Blender-verified source arrays; no scene edits."""
from pathlib import Path
import hashlib
import json
import argparse
import re
import numpy as np

root=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group();group.add_argument('--jetty',action='store_true');group.add_argument('--massing',action='store_true');group.add_argument('--config');args=parser.parse_args()
config_name=args.config or ('new_island_massing.json' if args.massing else 'new_island_jetty.json' if args.jetty else 'new_island.json')
if not re.fullmatch(r'new_island(?:_jetty|_massing(?:_v[0-9]+)?)?\.json',config_name):raise ValueError('Declared config required')
p=json.loads((root/'scripts/game'/config_name).read_text())
directory=root/p['source_directory'];report=json.loads((directory/'manifest.json').read_text())
assert hashlib.sha256(Path(report['source']).read_bytes()).hexdigest()==report['source_sha256']
result={}
for mesh in report['meshes']:
    path=directory/(mesh['name']+'.npz');data=np.load(path)
    result[mesh['name']]=dict(vertices_cm=data['unreal_vertices_cm'].tolist(),triangles=len(data['triangles']),source_array_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if 'collision_points_cm' in data:
        result[mesh['name']]['collision_controls']=[dict(point_cm=point.tolist(),normal=normal.tolist()) for point,normal in zip(data['collision_points_cm'],data['collision_normals'])]
target=directory/'native-expectations.json';payload=json.dumps(result,separators=(',',':'))+'\n'
if target.exists():assert target.read_text()==payload,'Retain differing verification output'
else:target.write_text(payload,encoding='utf-8')
print(json.dumps(dict(result='EXPECTED_COORDINATES_READY',meshes=len(result),sha256=hashlib.sha256(target.read_bytes()).hexdigest())))

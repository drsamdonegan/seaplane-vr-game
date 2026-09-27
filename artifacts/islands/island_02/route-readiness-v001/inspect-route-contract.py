"""Read-only route handoff derived from the current saved world and jetty source."""
from pathlib import Path
import gzip
import hashlib
import json
import math
import re

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
H = ROOT / 'artifacts/islands/island_02/route-readiness-v001'
WORLD = Path('D:/SeaplaneVR-Authoring/new-island/native/aaa192-current-world-1/world.json.gz')
BASELINE = ROOT / 'artifacts/islands/island_02/sky-streak-v001/production-world.json.gz'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def world(path):
    # Normalize only transient pointer addresses, not names or actor properties.
    return json.loads(re.sub(r'0x[0-9a-fA-F]+', 'ADDR', gzip.decompress(path.read_bytes()).decode()))

current = world(WORLD)
assert current == world(BASELINE), 'Current native world differs from the delivered world'
before = json.loads((H / 'before.json').read_text())
map_path = 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(ROOT / map_path) == before['files'][map_path]
jetty = [v for v in current['actors'].values() if v['label'] == 'Island02_BarrelJetty']
assert len(jetty) == 1
jetty = jetty[0]
placement_path = ROOT / 'artifacts/islands/island_02/massing-v035/runtime-config.json'
placement = json.loads(placement_path.read_text())['world_transform']
theta = math.radians(placement['yaw_deg'])
c, s = math.cos(theta), math.sin(theta)

def local(point):
    x = (point[0] - placement['location_cm'][0]) / 100
    y = (point[1] - placement['location_cm'][1]) / 100
    return [c*x+s*y, -s*x+c*y, (point[2]-placement['location_cm'][2])/100]

anchor = local(jetty['transform'][:3])
assert math.dist(anchor, [0, 225, 0]) < 0.0001
physical_path = ROOT / 'artifacts/islands/island_02/jetty-shape-v002/physical.json'
physical = json.loads(physical_path.read_text())
assert physical['pose']['anchor']['location_cm'] == jetty['transform'][:3]
deck_bounds = next(row for row in physical['geometry'] if row['name'] == 'SM_Island02_FloatingJetty')['mesh_bounds_cm']
deck_y = [anchor[1] + row[1]/100 for row in deck_bounds]
assert 218 < deck_y[0] < 219 and 231 < deck_y[1] < 232
old_path = ROOT / 'scripts/game/new_island_taxi_review.json'
old = json.loads(old_path.read_text())
old_target = old['target_body_island_local_m']
report = {
    'result': 'CURRENT_WORLD_AND_ROUTE_HANDOFF',
    'scope': 'Read-only inspection. No flight, taxi, berth, collision sweep or headset pass.',
    'world_sha256': sha(WORLD), 'baseline_world_sha256': sha(BASELINE),
    'map_sha256': sha(ROOT/map_path), 'normalized_world_equal': True,
    'actor_count': len(current['actors']), 'placement': placement,
    'jetty_anchor_local_m': anchor,
    'floating_deck_longitudinal_interval_local_m': deck_y,
    'old_body_target_local_m': old_target,
    'old_target_before_deck_longitudinal_distance_m': deck_y[0]-old_target[1],
    'important_limit': 'Distance is longitudinal body-reference-to-deck-end distance, not full-aircraft clearance.',
    'required_before_berth_pilot': [
        'Measure current aircraft float, wing and cockpit envelopes against the actual shortened deck.',
        'Choose an alongside target and verify full swept collision/depth margin before driving it.',
        'Retain focus/readiness guards and normal input actions; require stopped engine-off arrival telemetry.',
        'Record offshore landing, arch passage and actual berth separately; no debug-camera acceptance.'
    ],
    'source_hashes': {str(p.relative_to(ROOT)): sha(p) for p in [placement_path, physical_path, old_path]},
}
(H/'route-contract.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('result','actor_count','jetty_anchor_local_m','floating_deck_longitudinal_interval_local_m','old_target_before_deck_longitudinal_distance_m')}, indent=2))

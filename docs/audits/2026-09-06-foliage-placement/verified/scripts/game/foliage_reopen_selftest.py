"""Exercise reload comparison on the retained real before/after native scenes."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import types

sys.modules['unreal'] = types.ModuleType('unreal')
import place_foliage_rollout as placement
import navigation_scene_contract as contract

root = Path(__file__).resolve().parents[2]
before = json.loads((root / 'gates/foliage-placement/p2-foliage-placement-2/receipt.json').read_text())
after = json.loads((root / 'gates/foliage-placement/p2-foliage-placement-fresh-2/receipt.json').read_text())
scopes = {row['actor']:row['primitive_scope'] for row in after['rows']}
nav = types.SimpleNamespace(C=contract)
aliases = placement.compare_reopened_scene(nav, before['scene_after'], after['scene_before'], before['rows'], scopes)
assert len(aliases) == 21
actor = before['rows'][0]['actor']
cases = []
changed = deepcopy(after['scene_before'])
changed['actors'][actor]['transform'][0] += 1
cases.append(('runtime movement rejected', changed, scopes))
changed = deepcopy(after['scene_before'])
del changed['actors'][actor]['components'][scopes[actor]['runtime_hism']]
cases.append(('missing runtime HISM rejected', changed, scopes))
changed_scopes = deepcopy(scopes)
changed_scopes[actor]['editor_decorations'][0]['is_editor_only'] = False
cases.append(('non-editor decoration rejected', after['scene_before'], changed_scopes))
changed_scopes = deepcopy(scopes)
changed_scopes[actor]['editor_decorations'][0]['no_collision'] = False
cases.append(('colliding decoration rejected', after['scene_before'], changed_scopes))
for name, scene, current in cases:
    try:
        placement.compare_reopened_scene(nav, before['scene_after'], scene, before['rows'], current)
    except ValueError:
        pass
    else:
        raise AssertionError(name)
print(json.dumps({'checks':5, 'result':'PASS', 'actual_editor_sprite_aliases':len(aliases)}))

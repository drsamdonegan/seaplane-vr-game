"""Compare fresh native sessions, ignoring only the inspected Color pointer address."""
from pathlib import Path
import gzip,json,re
ROOT=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
paths=[ROOT/f'aaa02-face{i}-inspect-1/world-before.json.gz' for i in (2,3)]
worlds=[json.loads(gzip.decompress(p.read_bytes())) for p in paths]
actor='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.DirectionalLight_0'
component=actor+'.LightComponent0'
values=[]
for w in worlds:
    settings=w['actors'][actor]['components'][component]['lighting_settings']
    value=settings['light_color'];values.append(value)
    assert re.fullmatch(r"<Struct 'Color' \(0x[0-9A-Fa-f]+\) \{b: 255, g: 255, r: 255, a: 255\}>",value)
    settings['light_color']={'b':255,'g':255,'r':255,'a':255}
assert worlds[0]==worlds[1]
report=dict(result='FRESH_BASELINE_WORLD_EXACT_EXCEPT_COLOR_ADDRESS',sources=[str(p) for p in paths],
    inspected_values=values,actual_color_exact=True,
    scope='All observed scene fields exact after removing only this inspected in-memory struct address. Wind time and texture warmup are not normalized or evidence of geometry improvement.')
(ROOT/'aaa02-face3-inspect-1/baseline-equivalence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))

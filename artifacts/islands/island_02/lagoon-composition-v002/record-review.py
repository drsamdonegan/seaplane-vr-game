"""Record the eight actual native images reviewed in this task."""
from pathlib import Path
import json,hashlib,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island');H=Path(__file__).parent
OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-composition'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
images=[]
for phase in ('before','after'):
    for view,file in [('flank','shore_flank.png'),('close','inner_wall.png'),('wide','whole_lagoon.png'),('aerial','whole_island.png')]:
        source=DATA/'art-native'/f'aaa02-composition-{phase}-{view}-1'/file
        target=OUT/f'{phase}-{view}.png';shutil.copy2(source,target);assert sha(target)==sha(source)
        images.append(dict(path=str(source),audit=target.name,sha256=sha(source),viewed=True))
record=dict(decision='REJECTED_ARTIFICIAL_MASONRY_AND_POLYGON_FRACTURES',source_sha256='2c9a5d14ce4ca0611c02dce35d56796a495f7b997021e8fb2c452eac1d4ead8f',images=images,
 findings=[
 'The flank is more consistent in layer size, but repeated black slot-like recesses replace the old coarse ledges.',
 'The close view shows an oversized straight-edged projecting mass and dark horizontal cuts. This is less natural than the retained V33 local refinement.',
 'The whole-lagoon view exposes brick-like courses on the refined central wall and a large angular polygon fracture network. Local physical checks do not qualify this art.',
 'The aerial retains the regular bowl, pale rim, uniform crescent and patchy canopy. Broad composition remains unresolved.',
 'No evident new water or plant difference in the matched stills. Static comparisons do not establish motion, VR or performance acceptance.'
 ],
 retained=False,canonical_map_sha256='8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8',
 next_method='Do not vary the same rectangular fragment grid or closed Voronoi fracture field again. Establish an irregular connected cliff composition with a few intentionally shaped buttresses, recesses and discontinuous ledges, judged in neutral and lit whole-lagoon views before applying repeated fine strata. Carry forward mixed-resolution edge alignment, cap normal separation and rooted ledge protection.')
(H/'visual-review.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(dict(decision=record['decision'],actual_images=len(images))))

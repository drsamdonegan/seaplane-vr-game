"""Record actual inspected native frames and retain an unaltered motion export."""
from pathlib import Path
import json,runpy
H=Path(__file__).parent
viewed=['aaa34-before-leaf-1/leaf_close.png','aaa34-before-canopy-1/canopy_detail.png','aaa34-before-aerial-1/whole_island.png','aaa34-pilot-leaf-1/leaf_close.png','aaa34-twig-leaf-1/leaf_close.png','aaa34-twig-canopy-1/canopy_detail.png','aaa34-twig-aerial-1/whole_island.png']
viewed += [f'aaa34-before-motion-1/native-{i:03d}.png' for i in (3,20,39)]
viewed += [f'aaa34-twig-motion-1/native-{i:03d}.png' for i in (3,21,41)]
review=dict(decision='retain_working_revision',classification='PROGRESS',viewed=viewed,findings=['The prominent detached twig in the upper-left sky of the matched leaf-close view is removed, with several smaller isolated slivers also absent.','Close leaves and bark keep their previous coverage and shading. Broad canopy and aerial silhouettes remain full.','Three inspected samples from each camera sequence retain coherent tree placement and canopy masses.'],limits=['Only named motion samples inspected; no full-rate playback, LOD-transition, played flight or headset acceptance.','A thin twig remains near the upper-right sky edge. Do not claim all apparent floating branches solved: leaf-bearing and conservatively excluded pieces were retained.','Fine leaf edge noise, remaining branch/LOD continuity, stone shapes/gravel uniformity, shelf variation and arch water band remain open.'],whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
text=(H.with_name('shelf-transition-v001')/'retain-motion.py').read_text().replace('2026-09-20-shelf-transition','2026-09-20-twig-continuity').replace('aaa33-fairing-motion-1','aaa34-twig-motion-1').replace('SHELF_TRANSITION','TWIG_CONTINUITY').replace('shelf-motion.webp','canopy-motion.webp').replace('[3,21,40]','[3,21,41]')
(H/'retain-motion.py').write_text(text)
runpy.run_path(str(H/'retain-motion.py'))

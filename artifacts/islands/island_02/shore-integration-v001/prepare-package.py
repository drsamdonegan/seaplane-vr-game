"""Prepare the scoped art delivery using the established native/package pipeline."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('foliage-normals-v001')
viewed=['aaa32-before-reef-1/reef_close.png','aaa32-before-broad-1/reef_broad.png','aaa32-stonedepth-reef-1/reef_close.png','aaa32-stonedepth-broad-1/reef_broad.png','aaa32-no-water-reef-1/reef_close.png','aaa32-no-refraction-reef-1/reef_close.png']
viewed += [run+'/native-'+i+'.png' for run in ['aaa32-before-motion-1','aaa32-stone-motion-1'] for i in ['003','020','039']]
review=dict(decision='retain_working_revision',revision='StoneDepth01',viewed=viewed,observations=['Original stones read as pale disconnected chips over the seabed. Candidate depth attenuation removes the chalky top surfaces and makes them sit more naturally in the water.','Warm to cool variation follows actual world depth and the same attenuation used by the surrounding submerged ground.','Broader composition and three moving samples per sequence retain visible stones without conspicuous pale dots.'],limits=['42 native frames recorded per sequence; only samples3/20/39 inspected. Not continuous played or stereo footage.','The narrow shelf line remains; hiding water/refraction controls did not establish a cause. All diagnostic settings restored.','Some angular stone outlines and shallow gravel uniformity remain; this is not final AAA acceptance.'],diagnostics_restored=dict(water_visible=True,refraction_quality=2),whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
names=['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','reverify-package.py','verify-cook.py','restore-build-logs.py','retain-evidence.py','retain-motion.py']
for name in names:
 t=(P/name).read_text().replace('foliage-normals','shore-integration').replace('aaa31','aaa32').replace('FOLIAGE_NORMALS','SHORE_INTEGRATION')
 if name=='retain-motion.py':t=t.replace('aaa32-normals-motion-1','aaa32-stone-motion-1').replace('foliage-motion.webp','shore-motion.webp').replace('[3,21,40]','[3,20,39]')
 (H/name).write_text(t)
t=(P/'select-build.py').read_text().replace('new-island-foliage-normals-1','new-island-shore-integration-1').replace('runtime-foliage-normals-review-1','runtime-shore-integration-review-1').replace('new-island-reef-clusters-1','new-island-foliage-normals-1').replace('foliage crown shading','submerged stone shading');(H/'select-build.py').write_text(t)
C=R/'gates/mcp/aaa32-shore-integration-package-1';C.mkdir(exist_ok=False)
(C/'build.ps1').write_text((R/'gates/mcp/aaa31-foliage-normals-package-1/build.ps1').read_text().replace('foliage-normals','shore-integration'))
F=R/'gates/mcp/aaa32-shore-integration-reopen-1';F.mkdir(exist_ok=False)
(F/'launch.ps1').write_text((R/'gates/mcp/aaa32-shore-integration-native-1/launch.ps1').read_text().replace('aaa32-shore-integration-native-1','aaa32-shore-integration-reopen-1'))
print('Review receipt and delivery helpers prepared')

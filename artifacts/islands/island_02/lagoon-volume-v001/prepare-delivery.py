"""Prepare this stage's fresh owner, package and exact preservation checks."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-readability-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1','check-combat-startup.py','verify-preservation.py'):
 t=(P/n).read_text().replace('new-island-lagoon-readability-1','new-island-lagoon-volume-1').replace('aaa44-lagoon-readability-package-1','aaa45-lagoon-volume-package-1').replace('runtime-lagoon-readability-review-1','runtime-lagoon-volume-review-1').replace('PACKAGED_LAGOON_READABILITY_VISUALLY_REVIEWED','PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED').replace('LAGOON_READABILITY_PRESERVATION_PASS','LAGOON_VOLUME_PRESERVATION_PASS')
 if n=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/new-island-beach-tufts-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-lagoon-readability-1/archive/Windows'").replace('Smoother entrance water plus existing art and combat review build','Clearer shaded lagoon seabed plus existing art and combat review build')
 if n=='prepare-runtime.py':t=t.replace("views['home_water']=", "views['interior_oblique']=dict(position=[-24,116,68],target=[0,187,-3])\nviews['home_water']=")
 if n=='verify-cook.py':
  t=t.replace("read(H/'live-prepared.json')", "read(H.with_name('lagoon-readability-v001')/'live-prepared.json')")
  t=t.replace("read(H.with_name('beach-occlusion-v001')/'prepared.json')['proof']", "read(H/'bounce-prepared.json')['proof']")
 if n=='verify-preservation.py':
  start=t.index("sea=next(a for a in expected['actors']");end=t.index("actual=json.loads",start)
  t=t[:start]+"for row in read(H/'bed-inspection.json')['groups']:\n c=expected['actors'][row['actor']]['components'][row['component']];path=saved['bed_materials'][row['material']]\n for key in ('materials','override_materials'):c[key][row['slot']]=path\n"+t[end:]
  t=t.replace("read(H/'live-prepared.json')['signature']", "read(H/'baseline.json')['saved']['signature']").replace('only_material_bindings_changed=1','only_material_bindings_changed=3')
 if n.endswith('.py'):ast.parse(t)
 assert not (H/n).exists();(H/n).write_text(t)
for name in ('aaa45-lagoon-volume-package-1','aaa45-lagoon-volume-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa44-lagoon-readability-package-1/build.ps1').read_text().replace('new-island-lagoon-readability-1','new-island-lagoon-volume-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa45-lagoon-volume-native-1/launch.ps1').read_text().replace('aaa45-lagoon-volume-native-1',name))
print('Prepared fresh editor, package and runtime helpers; no build launched')

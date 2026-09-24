"""Prepare regional-sky delivery, preserving prior source, cook and launchers."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-volume-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1','check-combat-startup.py','verify-preservation.py'):
 t=(P/n).read_text().replace('new-island-lagoon-volume-1','new-island-sky-composition-1').replace('aaa45-lagoon-volume-package-1','aaa48-sky-composition-package-1').replace('runtime-lagoon-volume-review-1','runtime-sky-composition-review-1').replace('PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED','PACKAGED_SKY_COMPOSITION_VISUALLY_REVIEWED').replace('LAGOON_VOLUME_PRESERVATION_PASS','SKY_COMPOSITION_PRESERVATION_PASS')
 if n=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/new-island-lagoon-readability-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows'").replace('Clearer shaded lagoon seabed plus existing art and combat review build','Regional cumulus sky plus existing art and combat review build')
 if n=='prepare-runtime.py':
  t=t.replace("views['home_water']=", "views['home_sky']=dict(position=[0,0,0],target=[0,1,0])\nviews['home_water']=")
  t=t.replace("if name=='home_water':p=[6000,-15500,290];rot=[-25,155,0]", "if name=='home_water':p=[6000,-15500,290];rot=[-25,155,0]\n if name=='home_sky':p=[6000,-15500,290];rot=[math.degrees(math.atan2(3710,math.hypot(-8213.43,3830.4))),155,0]")
 if n=='verify-cook.py':
  t=t.replace("read(H/'bounce-prepared.json')", "read(H.with_name('lagoon-volume-v001')/'bounce-prepared.json')")
  t=t.replace("actor['label']=='GEN_Sea'", "actor['label'] in ('GEN_Sea','SkyDome')")
  t=t.replace("promotion['built_data']=", "sky=read(H/'material-prepared.json');include(sky['parent']);include(sky['texture'])\nfor node in sky['graph']['nodes']:include(node.get('properties',{}).get('texture'))\npromotion['built_data']=")
 if n=='verify-preservation.py':
  start=t.index("for row in read(H/'bed-inspection.json')");end=t.index("actual=json.loads",start)
  t=t[:start]+"info=read(H/'sky-inspection.json');c=expected['actors'][info['actor']]['components'][info['component']]\nfor key in ('materials','override_materials'):c[key][0]=saved['sky_material']\n"+t[end:]
  t=t.replace('only_material_bindings_changed=3','only_material_bindings_changed=1')
 if n.endswith('.py'):ast.parse(t)
 assert not (H/n).exists();(H/n).write_text(t)
for name in ('aaa48-sky-composition-package-1','aaa48-sky-composition-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa45-lagoon-volume-package-1/build.ps1').read_text().replace('new-island-lagoon-volume-1','new-island-sky-composition-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa48-sky-composition-native-1/launch.ps1').read_text().replace('aaa48-sky-composition-native-1',name))
print('Prepared fresh editor, package and runtime helpers; no build launched')

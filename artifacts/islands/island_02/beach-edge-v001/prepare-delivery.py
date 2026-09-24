"""Prepare fixed cameras and integrity checks for the MineralBeach02 delivery."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('sky-composition-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1','check-combat-startup.py','verify-preservation.py'):
 t=(P/n).read_text().replace('new-island-sky-composition-1','new-island-beach-edge-1').replace('aaa48-sky-composition-package-1','aaa50-beach-edge-package-1').replace('runtime-sky-composition-review-1','runtime-beach-edge-review-1').replace('PACKAGED_SKY_COMPOSITION_VISUALLY_REVIEWED','PACKAGED_BEACH_EDGE_VISUALLY_REVIEWED').replace('SKY_COMPOSITION_PRESERVATION_PASS','BEACH_EDGE_PRESERVATION_PASS')
 if n=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-sky-composition-1/archive/Windows'").replace('Regional cumulus sky plus existing art and combat review build','Rounded beach sediment plus existing art and combat review build')
 if n=='prepare-runtime.py':t=t.replace("views['home_water']=", "views.update(shore_close=dict(position=[15,228,1.7],target=[20,222,0]),shore_float=dict(position=[20,209,1.4],target=[18,230,2.5]))\nviews['home_water']=")
 if n=='verify-cook.py':
  t=t.replace("sky=read(H/'material-prepared.json')","sky=read(H.with_name('sky-composition-v001')/'material-prepared.json')")
  t=t.replace(" include(row['parent'])\n for node in row['graph']['nodes']", " if 'M_BedBounce01_0.' in row['parent']:continue\n include(row['parent'])\n for node in row['graph']['nodes']")
  t=t.replace("promotion['built_data']=", "beach=read(H/'prepared2.json');include(beach['parent'])\nfor node in beach['graph']['nodes']:include(node.get('properties',{}).get('texture'))\nfor row in beach['textures'].values():include(row['path'])\npromotion['built_data']=")
 if n=='verify-preservation.py':
  start=t.index("info=read(H/'sky-inspection.json')");end=t.index("actual=json.loads",start)
  t=t[:start]+"info=read(H/'groups.json')[0];c=expected['actors'][info['actor']]['components'][info['component']]\nfor key in ('materials','override_materials'):\n for slot in (1,3):c[key][slot]=saved['beach_material']\n"+t[end:]
  t=t.replace('only_material_bindings_changed=1','only_material_bindings_changed=2')
 if n.endswith('.py'):ast.parse(t)
 assert not (H/n).exists();(H/n).write_text(t)
for name in ('aaa50-beach-edge-package-1','aaa50-beach-edge-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa48-sky-composition-package-1/build.ps1').read_text().replace('new-island-sky-composition-1','new-island-beach-edge-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa50-beach-edge-native-1/launch.ps1').read_text().replace('aaa50-beach-edge-native-1',name))
print('Prepared fresh editor, package and runtime helpers; no build launched')

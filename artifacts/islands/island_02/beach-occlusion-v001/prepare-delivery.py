"""Prepare the proven delivery helpers for this material-only stage; do not run a build."""
from pathlib import Path
import ast
H=Path(__file__).parent;P=H.with_name('shore-contact-v002')
for name in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1'):
 text=(P/name).read_text().replace('new-island-beach-stones-2','new-island-beach-occlusion-1').replace('aaa40-beach-stones-package-2','aaa41-beach-occlusion-package-1').replace('runtime-beach-stones-review-1','runtime-beach-occlusion-review-1')
 if name=='select-build.py':text=text.replace("previous='D:/SeaplaneVR-Builds/new-island-tree-breeze-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-beach-stones-2/archive/Windows'").replace('Beach stone review build','Beach contact shading review build')
 if name=='verify-cook.py':
  text=text.replace("for row in read(H.with_name('sediment-mosaic-v001')/'prepared3.json')['proof'].values():include(row['parent'])\n",'')
  text=text.replace("promotion['built_data']=", "for row in read(H/'prepared.json')['proof'].values():\n include(row['parent'])\n for node in row['graph']['nodes']:include(node.get('properties',{}).get('texture'))\nfor node in read(H/'stone-prepared.json')['graph']['nodes']:include(node.get('properties',{}).get('texture'))\ninclude(read(H/'prepared.json')['texture'])\npromotion['built_data']=")
 if name.endswith('.py'):ast.parse(text)
 (H/name).write_text(text)

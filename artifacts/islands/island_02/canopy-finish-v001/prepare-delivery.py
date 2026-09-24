"""Reuse verified delivery controls with explicit CanopySurface scope."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('shoreline-form-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for name in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1','check-combat-startup.py','verify-preservation.py','check-owners.ps1'):
 t=(P/name).read_text().replace('new-island-shoreline-form-1','new-island-canopy-surface-1').replace('aaa51-shoreline-form','aaa52-canopy-finish').replace('runtime-shoreline-form-review-1','runtime-canopy-surface-review-1').replace('PACKAGED_SHORELINE_FORM_VISUALLY_REVIEWED','PACKAGED_CANOPY_SURFACE_VISUALLY_REVIEWED').replace('SHORELINE_FORM_PRESERVATION_PASS','CANOPY_SURFACE_PRESERVATION_PASS')
 if name=='prepare-runtime.py':t=t.replace('commands=[]; records=[]',"views.update(dict(pilot_close=dict(position=[69,193,51],target=[67,198,51]),pilot_mid=dict(position=[83,184,49],target=[67,198,48])))\ncommands=[]; records=[]")
 if name=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-shoreline-form-1/archive/Windows'").replace('Gentler shoreline plus existing art and combat review build','Softer leaf surface plus existing shoreline art and combat review build')
 if name=='verify-cook.py':
  for f in ('water-manifest.json','water-source-graph.json','water-inspection.json'):t=t.replace("H/'"+f+"'","H.with_name('shoreline-form-v001')/'"+f+"'")
  t=t.replace("promotion['built_data']=","for row in read(H/'prepared.json')['proof'].values():\n for node in row['graph']['nodes']:include(node.get('properties',{}).get('texture'))\npromotion['built_data']=")
 if name=='verify-preservation.py':
  a=t.index("info=read(H/'group.json')");b=t.index('# UE\'s Color repr',a)
  t=t[:a]+'''mapping=read(H/'prepared.json')['materials'];changed=0
for group in read(H/'groups.json'):
 row=expected['actors'][group['actor']]['components'][group['component']]
 changed+=sum(x in mapping for x in row['materials'])
 for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in row[key]]
assert changed==18
actual=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()))
'''+t[b:]
  t=t.replace("assert candidate['graph_signature']==saved['signature']","assert base['saved']['signature']==saved['signature']")
  t=t.replace('terrain_mesh_bindings=1,water_material_bindings=1,stone_heights_changed=changed,rotation_scale_roundoff=roundoff','near_leaf_materials=5,near_leaf_bindings=changed').replace('original_master_preserved_new_master_verified=True','full_master_unchanged=True')
 if name.endswith('.py'):ast.parse(t)
 assert not (H/name).exists();(H/name).write_text(t)
for name in ('aaa52-canopy-finish-package-1','aaa52-canopy-finish-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa51-shoreline-form-package-1/build.ps1').read_text().replace('new-island-shoreline-form-1','new-island-canopy-surface-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa52-canopy-finish-native-1/launch.ps1').read_text().replace('aaa52-canopy-finish-native-1',name))
print('Fresh editor/package/runtime controls ready')

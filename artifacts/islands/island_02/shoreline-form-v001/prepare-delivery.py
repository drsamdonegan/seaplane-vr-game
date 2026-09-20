"""Prepare the existing verified delivery workflow for ShorelineForm01."""
from pathlib import Path
import ast,subprocess,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-edge-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for name in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1','check-combat-startup.py','verify-preservation.py','check-owners.ps1'):
 t=(P/name).read_text().replace('new-island-beach-edge-1','new-island-shoreline-form-1').replace('aaa50-beach-edge','aaa51-shoreline-form').replace('runtime-beach-edge-review-1','runtime-shoreline-form-review-1').replace('PACKAGED_BEACH_EDGE_VISUALLY_REVIEWED','PACKAGED_SHORELINE_FORM_VISUALLY_REVIEWED').replace('BEACH_EDGE_PRESERVATION_PASS','SHORELINE_FORM_PRESERVATION_PASS')
 if name=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/new-island-sky-composition-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows'").replace('Rounded beach sediment plus existing art and combat review build','Gentler shoreline plus existing art and combat review build')
 if name=='verify-cook.py':
  t=t.replace("beach=read(H/'prepared2.json')","beach=read(H.with_name('beach-edge-v001')/'prepared2.json')")
  t=t.replace("water=read(H.with_name('shelf-transition-v001')/'water-manifest.json')","water=read(H/'water-manifest.json')")
  t=t.replace("include(read(H.with_name('lagoon-readability-v001')/'live-prepared.json')['parent'])","include(water['parent'])")
  t=t.replace("for node in read(H.with_name('lagoon-readability-v001')/'live-prepared.json')['graph']['nodes']:include(node.get('properties',{}).get('texture'))", "for node in read(H/'water-source-graph.json')['nodes']:\n texture=node.get('properties',{}).get('texture')\n if texture==read(H/'water-inspection.json')['texture']:texture=water['texture']\n include(texture)")
  t=t.replace("promotion['built_data']=","include(water['texture']);include(water['material'])\npromotion['built_data']=")
 if name=='verify-preservation.py':
  a=t.index("info=read(H/'groups.json')");b=t.index('# UE\'s Color repr',a)
  t=t[:a]+'''info=read(H/'group.json');expected['actors'][info['actor']]['components'][info['component']]['mesh']='/Game/SeaplaneVR/Islands/Island02/ShorelineForm_V1Trial/SM_Island02_ShorelineForm01.SM_Island02_ShorelineForm01'
water=read(H/'water-inspection.json');candidate=read(H/'water-manifest.json')
for k in ('materials','override_materials'):expected['actors'][water['actor']]['components'][water['component']][k]=[candidate['material']]
actual=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));changed=0;roundoff=0.
for group in read(H/'stone-mapping.json'):
 a=expected['actors'][group['actor']]['components'][group['component']];b=actual['actors'][group['actor']]['components'][group['component']]
 for item,x,y in zip(group['rows'],a['instance_local_transforms'],b['instance_local_transforms']):
  dz=item['shift_z_m'];assert x[:2]==y[:2] and abs(y[2]-x[2]-100*dz)<1e-5;err=max(abs(i-j) for i,j in zip(x[3:],y[3:]));assert err<1e-12;roundoff=max(roundoff,err)
  if dz:changed+=1
  else:assert x==y
 for k in ('instance_local_transforms','instance_transforms_sha256'):a[k]=b[k]
assert changed==693
'''+t[b:]
  t=t.replace("assert read(H/'baseline.json')['saved']['signature']==saved['signature']","assert candidate['graph_signature']==saved['signature']")
  t=t.replace('only_material_bindings_changed=2','terrain_mesh_bindings=1,water_material_bindings=1,stone_heights_changed=changed,rotation_scale_roundoff=roundoff').replace('full_master_and_18_tree_derivatives_exact=True','original_master_preserved_new_master_verified=True,tree_derivatives_exact=True')
 if name.endswith('.py'):ast.parse(t)
 assert not (H/name).exists();(H/name).write_text(t)
for name in ('aaa51-shoreline-form-package-1','aaa51-shoreline-form-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa50-beach-edge-package-1/build.ps1').read_text().replace('new-island-beach-edge-1','new-island-shoreline-form-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa51-shoreline-form-native-2/launch.ps1').read_text().replace('aaa51-shoreline-form-native-2',name))
print('Prepared fresh editor, package, runtime and preservation checks')

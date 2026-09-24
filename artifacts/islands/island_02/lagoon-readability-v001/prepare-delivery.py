"""Prepare current single-water-binding delivery using the proven AAA43 runners."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-tufts-v002');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1','check-combat-startup.py'):
 t=(P/n).read_text().replace('new-island-beach-tufts-1','new-island-lagoon-readability-1').replace('aaa43-beach-tufts-package-1','aaa44-lagoon-readability-package-1').replace('runtime-beach-tufts-review-1','runtime-lagoon-readability-review-1').replace('PACKAGED_BEACH_TUFTS_VISUALLY_REVIEWED','PACKAGED_LAGOON_READABILITY_VISUALLY_REVIEWED').replace('BEACH_TUFT_PRESERVATION_PASS','LAGOON_READABILITY_PRESERVATION_PASS')
 if n=='check-combat-startup.py':t=t.replace("base['external']['preserve_external_files']","base['external_files']")
 if n=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/aerial-combat-1/archive/Windows'","previous='D:/SeaplaneVR-Builds/new-island-beach-tufts-1/archive/Windows'").replace('Fuller beach tufts plus existing aerial combat review build','Smoother entrance water plus existing art and combat review build')
 if n=='verify-cook.py':t=t.replace("include(water['parent'])","include(read(H/'live-prepared.json')['parent'])").replace("promotion['built_data']=","include(read(H/'live-prepared.json')['parent'])\nfor node in read(H/'live-prepared.json')['graph']['nodes']:include(node.get('properties',{}).get('texture'))\npromotion['built_data']=")
 if n=='prepare-runtime.py':
  t=t.replace("commands=[]; records=[]","views['home_water']=dict(position=[0,0,0],target=[0,1,0])\ncommands=[]; records=[]")
  t=t.replace(" frame=120+i*1000"," if name=='home_water':p=[6000,-15500,290];rot=[-25,155,0]\n frame=120+i*1000")
 if n.endswith('.py'):ast.parse(t)
 assert not (H/n).exists();(H/n).write_text(t)
for name in ('aaa44-lagoon-readability-package-1','aaa44-lagoon-readability-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa43-beach-tufts-package-1/build.ps1').read_text().replace('new-island-beach-tufts-1','new-island-lagoon-readability-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa44-lagoon-readability-native-1/launch.ps1').read_text().replace('aaa44-lagoon-readability-native-1',name))
# Scope comparison carries the previous stage's precise Color-repr normalization.
t=(P/'verify-preservation.py').read_text().replace("base['external']['preserve_external_files']","base['external_files']")
begin=t.index("before=read(H/'groups.json')");end=t.index("actual=json.loads",begin)
t=t[:begin]+"world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));expected=copy.deepcopy(world)\nsea=next(a for a in expected['actors'].values() if a['label']=='GEN_Sea');c=next(c for c in sea['components'].values() if c.get('materials'));c['materials']=c['override_materials']=[saved['material']]\n"+t[end:]
t=t.replace("assert read(H/'native-fidelity.json')['result']=='BEACH_TUFTS_SOURCE_NATIVE_PASS' and read(H/'root-contact.json')['maximum_added_gap_m']<0","assert read(H/'live-prepared.json')['signature']==saved['signature']")
t=t.replace('BEACH_TUFT_PRESERVATION_PASS','LAGOON_READABILITY_PRESERVATION_PASS').replace('only_mesh_bindings_changed=5','only_material_bindings_changed=1');ast.parse(t);(H/'verify-preservation.py').write_text(t)
print('Prepared fresh reopen, package, runtime and preservation helpers; no build or selection started')

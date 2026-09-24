from pathlib import Path
import json,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];B=H.with_name('canopy-distance-delivery-v001')
control=R/'gates/mcp/aaa145-shore-package-1';storage=Path('D:/SeaplaneVR-Authoring/new-island/gates/aaa145-shore-package-1')
assert not control.exists() and not storage.exists();storage.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{control}' -Target '{storage}' | Out-Null"],check=True)
rows=[]
for p,d in json.loads((H/'baseline.json').read_text())['unrelated'].items():
 target=control/'preserved'/p;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/p,target);rows.append(dict(path=p,sha256=d))
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
t=(B/'restore-build-logs.ps1').read_text().replace('aaa138-canopy-package-1','aaa145-shore-package-1').replace('aaa138-','aaa145-');(H/'restore-build-logs.ps1').write_text(t)
for name in ['select-build.py','check-combat-startup.py']:
 p=H/name;t=p.read_text().replace('runtime-canopy-distance-review-1','runtime-shore-release-review-1');p.write_text(t)
p=H/'select-build.py';t=p.read_text();start=t.index("assert read(H.with_name('canopy-distance-v001')");end=t.index('\n',start);t=t[:start]+"assert read(H/'runtime-motion-review.json')['result']=='PACKAGED_SHORE_MOTION_REVIEWED'"+t[end:];a=t.index("scope='Lighter held-distance");z=t.index("',whole_goal_accepted=False)",a)
t=t[:a]+"scope='Reviewed shoreline geometry, matched bathymetry, depth450 materials and392stone shifts. Exact625world save/reopen, packaged startup, stationary and moving camera review verified. Home, aircraft controls, canopy, rickety jetty, arch and flowing cliff caustics retained. Played arrival, stereo performance and final user visual acceptance remain open."+t[z:];p.write_text(t)
p=H/'verify-cook.py';t=p.read_text();marker="for name,digest in water['packages'].items():";assert marker in t
t=t.replace(marker,"""shore=read(H/'water-manifest.json');old_texture=read(H/'water-inspection.json')['texture']
water['packages']={p:d for p,d in saved['packages'].items() if '/ShoreGradeWater_V1Trial/' in p}
water['texture_bindings']={k:(shore['texture'] if v==old_texture else v) for k,v in water['texture_bindings'].items()}
water.update(parent=shore['parent'],material=shore['material'])
for node in water['graph']['nodes']:
 if node.get('properties',{}).get('texture')==old_texture:node['properties']['texture']=shore['texture']
for name,digest in water['packages'].items():""")
t=t.replace("remesh=read(H.with_name('beach-remesh-integration-v001')/'water-manifest.json');include(remesh['texture'])","include(shore['texture'])");p.write_text(t)
print('Package evidence and unrelated backups prepared; runtime/cook checks target new release.')

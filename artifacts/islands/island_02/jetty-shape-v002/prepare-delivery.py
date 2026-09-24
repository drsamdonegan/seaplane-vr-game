from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('jetty-surface-v001')
for rel,storage in [('gates/mcp/aaa54-jetty-shape-package-1','control/aaa54-jetty-shape-package-1'),('gates/mcp/aaa54-jetty-shape-checkpoint','control/aaa54-jetty-shape-checkpoint'),('docs/audits/new-island/2026-09-20-rickety-jetty','audits/2026-09-20-rickety-jetty')]:
 p=R/rel;d=Path('D:/SeaplaneVR-Authoring/new-island')/storage
 assert not p.exists();d.mkdir(parents=True);subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{p}' -Target '{d}' | Out-Null"],check=True)
c=R/'gates/mcp/aaa54-jetty-shape-package-1';t=(R/'gates/mcp/aaa53-jetty-surface-package-1/build.ps1').read_text().replace('new-island-jetty-surface-1','new-island-rickety-jetty-2');(c/'build.ps1').write_text(t)
for name in ('capture-runtime.ps1','restore-build-logs.ps1','prepare-runtime.py','summarize-runtime.py','verify-runtime-startup.py','check-combat-startup.py','verify-cook.py','reverify-package.py','select-build.py','check-owners.ps1'):
 t=(P/name).read_text().replace('new-island-jetty-surface-1','new-island-rickety-jetty-2').replace('runtime-jetty-surface-review-1','runtime-rickety-jetty-review-1').replace('aaa53-jetty-surface-package-1','aaa54-jetty-shape-package-1').replace("H/'prepared3.json'","H.with_name('jetty-surface-v001')/'prepared3.json'")
 if name=='prepare-runtime.py':t=t.replace('commands=[]; records=[]',"views.update(jetty_overview=dict(position=[10,212,10],target=[0,227,.5]),jetty_deck=dict(position=[.5,217,2.5],target=[0,226,.45]),jetty_shore=dict(position=[6,238,4],target=[0,232,.7]))\ncommands=[]; records=[]")
 if name=='select-build.py':t=t.replace('PACKAGED_JETTY_SURFACE_VISUALLY_REVIEWED','PACKAGED_RICKETY_JETTY_VISUALLY_REVIEWED').replace('JETTY_SURFACE_PRESERVATION_PASS','JETTY_SHAPE_PRESERVATION_PASS').replace('Weathered jetty surface','Half-length rickety jetty')
 (H/name).write_text(t)
with (R/'.gitattributes').open('a') as f:f.write('\n# AAA54 short rickety jetty source/evidence\nartifacts/islands/island_02/jetty-shape-v002/*.blend filter=lfs diff=lfs merge=lfs -text\nartifacts/islands/island_02/jetty-shape-v002/*.fbx filter=lfs diff=lfs merge=lfs -text\nartifacts/islands/island_02/jetty-shape-v002/*.npz filter=lfs diff=lfs merge=lfs -text\nartifacts/islands/island_02/jetty-shape-v002/*.gz filter=lfs diff=lfs merge=lfs -text\nartifacts/islands/island_02/jetty-shape-v002/*.rollback filter=lfs diff=lfs merge=lfs -text\ndocs/audits/new-island/2026-09-20-rickety-jetty/*.png filter=lfs diff=lfs merge=lfs -text\ndocs/audits/new-island/2026-09-20-rickety-jetty/*.zip filter=lfs diff=lfs merge=lfs -text\n')
print('AAA54 package/review helpers prepared')

"""Prepare evidence retention and a commit limited to this environment pass."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-readability-v001');C=R/'gates/mcp/aaa45-lagoon-volume-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa45-lagoon-volume-checkpoint')
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa44-lagoon-readability-checkpoint/checkpoint-commit.py').read_text().replace('lagoon-readability','lagoon-volume').replace('LagoonReadability_V1Trial','LagoonVolume_V1Trial').replace('LAGOON_READABILITY','LAGOON_VOLUME');ast.parse(t);(C/'checkpoint-commit.py').write_text(t)
t=(P/'retain-evidence.py').read_text().replace('2026-09-20-lagoon-readability','2026-09-20-lagoon-volume').replace('runtime-lagoon-readability-review-1','runtime-lagoon-volume-review-1').replace('PACKAGED_LAGOON_READABILITY_VISUALLY_REVIEWED','PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED').replace('new-island-lagoon-readability-1','new-island-lagoon-volume-1').replace('aaa44-','aaa45-').replace('AAA44_EVIDENCE_RETAINED','AAA45_EVIDENCE_RETAINED')
a=t.index('baseline=');b=t.index('rows=[]',a)
t=t[:a]+'''runtime=R/'gates/journey-package/runtime-lagoon-volume-review-1';assert read(runtime/'visual-review.json')['result']=='PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED'
viewed=[R/'gates/journey-package/runtime-lagoon-readability-review-1/lagoon_overhead.png']
pairs=[('original-overhead-1','lagoon_overhead'),('seabed-overhead-1','lagoon_overhead'),('seabed-oblique-1','interior_oblique'),('original-bowl-1','bowl_waterline'),('bounce-overhead-1','lagoon_overhead'),('bounce-bowl-1','bowl_waterline'),('bounce-oblique-1','interior_oblique'),('bounce-shelf-1','shelf_detail'),('original-shelf-1','shelf_detail'),('original-oblique-1','interior_oblique'),('perf-camera-1','interior_oblique'),('fresh-shelf-1','shelf_detail')]
viewed += [B/('aaa45-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/'aaa45-bounce-motion-1'/('native-'+n+'.png') for n in ('003','021','040')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
'''+t[b:]
t=t.replace("for p in (baseline,runtime)","for p in (runtime,)").replace(",excluded_from_comparison='frozen-entrance-1' in str(p)","")
ast.parse(t);(H/'retain-evidence.py').write_text(t)
t=(P/'record-package-review.py').read_text().replace('runtime-lagoon-readability-review-1','runtime-lagoon-volume-review-1').replace('PACKAGED_LAGOON_READABILITY_VISUALLY_REVIEWED','PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED').replace("('entrance_taxi','lagoon_overhead','shelf_detail','home_water')","('interior_oblique','bowl_waterline','shelf_detail','home_water')")
a=t.index('observations=[');b=t.index('],scope=',a)
t=t[:a]+"observations=['Shaded sand remains more readable in current packaged oblique/shelf views; direct shadow shape retained.','Waterline view retains calm teal water and original cliff/jetty/beach relationship.','The home view remains consistent; no whole-image equality claim.','Broad uniform floor regions remain; this modest underwater fill does not finish the lagoon.']"+t[b+1:]
ast.parse(t);(H/'record-package-review.py').write_text(t)
p=R/'.gitattributes';text=p.read_text();marker='\n# AAA45 underwater ambient fill evidence\n';assert marker not in text
text+=marker+'artifacts/islands/island_02/lagoon-volume-v001/*.gz filter=lfs diff=lfs merge=lfs -text\nartifacts/islands/island_02/lagoon-volume-v001/*.rollback filter=lfs diff=lfs merge=lfs -text\ndocs/audits/new-island/2026-09-20-lagoon-volume/*.png filter=lfs diff=lfs merge=lfs -text\ndocs/audits/new-island/2026-09-20-lagoon-volume/*.zip filter=lfs diff=lfs merge=lfs -text\n';p.write_text(text)
print('Prepared evidence and scoped checkpoint tools; no staging/commit yet')

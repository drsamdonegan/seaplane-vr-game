"""Prepare scoped evidence retention and commit verification; do not stage yet."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-volume-v001');C=R/'gates/mcp/aaa48-sky-composition-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa48-sky-composition-checkpoint')
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-commit.py').read_text().replace('lagoon-volume','sky-composition').replace('LagoonVolume_V1Trial','SkyComposition_V1Trial').replace('LAGOON_VOLUME','SKY_COMPOSITION');ast.parse(t);(C/'checkpoint-commit.py').write_text(t)
t=(P/'retain-evidence.py').read_text().replace('2026-09-20-lagoon-volume','2026-09-20-sky-composition').replace('runtime-lagoon-volume-review-1','runtime-sky-composition-review-1').replace('PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED','PACKAGED_SKY_COMPOSITION_VISUALLY_REVIEWED').replace('new-island-lagoon-volume-1','new-island-sky-composition-1').replace('aaa45-','aaa48-').replace('AAA45_EVIDENCE_RETAINED','AAA48_EVIDENCE_RETAINED')
a=t.index('viewed=');b=t.index('rows=[]',a)
t=t[:a]+'''pairs=[('original-beach-1','beach_to_water'),('original-bowl-1','bowl_waterline'),('original-home-sky-1','home_sky'),('candidate-beach-1','beach_to_water'),('candidate-bowl-1','bowl_waterline'),('candidate-home-sky-1','home_sky'),('candidate-whole-1','whole_island'),('sky-fresh-bowl-1','bowl_waterline')]
viewed=[B/('aaa48-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/'aaa48-sky-motion-1'/('native-'+n+'.png') for n in ('000','028','056','083')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
'''+t[b:]
ast.parse(t);(H/'retain-evidence.py').write_text(t)
p=R/'.gitattributes';t=p.read_text();marker='\n# AAA48 regional photographic sky and delivery evidence\n';assert marker not in t
t+=marker+'artifacts/islands/island_02/sky-composition-v001/** -text whitespace=cr-at-eol\ndocs/audits/new-island/2026-09-20-sky-composition/** -text whitespace=cr-at-eol\n'
for pattern in ('artifacts/islands/island_02/sky-composition-v001/*.gz','artifacts/islands/island_02/sky-composition-v001/*.rollback','artifacts/islands/island_02/sky-composition-v001/**/*.jpg','docs/audits/new-island/2026-09-20-sky-composition/*.png','docs/audits/new-island/2026-09-20-sky-composition/*.zip'):t+=pattern+' filter=lfs diff=lfs merge=lfs -text\n'
p.write_text(t)
print('Prepared scoped checkpoint and evidence retention; not staged')

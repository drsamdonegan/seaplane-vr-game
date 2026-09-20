"""Prepare narrow retention, with no unrelated staging."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('shoreline-form-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for logical,physical in [(R/'docs/audits/new-island/2026-09-20-canopy-surface',B/'audits/2026-09-20-canopy-surface'),(R/'gates/mcp/aaa52-canopy-finish-checkpoint',B/'controls/aaa52-canopy-finish-checkpoint')]:
 assert not logical.exists() and not physical.exists();physical.mkdir(parents=True);subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{logical}' -Target '{physical}' | Out-Null"],check=True)
t=(P/'retain-evidence.py').read_text().replace('AAA51','AAA52').replace('aaa51','aaa52').replace('shoreline-form','canopy-surface').replace('PACKAGED_SHORELINE_FORM','PACKAGED_CANOPY_SURFACE')
a=t.index('pairs=');b=t.index('rows=[]',a)
t=t[:a]+'''pairs=[('before-close-1','pilot_close'),('before-mid-1','pilot_mid'),('before-canopy-1','canopy_detail'),('before-bowl-1','bowl_waterline'),('before-unlit-1','pilot_close'),('candidate-close-1','pilot_close'),('candidate-mid-1','pilot_mid'),('candidate-canopy-1','canopy_detail'),('fresh-mid-1','pilot_mid')]
viewed=[B/('aaa52-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/('aaa52-'+run)/('native-'+n+'.png') for run in ('surface-motion-1','original-motion-1') for n in ('003','020','037')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
'''+t[b:]
ast.parse(t);(H/'retain-evidence.py').write_text(t)
t=(R/'gates/mcp/aaa51-shoreline-form-checkpoint/checkpoint-commit.py').read_text().replace('shoreline-form-v001','canopy-finish-v001').replace('2026-09-20-shoreline-form','2026-09-20-canopy-surface').replace('ShorelineForm_V1Trial','CanopyFinish_V1Trial').replace('SHORELINE_FORM','CANOPY_SURFACE');ast.parse(t)
(R/'gates/mcp/aaa52-canopy-finish-checkpoint/checkpoint-commit.py').write_text(t)
p=R/'.gitattributes';t=p.read_text();assert '# AAA52 ' not in t
t+='''
# AAA52 canopy surface and verified delivery evidence
artifacts/islands/island_02/canopy-finish-v001/** -text whitespace=cr-at-eol
artifacts/islands/island_02/canopy-finish-v001/*.gz filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/canopy-finish-v001/*.rollback filter=lfs diff=lfs merge=lfs -text
docs/audits/new-island/2026-09-20-canopy-surface/** -text whitespace=cr-at-eol
docs/audits/new-island/2026-09-20-canopy-surface/*.png filter=lfs diff=lfs merge=lfs -text
docs/audits/new-island/2026-09-20-canopy-surface/*.zip filter=lfs diff=lfs merge=lfs -text
''';p.write_text(t)
print('Prepared evidence and checkpoint helpers; nothing staged')

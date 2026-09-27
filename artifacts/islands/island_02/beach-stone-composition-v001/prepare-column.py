"""Prepare the revised home bank candidate; no native authoring or scene changes."""
from pathlib import Path
import json,shutil,ast
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-bank-outline-v001');N=H.with_name('home-bank-column-v001');D=Path('D:/SeaplaneVR-Authoring/new-island/sources/home-bank-column-v001')
assert not N.exists() and not D.exists()
D.mkdir(parents=True)
import subprocess
subprocess.run(['powershell','-NoProfile','-Command',"New-Item -ItemType Junction -Path '"+str(N.resolve()).replace("'","''")+"' -Target '"+str(D).replace("'","''")+"' | Out-Null"],check=True)
for name in ['proposal04.npz','proposal04.json','proposal04-outline.png','shape04.json']:
 shutil.copyfile(P/name,N/('shape.json' if name=='shape04.json' else name))
cfg=json.loads((N/'shape.json').read_text());cfg['revision']='H222';(N/'shape.json').write_text(json.dumps(cfg,indent=2))
for name in ['source.py','export01.py','native.py','native-batch.py','capture.py','blender-call.py','dressing.py','verify-native.py']:
 s=(P/name).read_text().replace('HomeBankOutline01','HomeBankColumn01').replace('HomeBankOutline_V1','HomeBankColumn_V1').replace('BANK_OUTLINE1_','BANK_COLUMN1_').replace('_aaa220_bank_outline','_aaa222_bank_column').replace('H220','H222').replace('aaa220','aaa222').replace('proposal03.npz','proposal04.npz')
 if name=='native.py':
  s=s.replace("expected=json.loads(gzip.decompress((P/'world-after.json.gz').read_bytes()))", "expected=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()))")
 (N/name).write_text(s);ast.parse(s)
shutil.copyfile(H/'views.json',N/'views.json')
print('Prepared H222 coherent-column candidate; source/native not authored.')

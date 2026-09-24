from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa40-beach-stones-package-2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=json.loads((C/'unrelated-before.json').read_text(encoding='utf-8-sig'))
for row in rows:
 p=R/row['path']
 if row['path'].startswith('unreal/SeaplaneVR/Build/Windows/FileOpenOrder/'):
  backup=C/'preserved'/row['path'];assert sha(backup)==row['sha256'];p.write_bytes(backup.read_bytes()) if sha(p)!=row['sha256'] else None
 assert sha(p)==row['sha256'],row['path']
(C/'unrelated-restored.json').write_text(json.dumps(dict(result='ALL_SEVEN_UNRELATED_FILES_EXACT',rows=rows),indent=2)+'\n')
print('Seven unrelated files match their prebuild hashes')

"""Restore transient dispatcher and record the exact saved source before cooking."""
from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=json.loads((H/'before.json').read_text());dispatcher='scripts/game/new_island_rock_patch_native.py';backup=H/'dispatcher.before.py'
assert sha(backup)==before['files'][dispatcher]
(R/dispatcher).write_bytes(backup.read_bytes());assert sha(R/dispatcher)==before['files'][dispatcher]
p=H/'native.py';s=p.read_text();assert 'OWNER=23612' in s;p.write_text(s.replace('OWNER=23612','OWNER=None'))
for name in ['config.json','author.py','export.py','native.py']:
 compile((H/name).read_text(),str(H/name),'exec') if name.endswith('.py') else None
for path,digest in before['files'].items():
 if path.endswith('.umap'):continue
 assert sha(R/path)==digest,path
(H/'prebuild.json').write_text(json.dumps(dict(result='SAVED_SCENE_READY_TO_PACKAGE',dispatcher_restored=True,owner=None,unrelated_exact=True,flight_tests=False),indent=2))
print('Dispatcher restored; source saved; unrelated files exact')

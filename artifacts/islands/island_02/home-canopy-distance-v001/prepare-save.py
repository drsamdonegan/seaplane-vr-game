from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=json.loads((H/'groups.json').read_text());proof={}
for g in rows:
    p='unreal/SeaplaneVR/Content/'+g['mesh'][6:].split('.')[0]+'.uasset'
    digest=sha(R/p);pointer=subprocess.check_output(['git','show','HEAD:'+p],cwd=R,text=True)
    assert 'oid sha256:'+digest in pointer,p
    proof[p]=digest
(H/'original-assets.json').write_text(json.dumps(proof,indent=2))
p=H/'prepare-authoring.py';p.write_text(p.read_text(encoding='utf-8').replace('atlas_columns=3','atlas_columns=4'),encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');a=text.index('helper bound to9240.');b=text.index('Full NI-AAA remains active',a)
text=text[:a]+'''helper bound to9240. All18native candidates prepared; near/middle render buffers exact.
All18preview groups selected, map not yet saved. Compiled distant, transition and
far-side comparisons now show a green wooded skyline; close/mid views retain detail.
Initial far shader failed: PreSkinnedPosition cannot feed the pixel stage directly.
Corrected with VertexInterpolator VS/PS pins; all18materials compile without errors.
No global culling variables changed. Each far crown has12triangles versus8116mid.
Temporary dispatcher installed; exact original is H204/dispatcher.before.py.
Current delivered map/package and both launchers remain H203 home-lagoon-beauty-4.
NEXT: INSPECT_SAVE, save72new assets and map, reopen and review persisted scenery,
close owner/restore dispatcher, package and review scenery; then scoped checkpoint.
No flight tests. Atlas2048x1024; six source-derived views per variant.
''' +text[b:];p.write_text(text,encoding='utf-8')
print('Original18asset hashes match committed LFS identities; checkpoint updated.')

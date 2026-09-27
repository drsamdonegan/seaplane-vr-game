from pathlib import Path
import hashlib,json,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-low-shore-v001')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
saved=json.loads((P/'saved-manifest.json').read_text());mp=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(mp)==saved['map_sha256']
for name in ['native-batch.py','capture.py','launch-editor.ps1','views.json','.gitattributes']:
 (H/name).write_bytes((P/name).read_bytes().replace(b'aaa218',b'aaa219').replace(b'HOME_LOW1_',b'BANK_PLANTS1_'))
p=R/'scripts/game/new_island_rock_patch_native.py';data=p.read_bytes();(H/'dispatcher-before.py').write_bytes(data)
s=data.decode().replace('\r\n','\n');needle='def main(N,mode,run_id):\n';assert s.count(needle)==1 and 'BANK_PLANTS1_' not in s
s=s.replace(needle,needle+"    if mode.startswith('BANK_PLANTS1_'):\n        spec=i.spec_from_file_location('_home_bank_plants',N.ROOT/'artifacts/islands/island_02/home-bank-plants-v001/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('BANK_PLANTS1_'),run_id)\n")
p.write_text(s)
(H/'before.json').write_text(json.dumps(dict(map_sha256=sha(mp),dispatcher_sha256=sha(H/'dispatcher-before.py'),parent='H218',parent_commit='a9efb7d23',other_task='Audio source changes are active and must be preserved. Do not restore their changing files to old hashes.'),indent=2))
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');ix=s.index('**AAA218 DELIVERED')
block='''**AAA219 ACTIVE — home-bank plant visibility.**
Previous goal turn PROGRESS: H218 delivered and committed a9efb7d23.
H219=artifacts/islands/island_02/home-bank-plants-v001 (D-backed).
NI-D15: both-island environment art, no flight tests. H218 remains saved/delivered.
Fresh saved-scene inspection finds the missing bank trees in three HomeArt_Canopy
HISM groups; placements are present and render-visible in editor. Runtime cause
is not yet established. Inspect native bounds/culling and runtime instance data
before modifying or adding plants. Upper-bank contour work remains in H218/NEXT-ART.
Concurrent audio task completed its editor build; preserve its code and state
preface. Native ownership is H219/editor-owner.json once launched. Serial MCP.
Temporary BANK_PLANTS1 dispatcher; dispatcher-before.py owns exact rollback.
Next: read-only native plant/bounds survey and held views. NI-AAA incomplete.

'''
p.write_text(s[:ix]+block+s[ix:],encoding='utf-8')
print('H219 prepared; current H218 map retained.')

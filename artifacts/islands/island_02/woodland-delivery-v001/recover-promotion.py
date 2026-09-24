"""Restore the exact pre-promotion files after the owned editor has closed."""
from pathlib import Path
import hashlib,json,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('camp-review-v001')
def sha(data):return hashlib.sha256(data).hexdigest()
m=json.loads((P/'production-manifest.json').read_text())
file=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
built=file.with_name('L_IslandJourney_V1_BuiltData.uasset')
assert not built.exists()
backup=(H/'JourneyBeforeUnderstorey.umap.rollback').read_bytes()
assert sha(backup)==m['map_sha256']
old=subprocess.run(['git','cat-file','--filters','HEAD:'+built.relative_to(R).as_posix()],cwd=R,capture_output=True,check=True).stdout
assert sha(old)==m['built_data_sha256']
failed=H/'SaveAsRejected.umap.rollback';assert not failed.exists()
failed.write_bytes(file.read_bytes())
file.write_bytes(backup);built.write_bytes(old)
assert sha(file.read_bytes())==m['map_sha256'] and sha(built.read_bytes())==m['built_data_sha256']
(H/'promotion-recovery.json').write_text(json.dumps(dict(result='EXACT_MAP_AND_BUILTDATA_RESTORED',map_sha256=sha(backup),built_data_sha256=sha(old),rejected_map_sha256=sha(failed.read_bytes()),reason='Save-as of a study deleted the destination BuiltData asset. Retain rejected map as evidence; integrate batches in-place instead.'),indent=2))
print('Exact accepted map and BuiltData restored')

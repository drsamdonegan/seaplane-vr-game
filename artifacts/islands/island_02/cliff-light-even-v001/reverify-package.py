"""Final affected-source and archive identity after read-only native game review.
The build finalizer already verified all source/cook/stage bytes. Do not repeat its
15GB source scan after a runtime that writes exclusively to a separate user directory.
"""
from pathlib import Path
import json,hashlib,sys
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=R/'gates/journey-package/build-home-island-refresh-2/package.json';package=read(p);assert package['result']=='PASS'
saved=read(H/'production-manifest.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
for name,digest in saved['packages'].items():assert sha(R/name)==digest
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
for row in [package['snapshot'],package['build_process'],package['cook_response'],package['staged_inventory']]+package['logs']:assert sha(Path(row['path']))==row['sha256']
receipt=dict(result='FINAL_ARCHIVE_AND_AFFECTED_SOURCE_VERIFIED',package_sha256=sha(p),archive=package['archive'],archive_files=len(package['package_files']),new_material_packages=len(saved['packages']),scope='Build finalizer verified full source/cook/stage inventory. Final check rehashes complete archive and affected map/material assets after runtime; no redundant full source scan.')
(H/'package-reverified.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))

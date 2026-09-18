"""Refresh protected inputs before this versioned beach edit."""
from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa11-beach-profile-source-1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=json.loads((R/'gates/mcp/aaa10-beach-polish-source-1/protected-before.json').read_text());rows=[]
for row in old['rows']:rows.append(dict(row,sha256=sha(R/row['path'])))
parent=json.loads((H.with_name('beach-polish-v001')/'saved-manifest.json').read_text())
for path,digest in parent['new_packages'].items():
 p=R/'unreal/SeaplaneVR/Content'/path;assert sha(p)==digest;rows.append(dict(path=p.relative_to(R).as_posix(),sha256=digest,category='parent_assets_exact'))
for path in ['artifacts/islands/island_02/beach-polish-v001/DriftwoodCove_BeachPolish.blend','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']:
 assert path not in [r['path'] for r in rows];rows.append(dict(path=path,sha256=sha(R/path),category='parent_source_exact' if path.endswith('.blend') else 'map_until_delivery'))
assert len(rows)==274
record=dict(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_goal_turn='PROGRESS',rows=rows)
path=C/'protected-before.json';assert not path.exists();path.write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(dict(result='BEACH_PROFILE2_PROTECTED_INPUTS_PINNED',rows=len(rows),parent=record['parent'])))

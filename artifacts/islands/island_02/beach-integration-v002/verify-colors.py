"""Compare all imported render vertex colors against the authored mask."""
from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa125-color-dump-1')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
r=json.loads((B/'result.json').read_text());assert r['result']=='SHORELINE_FORM1_RENDER_COLORS_DUMPED'
for f in r['files'].values():assert sha(Path(f['path']))==f['sha256']
p=np.fromfile(B/'positions.bin',np.float32).reshape(-1,3);c=np.fromfile(B/'colors.bin',np.float32).reshape(-1,4);v=np.load(H.with_name('beach-grading-v002')/'native-expectations.npz')['vertices_cm'];s=np.load(H.with_name('beach-grading-v002')/'expected-colors.npz')['vertex_rgba'];dist,idx=cKDTree(v).query(p);errors=np.max(np.abs(c-s[idx]),axis=0);assert dist.max()==0 and errors[0]<1/255+1e-7 and np.all(errors[1:]==0)
proof=dict(result='SHORELINE_FORM1_RENDER_COLORS_PASS',vertices=len(p),maximum_position_error_cm=float(dist.max()),maximum_rgba_error=errors.tolist(),red_tolerance=1/255+1e-7,green_blue_alpha_exact=True,source_colors_sha256=sha(H.with_name('beach-grading-v002')/'expected-colors.npz'),scope='All RenderData LOD0 vertices, nearest authored vertex at exactly the same position; RED agrees within 8-bit packing, GBA stays white. Endpoint continuity and pixels reviewed separately.')
(H/'color-fidelity.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof))

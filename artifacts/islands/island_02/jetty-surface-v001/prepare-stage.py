"""Pin delivered AAA52 before investigating destination jetty/camp surface detail."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('canopy-finish-v001');C=R/'gates/mcp/aaa53-jetty-surface-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa52-canopy-finish-checkpoint/checkpoint-head-verified.json')['head']
base=read(P/'baseline.json');base.update(parent=head,previous_turn='AAA52 CanopySurface01 saved/reopened/packaged: PROGRESS',saved=read(P/'saved-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors'],source_cycles=0,native_cycles=0)
rows=read(P/'protected-before.json')
for path,digest in base['saved']['new_packages'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+path,sha256=digest,category='exact'))
assert len(rows)==254 and len(base['external_files'])==31
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==base['saved']['map_sha256']
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not (H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
t=(R/'gates/mcp/aaa52-canopy-finish-native-1/launch.ps1').read_text().replace('aaa52-canopy-finish-native-1',C.name).replace('scratch/aaa52','scratch/aaa53').replace(base['saved']['prior_map_sha256'],'UNUSED').replace('279a776acd196037a6d92dd8814b575a1d0f103f',head);(C/'launch.ps1').write_text(t)
print('Pinned254protected/31external;AAA52 PROGRESS')

from pathlib import Path
import json,subprocess,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-integration-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
assert not (H/'baseline.json').exists();b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous_turn']='PROGRESS: AAA73 added and fresh-verified sparse beach detail in the integrated working map.';b['unrelated']={p:sha(R/p) for p in subprocess.check_output(['git','diff','--name-only'],cwd=R,text=True).splitlines()};write(H/'baseline.json',b)
pins=read(P/'protected-before.json');study=read(P/'study-manifest.json');pins.append(dict(path='unreal/SeaplaneVR/Content/'+study['map'][6:]+'.umap',sha256=study['map_sha256']));pins.extend(read(P/'retained-source-dependencies.json'));write(H/'protected-before.json',pins)
for name in ['motion.py','capture-motion.py','perf.py']:shutil.copy2(P/name,H/name)
p=H/'capture-motion.py';p.write_text(p.read_text().replace('BEACH_INTEGRATION1_','LEAF_SILHOUETTE1_'),encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();needle="    if mode.startswith('BEACH_INTEGRATION1_'):";assert s.count(needle)==1;p.write_text(s.replace(needle,"    if mode.startswith('LEAF_SILHOUETTE1_'):\n        sub='leaf-silhouette-v001';mode=mode.removeprefix('LEAF_SILHOUETTE1_')\n    elif mode.startswith('BEACH_INTEGRATION1_'):"),encoding='utf-8')
g=R/'gates/mcp/aaa74-leaf-silhouette-native-1';g.mkdir();s=(R/'gates/mcp/aaa73-beach-integration-native-1/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa73-beach-integration-native-1','aaa74-leaf-silhouette-native-1').replace('scratch/aaa73','scratch/aaa74').replace('8802bfadfafcf8502294c346151b813e3e134f2a',b['parent']);(g/'launch.ps1').write_text(s,encoding='utf-8')

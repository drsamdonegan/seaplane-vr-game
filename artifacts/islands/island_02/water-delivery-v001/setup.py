from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-band-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=json.loads((P/'baseline.json').read_text());b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA57 saved unassigned Exterior04Live prototype; continuation is fresh validation, not a new art revision')
assert b['parent']=='9c07eb2f93ffed29b3b0fc625667d941f636c4dd'
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
(H/'baseline.json').write_text(json.dumps(b,indent=2));(H/'world-baseline.json.gz').write_bytes((P/'world-baseline.json.gz').read_bytes());(H/'protected-before.json').write_bytes((P/'protected-before.json').read_bytes())
for name in ('motion.py','motion-configs.json'):(H/name).write_bytes((P/name).read_bytes())
src=(R/'gates/mcp/aaa57-water-band-native-2/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa57-water-band-native-2','aaa58-water-delivery-native-1').replace('scratch/aaa57','scratch/aaa58').replace('5ca179552984cebcafc90b1bf2423086cf00a52a',b['parent'])
(R/'gates/mcp/aaa58-water-delivery-native-1/launch.ps1').write_text(src)
perf=(H.with_name('camp-finish-v001')/'perf.py').read_text().replace("phases=[False,True,False,True]","phases=['Original','Exterior04Live','Original','Exterior04Live']").replace('single canvas material binding on the camp tent','sea material binding with exterior reflections').replace('Camp timing','Water timing').replace('CAMP_FINISH1','WATER_DELIVERY1')
(H/'perf.py').write_text(perf)
print('Pinned baseline and serial fresh-owner launcher prepared')

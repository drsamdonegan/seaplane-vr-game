from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-exit-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA59 controls exclude individual shader paths; next combined surface isolation')
assert b['parent']=='1f86a9e9b86450765e3790d770f6e12d0cf3865a'
pins=read(P/'protected-before.json')
for p,d in read(P/'controls-verified.json')['packages'].items():pins.append(dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d,category='AAA59 saved diagnostic'))
for row in pins+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for name,data in [('baseline.json',b),('protected-before.json',pins)]:
 assert not (H/name).exists();(H/name).write_text(json.dumps(data,indent=2))
(H/'world-baseline.json.gz').write_bytes((P/'world-baseline.json.gz').read_bytes())
for name in ('motion.py','motion-configs.json','capture-motion.py','capture-pairs.py','native-pilot.py','verify-preservation.py'):
 t=(P/name).read_text(encoding='utf-8-sig').replace('WATER_EXIT1_','WATER_EXIT2_').replace('_island02_water_exit1','_island02_water_exit2').replace('WaterExit_V1Trial','WaterExit_V2Trial').replace('aaa59','aaa60');(H/name).write_text(t,encoding='utf-8')
t=(R/'gates/mcp/aaa59-water-exit-native-1/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa59','aaa60').replace('38c18a43960cf99d32a7e222206c802fbaaf0a24',b['parent']);(R/'gates/mcp/aaa60-water-exit-native-1/launch.ps1').write_text(t,encoding='utf-8')
print(json.dumps(dict(protected=len(pins),external=len(b['external_files']),parent=b['parent'])))

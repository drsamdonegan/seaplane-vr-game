from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;P=H.with_name('bed-apron-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA61 actual apron and grazing-water trial; remaining sharp mouth transition in motion')
assert b['parent']=='2a62ddff8c41bc050176375108e8fbc26674bf48';pins=read(P/'protected-before.json')
for p,d in read(P/'assets-verified-17552.json')['packages'].items():pins.append(dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d,category='AAA61 saved trial'))
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],str(p)
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for name,data in [('baseline.json',b),('protected-before.json',pins)]:
 assert not (H/name).exists();(H/name).write_text(json.dumps(data,indent=2))
for name in ['world-baseline.json.gz','source-manifest.json','native-fidelity.json','motion.py','capture-motion.py','motion-configs.json','water-manifest.json']:
 assert not (H/name).exists()
 if name.endswith('.py'):(H/name).write_text((P/name).read_text().replace('BED_APRON1','WATER_MOUTH1'))
 else:(H/name).write_bytes((P/name).read_bytes())
pilot=(P/'native-pilot.py').read_text().replace("KEY='_island02_bed_apron1'","KEY='_island02_water_mouth1'").replace("aaa61-bed-apron-native-*","aaa62-water-mouth-native-*")
pilot=pilot.replace("source=json.loads((H/'source-manifest.json').read_text())","source=json.loads((H/'source-manifest.json').read_text())")
pilot=pilot.replace("if mode=='IMPORT':","if mode=='CONTROL':\n    r.update(runpy.run_path(str(H/'controls.py'))['prepare'](N,s,out));verify()\n   elif mode=='IMPORT':")
pilot=pilot.replace("dict(exit=dict(position=", "dict(mouth=dict(position=[0,70,2.6],target=[0,-180,10]),exit=dict(position=")
pilot=pilot.replace("for f in (content/'SeaplaneVR/Islands/Island02/BedApron_V1Trial').glob('*.uasset')", "for f in (content/'SeaplaneVR/Islands/Island02/WaterMouth_V1Trial').glob('*.uasset')")
(H/'native-pilot.py').write_text(pilot)
print(dict(parent=b['parent'],protected=len(pins),external=len(b['external_files'])))

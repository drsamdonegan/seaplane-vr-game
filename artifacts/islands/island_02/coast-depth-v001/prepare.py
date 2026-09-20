from pathlib import Path
import json,shutil,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coast-optics-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
for name in ['source-manifest.json','native-fidelity.json','world-baseline.json.gz']:shutil.copy2(P/name,H/name)
b=read(P/'baseline.json');b['parent']='a37df97eba35db4e3f201495aa46fa21a53e85e3';b['previous_turn']='PROGRESS: AAA68 isolated constant raw depth control; all trials unassigned, production restored.';write(H/'baseline.json',b)
pins=read(P/'protected-before.json')
pins.extend(dict(path='unreal/SeaplaneVR/Content/'+k,sha256=v,category='aaa68-diagnostic') for k,v in read(P/'assets-verified-13588.json')['packages'].items());write(H/'protected-before.json',pins)
s=(P/'native-pilot.py').read_text(encoding='utf-8').replace('_island02_coast_optics1','_island02_coast_depth1').replace('aaa68-coast-optics-native-','aaa69-coast-depth-native-').replace('CoastOptics_V1Trial','CoastDepth_V1Trial')
start=s.index("            elif mode=='PREPARE_DIAGNOSTICS'");end=s.index("            elif mode in ('SSR_OFF'",start)
s=s[:start]+"            elif mode=='PREPARE_COMPONENTS':r.update(runpy.run_path(str(H/'water.py'))['components'](N,s,out))\n"+s[end:]
s=s.replace("r['selected']=s['selected']","r['selected_geometry']=s['selected'];r['selected_water']=U.find_object(None,s['water']).get_material(0).get_path_name()")
(H/'native-pilot.py').write_text(s,encoding='utf-8')
old=read(P/'water-manifest.json')['candidates'];write(H/'water-manifest.json',dict(candidates={k:old[k] for k in ['RayCoast02','ConstantDepth']}))
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');index=s.index('**AAA68 —');s=s[:index]+'''**AAA69 in progress — isolate vertical depth versus viewing-ray length.**
Previous goal turn a37df97e was PROGRESS. No authoring owner at initial inventory.
Use coast-depth-v001 with guarded aaa69-coast-depth-native owners. Two independent
depth component controls from the retained ConstantDepth result; production staysAAA66.

'''+s[index:];p.write_text(s,encoding='utf-8')

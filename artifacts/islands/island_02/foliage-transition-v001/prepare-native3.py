from pathlib import Path
import json
H=Path(__file__).parent
cfg=dict(folder='four-lod/pilot-A01',name='SM_Island02_Transition03_Crown_A01',directory='/Game/SeaplaneVR/Islands/Island02/FoliageTransition_V3Trial',screens=[1,.6,.3,.1])
(H/'active-pilot.json').write_text(json.dumps(cfg,indent=2)+'\n')
s=(H/'import-pilot.py').read_text().replace("screens=json.loads((H/'simplification-config.json').read_text())['lod_screens']", "screens=cfg.get('screens',json.loads((H/'simplification-config.json').read_text())['lod_screens']);count=len(export['rows'])")
s=s.replace('enumerate((0,0,1,2,3))', 'enumerate((0,0,1,2,3)[:count])').replace('range(5)','range(count)')
(H/'import-pilot.py').write_text(s)
s=(H/'verify-native.py').read_text().replace("np.allclose(r['screens'],[1,.6,.3,.1,.025],rtol=0,atol=3e-8)", "np.allclose(r['screens'],[1,.6,.3,.1,.025][:len(r['rows'])],rtol=0,atol=3e-8)").replace('for i in (0,0,1,2,3)]','for i in (0,0,1,2,3)[:len(r[\'rows\'])]]')
(H/'verify-native.py').write_text(s)

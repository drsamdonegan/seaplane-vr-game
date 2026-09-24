from pathlib import Path
import json
H=Path(__file__).parent
materials=json.loads((H/'materials.json').read_text());src=next(k for k in materials if 'MI_ShoreFinish03_Pattern03' in k);g=materials[src]['graph'];node=next(x for x in g['nodes'] if x['node'].endswith(':MaterialExpressionCustom_25'))
before=node['properties']['code'];needle='smoothstep(.62,.88,N.z)*';assert before.count(needle)==1
cfg=dict(name='SlopeTest01',purpose='Diagnostic: remove only the submerged sediment slope gate to isolate its contribution to the narrow shelf line. Not a retained production choice.',materials={src:dict(patches=[dict(node='MaterialExpressionCustom_25',property='code',before=before,after=before.replace(needle,''))])})
(H/'config.json').write_text(json.dumps(cfg,indent=2));(H/'SlopeTest01-config.json').write_text(json.dumps(cfg,indent=2));(H/'prepare.py').write_bytes((H.with_name('shore-integration-v001')/'prepare.py').read_bytes());print('One copied sand-material slope control prepared')

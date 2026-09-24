from pathlib import Path
import json
H=Path(__file__).parent
original=json.loads((H/'materials.json').read_text())
field=json.loads((H/'config.json').read_text())['field']
structure=next(n['properties']['code'].split('float d=')[0] for n in next(iter(original.values()))['graph']['nodes'] if n['properties'].get('description')=='Irregular submerged mineral beds')
cfg=dict(name='Pattern02',purpose='Coherent fine-sand pockets with the existing mineral irradiance, without exposing legacy green fine-sand absorption.',weight_code=structure+field+'return rockWeight;',materials={})
for src,row in original.items():
 contact='BeachContact' in src
 ids=(373,383,386) if contact else (0,18,20)
 nodes={n['node'].split(':')[-1]:n for n in row['graph']['nodes']}
 changes=[]
 for index in ids:
  name='MaterialExpressionCustom_'+str(index);n=nodes[name];before=n['properties']['code']
  if index==ids[0]:after=before.replace('patch)*wet*0.55,','patch)*wet*0.55*W,');inputs=[dict(name='W',source='weight',output='')]
  elif index==ids[1]:after='return lerp(Fine*float3(1.16,1.065,.89),C,W)*.38*exp(-max(-P.z,0)/float3(280,850,1250));';inputs=[dict(name='Fine',source='MaterialExpressionTextureSampleParameter2D_0',output='RGB'),dict(name='W',source='weight',output='')]
  else:after='float weight=M*W; if(weight<=0) return A; return normalize(lerp(A,B,weight));';inputs=[dict(name='W',source='weight',output='')]
  assert before!=after
  changes.append(dict(node=name,before=before,after=after,inputs=inputs))
 cfg['materials'][src]=dict(parent=row['parent'],signature=row['signature'],position='MaterialExpressionWorldPosition_'+('30' if contact else '3'),nodes=changes)
(H/'config2.json').write_text(json.dumps(cfg,indent=2)+'\n')

from pathlib import Path
import json
H=Path(__file__).parent
a=json.loads((H/'inspection.json').read_text());b=json.loads((H/'candidate.json').read_text())
old=a['graph'];new=json.loads(json.dumps(b['graph']).replace(b['parent'],old['material']))
assert old['settings']==new['settings'] and old['outputs']==new['outputs']
nodes={n['node']:n for n in new['nodes']};changes=[]
for node in old['nodes']:
 other=nodes.pop(node['node'])
 if node==other:continue
 assert node['node'].endswith(':MaterialExpressionTextureSample_0')
 assert node['class']==other['class'] and node['properties']==other['properties']
 assert node['output_names']==other['output_names']
 assert node['input_nodes_in_native_order'][0]==other['input_nodes_in_native_order'][0]
 changes.append(dict(before=node,after=other))
assert len(changes)==1 and len(nodes)==2
for n in nodes.values():assert n['class']=='MaterialExpressionCustom' and 'd.x-=round(d.x)' in n['properties']['code']
receipt=dict(result='SKY_MATERIAL_SCOPE_PASS',unchanged_original_nodes=len(old['nodes'])-1,changed_original_nodes=changes,new_derivative_nodes=list(nodes.values()),material_settings_and_outputs_exact=True,recorded_mip_mode=b['mip_mode_after'],limitations='graph_proof is a recorded graph subset; native helper separately sets and reads mip_value_mode and material recompilation succeeds. No exhaustive engine serializer equivalence claim.')
(H/'material-scope-proof.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt['result'])

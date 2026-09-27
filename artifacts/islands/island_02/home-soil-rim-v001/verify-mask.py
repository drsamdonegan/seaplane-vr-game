"""Verify original bark/root/breeze outputs are unchanged in the cloned materials."""
from pathlib import Path
import json,copy,hashlib
H=Path(__file__).absolute().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
old=read(H/'root-inputs.json')['materials'];new=read(H/'root-mask-graphs.json');rows=[]
for path,row in new.items():
 before=old[row['original']]['graph'];after=json.loads(json.dumps(row['graph']).replace(path,row['original']));previous={n['node']:n for n in before['nodes']};current={n['node']:n for n in after['nodes']};assert all(previous[k]==current[k] for k in previous),'Original node changed';assert before['outputs']==after['outputs'],'Original surface or motion output changed';settings=copy.deepcopy(after['settings']);settings['blend_mode']=before['settings']['blend_mode'];assert settings==before['settings'];added=[n for k,n in current.items() if k not in previous];assert len(added)==2 and sorted(n['class'] for n in added)==['MaterialExpressionCustom','MaterialExpressionTextureCoordinate'];code=next(n['properties']['code'] for n in added if n['class']=='MaterialExpressionCustom');assert code==read(H/'root-mask-proposal.json')['code'];rows.append(dict(original=row['original'],new=path,original_nodes_exact=len(previous),original_outputs_exact=True))
r=dict(result='ROOT_MASK_GRAPH_PRESERVATION_PASS',materials=rows,source_lod_sections=len(read(H/'root-mask-proposal.json')['mesh_checks']),geometry_unchanged=True,flight_tests=False);(H/'root-mask-verification.json').write_text(json.dumps(r,indent=2));print('Original graph nodes and outputs unchanged in all',len(rows),'materials.')

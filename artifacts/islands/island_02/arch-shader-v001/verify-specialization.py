"""Check saved graph rewrites and conservative all-LOD specialization bounds."""
from pathlib import Path
import json
H=Path(__file__).parent;Q=H.with_name('arch-continuity-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
q=read(H/'candidate.json');old=read(Q/'candidate.json');a=json.loads(json.dumps(old['graph']).replace(old['parent'],q['parent']));b=q['graph'];new={n['node']:n for n in b['nodes']};repl={x['node']:(x['replacement'],x['output']) for x in q['changes']}
def resolve(node,out):
 seen=set()
 while node in repl:
  assert node not in seen;seen.add(node);node,out=repl[node]
 return node,out
changed_edges=0
for n in a['nodes']:
 m=new[n['node']]
 for key in ('class','properties','input_pin_names','output_names'):assert n[key]==m[key]
 assert len(n['input_source_outputs'])==len(m['input_source_outputs'])
 for j,(e,f) in enumerate(zip(n['input_source_outputs'],m['input_source_outputs'])):
  node,out=resolve(e['node'],e['output']);assert (node,out)==(f['node'],f['output']);assert m['input_nodes_in_native_order'][j]==node;changed_edges+=int((node,out)!=(e['node'],e['output']))
assert a['settings']==b['settings'] and a['outputs']==b['outputs']
p=read(H/'domain-inspection.json');t=p['transform'];assert t[:3]==[234000,312000,0] and abs(t[3])+abs(t[4])==0 and t[7:]==[1,1,1]
s=t[5];w=t[6];c=1-2*s*s;r=2*s*w;matrix=((.8*c-.6*r,-.8*r-.6*c),(.6*c+.8*r,-.6*r+.8*c));bounds=[]
for row in p['sections']:
 lo,hi=row['min_cm'],row['max_cm'];corners=[(x,y) for x in (lo[0],hi[0]) for y in (lo[1],hi[1])];yy=[matrix[1][0]*x+matrix[1][1]*y for x,y in corners];bounds.append(dict(lod=row['lod'],section=row['section'],max_shader_y_cm=max(yy),max_world_z_cm=hi[2]));assert max(yy)<17700 and hi[2]<-18
zmax=max(x['max_world_z_cm'] for x in bounds);ymax=max(x['max_shader_y_cm'] for x in bounds)
r=dict(result='SPECIALIZATION_DOMAIN_AND_GRAPH_PASS',before_nodes=len(a['nodes']),after_nodes=len(b['nodes']),changed_edges=changed_edges,old_node_code_and_properties_exact=True,material_outputs_settings_exact=True,bounds=bounds,wet_edge_minimum_ratio=(55-8-zmax)/65,beach_nearest_normalized_y_distance=(232-ymax*.01)/55,caustic_rise_cm=p['rise_cm'],rules={str(x['node'].split('_')[-1]):dict(kind=x['rule'],value=x['value']) for x in q['changes']},scope='Unchanged transform, all triangle positions bounded at all3LODs, no WPO. Ten replacements have exact saturated/bypass formulas over this spatial domain; original node code/properties and all non-replaced graph edges exact. Not proof of pixel identity, compiler arithmetic, VR, or suitability on other geometry.')
assert r['wet_edge_minimum_ratio']>1 and r['beach_nearest_normalized_y_distance']>1 and zmax<min(p['rise_cm'])
assert r==read(H/'specialization-proof.json')
print(json.dumps(dict(result=r['result'],changed_edges=changed_edges)))

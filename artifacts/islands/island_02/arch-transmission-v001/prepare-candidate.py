"""One localized coherent volume-depth candidate, after opacity/volume isolation."""
from pathlib import Path
import json
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
q=read(H.with_name('water-normal-diagnosis-v001')/'WaterFacet01.json')
codes={n['node'].split(':')[-1]:n['properties']['code'] for n in q['graph']['nodes'] if 'code' in n['properties']}
weight='(1-smoothstep(4500,6500,abs(local.x)))*smoothstep(-2000,0,local.y)*(1-smoothstep(15500,18500,local.y))'
c33=codes['MaterialExpressionCustom_33'];assert c33.count('float mask=regionalWeight*entrance;')==1
c33=c33.replace('float mask=regionalWeight*entrance;', 'float mask=smoothstep(0,.12,edge)*'+weight+';')
c33=c33.replace('float path=(lo+hi)*.5;', 'float path=(lo+hi)*.5;\n// Preserve foreground contact in the first eighty centimetres.\npath=lerp(min(path,Old.y),path,smoothstep(20,80,Old.x));')
c24=codes['MaterialExpressionCustom_24'];needle='float inside=';assert c24.count(needle)==1
c24=c24.replace(needle,'// Use the same refracted depth as colour/scattering inside the entrance.\nD=lerp(D,Measured,'+weight+');\nfloat inside=')
cases=read(H/'cases.json');assert 'CoherentVolume01' not in cases
cases['CoherentVolume01']=dict(changes={'MaterialExpressionCustom_33':c33,'MaterialExpressionCustom_24':c24},
 new_inputs=[dict(target='MaterialExpressionCustom_24',pin='Measured',source='MaterialExpressionCustom_33',output='')],
 scope='Unqualified candidate: a locally continuous measured Snell path feeds volume colour/scattering/contact weighting. Custom33 uses a world-space entrance mask instead of depth-dependent partial fallback; Custom24 gains one Measured input. Opacity/refraction/normals/reflection/terrain remain exact; preserve original outputs outside the mask. Must inspect native images; not production acceptance.')
(H/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
p=H/'native-pilot.py';t=p.read_text();needle='    sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,\'Only named diagnostic custom expressions change\')';assert t.count(needle)==1
replacement='''    for link in cases[name].get('new_inputs',[]):
     target=nodes[link['target']];source=nodes[link['source']];inputs=list(target.get_editor_property('inputs'));entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(link['pin']));inputs.append(entry);target.set_editor_property('inputs',inputs)
     assert E.connect_material_expressions(source,link['output'],target,link['pin'])
     row=next(row for row in expected['nodes'] if row['node']==target.get_path_name());row['input_pin_names'].append(link['pin']);row['input_nodes_in_native_order'].append(source.get_path_name());row['input_source_outputs'].append(dict(node=source.get_path_name(),output=link['output'],status='NATIVE_HELPER_RETURN'))
    sig,graph=W.graph_proof(N,mat);V.C.equal(graph,expected,'Only named custom expressions and declared inputs change')'''
t=t.replace(needle,replacement).replace("scope=cases[name]['scope'])","scope=cases[name]['scope'],new_inputs=cases[name].get('new_inputs',[]))")
p.write_text(t)
t=(H/'capture.py').read_text().replace('aaa172-transmission','aaa172-coherent')
t=t.replace("['OpaqueLocal01','NoVolumeLocal01']","['CoherentVolume01']").replace("['Original','OpaqueLocal01','NoVolumeLocal01']","['Original','CoherentVolume01']")
t=t.replace("'comparisons.json'","'candidate-comparisons.json'").replace("'close.json'","'candidate-close.json'").replace("variant+'-'+view+'.png'","'candidate-'+variant+'-'+view+'.png'").replace('NINE_SETTLED_TRANSMISSION_DIAGNOSTIC_COMPARISONS','SIX_SETTLED_COHERENT_VOLUME_COMPARISONS')
(H/'capture-candidate.py').write_text(t)
print('CoherentVolume01 candidate prepared for native inspection; original opacities intact.')

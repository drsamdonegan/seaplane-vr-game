"""Prepare a connected adaptive refinement of the V3 relief on canonical c26."""
from pathlib import Path
import json,shutil,ast
H=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OLD=H.with_name('cliff-relief-v003')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('config.json','field.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text())
q['adaptive']=dict(edge_error_m=0.02,max_rounds=3,minimum_edge_m=0.045,maximum_added_vertices_per_mesh=80000,sample_fractions=[0.25,0.5,0.75])
q['intent']='Keep V3 ledge depth and 42-degree crease policy, while conformingly splitting under-resolved inner edges. Original vertices, all cap perimeters, non-inner terrain and approved plants remain fixed. New vertices sample the same continuous relief; material UVs interpolate within their original triangles. Judge native reference fidelity before retention.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV3_','CliffReliefV5_').replace('CliffRelief_V3','CliffRelief_V5').replace('_island02_cliff_relief_v3','_island02_cliff_relief_v5')
    if name=='candidate-native.py':
        old="assert counts==original_counts and sum(counts.values())==row['triangles']"
        new="expected_counts={str(j):row['section_triangles'][str(i)] for j,i in enumerate(i for i in range(len(row['material_slots'])) if row['section_triangles'].get(str(i),0)>0)}\n        assert counts==expected_counts and sum(counts.values())==row['triangles']"
        assert old in s;s=s.replace(old,new)
    p.write_text(s)
    if p.suffix=='.py':ast.parse(s)
for new,old in [('aaa03-cliff-relief-source-4','aaa03-cliff-relief-source-3'),('aaa03-cliff-relief-native-5','aaa03-cliff-relief-native-4')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):
        s=(prior/name).read_text().replace(old,new).replace("previousGoalTurn='7ed42190'","previousGoalTurn='2cf14a0b'")
        (dest/name).write_text(s)
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-4'
for name in ('inspect-input.json','open-input.json'):
    shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-3'/name,control/name)
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-4/capture-ready.py',ROOT/'gates/mcp/aaa03-cliff-relief-native-5/capture-ready.py')
print('V5 source/native controllers prepared.')

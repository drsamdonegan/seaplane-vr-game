"""Prepare a controlled V3 geometry / smooth revised interior comparison."""
from pathlib import Path
import json,shutil,ast
H=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OLD=H.with_name('cliff-relief-v003')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text());q['crease_angle_degrees']=180
q['intent']='Isolate normal interpolation on exactly V3 positions, topology and UVs. Clear revised interior creases; retain all cap and unchanged terrain flags. Native matched close review must distinguish geometry serration from split-normal shading. This is not permission to accept a melted or rounded wall.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'author.py';s=p.read_text().replace("assert closed and volume>0 and area>1e-10", """assert closed and volume>0 and area>1e-10
            control=np.load(H.with_name('cliff-relief-v003')/(name+'.npz'))
            assert np.array_equal(n,control['blender_vertices_m']) and np.array_equal(actual,control['triangles'])
            assert np.array_equal(roles,control['roles'])""")
s=s.replace("arch_and_shore_exact=True,retained=False", "arch_and_shore_exact=True,v3_geometry_and_roles_bit_exact=True,retained=False")
ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV3_','CliffReliefV4_').replace('CliffRelief_V3','CliffRelief_V4').replace('_island02_cliff_relief_v3','_island02_cliff_relief_v4');p.write_text(s)
for new,old in [('aaa03-cliff-relief-source-3','aaa03-cliff-relief-source-2'),('aaa03-cliff-relief-native-4','aaa03-cliff-relief-native-3')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):
        (dest/name).write_text((prior/name).read_text().replace(old,new))
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-3'
for name in ('inspect-input.json','open-input.json'):
    shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-2'/name,control/name)
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-3/capture-ready.py',ROOT/'gates/mcp/aaa03-cliff-relief-native-4/capture-ready.py')
print('V4 controlled normal comparison prepared.')

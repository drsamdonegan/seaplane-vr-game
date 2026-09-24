"""Add fractured planar spalls to the connected V7 strata; no detached cladding."""
from pathlib import Path
import json,shutil,ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v007')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','evaluator.py','refine.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py','strata-field.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text());q['fracture_spalls']=dict(seed=187,count=180,u_range_m=[-35,40],z_range_m=[4,46],half_width_m=[.65,3.2],half_height_m=[.35,1.6],depth_m=[.15,.95],front_tilt_u=.18,front_tilt_z=.25,edge_slope=2.3,side_count=6,normal_jitter=.18,plane_distance=[.78,1.15])
q['intent']='V7 removed masonry but left smooth continuous shelves. Keep connected strata and selectively clip them with finite irregular convex fracture wedges. Planar cut faces interrupt ledges across multiple beds; untouched rock connects patches. No rectangular cell borders or added/cloned rock sheets. Same canonical scope and refinement.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'field.py';s=p.read_text().replace("H/'strata-field.py'","H/'spalled-field.py'");ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV7_','CliffReliefV8_').replace('CliffRelief_V7','CliffRelief_V8').replace('_island02_cliff_relief_v7','_island02_cliff_relief_v8');p.write_text(s)
for new,old in [('aaa03-cliff-relief-source-7','aaa03-cliff-relief-source-6'),('aaa03-cliff-relief-native-8','aaa03-cliff-relief-native-7')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):(dest/name).write_text((prior/name).read_text().replace(old,new))
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-7'
for name in ('inspect-input.json','open-input.json'):shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-6'/name,control/name)
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
native=ROOT/'gates/mcp/aaa03-cliff-relief-native-8'
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-7/capture-ready.py',native/'capture-ready.py')
s=(ROOT/'gates/mcp/aaa03-cliff-relief-native-7/compare.py').read_text().replace('relief7','relief8').replace('RELIEF7','RELIEF8');ast.parse(s);(native/'compare.py').write_text(s)
s=(OLD/'prepare-native.py').read_text().replace('aaa03-cliff-relief-source-6','aaa03-cliff-relief-source-7').replace("'strata-field.py','field.py'","'strata-field.py','spalled-field.py','field.py'");ast.parse(s);(H/'prepare-native.py').write_text(s)
print('V8 finite fracture wedges prepared.')

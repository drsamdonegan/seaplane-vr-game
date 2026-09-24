"""Keep proven adaptive tessellation; replace regular slab boundaries with weathered beds."""
from pathlib import Path
import json,shutil,ast
H=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OLD=H.with_name('cliff-relief-v005')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','evaluator.py','refine.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text())
q['fractured_slabs'].update(thickness_m=[0.55,1.85],length_m=[1.7,6.2],front_offset_m=1.8,missing_fragment_depth_m=0.6,maximum_recess_m=1.2,
    bed_noise_scales_m=[7.0,2.1,0.55],bed_noise_amplitudes_m=[0.65,0.22,0.08],course_wave_m=0.10,
    joint_lean=0.16,joint_wander_m=0.16,joint_wander_scale_m=1.3,edge_chip_depth_m=0.25,edge_chip_scale_m=0.48,
    thick_bed_fraction=0.13,thick_bed_multiplier=1.5)
q['intent']='V5 resolved most mesh sawteeth but exposed regular rectangular masonry. Retain its conforming refinement and planar fronts; vary bed thickness/length, bend bedding at three scales, lean/wander joints, and chip exposed edges. Keep all cap perimeters, low shore and approved plants exact. Reference photos are visual guides, not to scale.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'field.py';s=p.read_text().replace("H.with_name('inner-face-v002')/'fractured-field.py'","H/'fractured-field.py'");ast.parse(s);p.write_text(s)
p=H/'author.py';s=p.read_text();old="v3=np.load(H.with_name('cliff-relief-v003')/(name+'.npz'));assert np.array_equal(n,v3['blender_vertices_m']) and np.array_equal(f,v3['triangles'])"
assert old in s;s=s.replace(old,"assert np.array_equal(f,plan['faces']), 'Only adaptive refinement changes topology'").replace('original_trial_vertices_exact=True','original_coarse_vertices_exact=True');ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV5_','CliffReliefV6_').replace('CliffRelief_V5','CliffRelief_V6').replace('_island02_cliff_relief_v5','_island02_cliff_relief_v6');p.write_text(s)
for new,old in [('aaa03-cliff-relief-source-5','aaa03-cliff-relief-source-4'),('aaa03-cliff-relief-native-6','aaa03-cliff-relief-native-5')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):(dest/name).write_text((prior/name).read_text().replace(old,new))
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-5'
for name in ('inspect-input.json','open-input.json'):shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-4'/name,control/name)
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-5/capture-ready.py',ROOT/'gates/mcp/aaa03-cliff-relief-native-6/capture-ready.py')
print('V6 weathered bedding prepared.')

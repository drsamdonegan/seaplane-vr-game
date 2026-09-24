"""New continuous erosion-profile model; preserve the proven source/native harness."""
from pathlib import Path
import json,shutil,ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v006')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','evaluator.py','refine.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text());del q['fractured_slabs']
q['erosional_strata']=dict(seed=63,u_range_m=[-35,40],z_range_m=[-5,55],bed_thickness_m=[.45,1.65],thick_bed_fraction=.18,thick_bed_multiplier=1.75,
    bed_dip=.035,bed_warp_scales_m=[16,4.3],bed_warp_amplitudes_m=[.22,.08],profile_knot_spacing_m=[4.5,11],profile_offset_m=.85,
    transition_width_m=[.10,.28],face_lean=[-.13,.17],mass_width_m=11.5,mass_height_m=15,mass_relief_m=.9,
    joint_count=25,joint_length_m=[1.4,6],joint_width_m=[.12,.32],joint_depth_m=[.12,.46],joint_lean=.24,
    scar_count=22,scar_width_m=[.6,2.7],scar_height_m=[.18,.8],scar_depth_m=[.12,.48],micro_chips_m=.055)
q['intent']='Replace rectangular slab-cell union with one continuous erosional wall profile: beds share their boundary surfaces, broad fractured masses remain connected, only selected finite joints/scars interrupt them. No full-perimeter groove around every fragment. Stable chart/refinement/cap/plants/low shore unchanged. Visual reference, not to scale.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'field.py';s=p.read_text().replace("H/'fractured-field.py'","H/'strata-field.py'");ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV6_','CliffReliefV7_').replace('CliffRelief_V6','CliffRelief_V7').replace('_island02_cliff_relief_v6','_island02_cliff_relief_v7');p.write_text(s)
for new,old in [('aaa03-cliff-relief-source-6','aaa03-cliff-relief-source-5'),('aaa03-cliff-relief-native-7','aaa03-cliff-relief-native-6')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):(dest/name).write_text((prior/name).read_text().replace(old,new).replace("'2cf14a0b'","'46446c57'"))
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-6'
for name in ('inspect-input.json','open-input.json'):shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-5'/name,control/name)
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
native=ROOT/'gates/mcp/aaa03-cliff-relief-native-7'
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-6/capture-ready.py',native/'capture-ready.py')
s=(ROOT/'gates/mcp/aaa03-cliff-relief-native-6/compare.py').read_text().replace('relief6','relief7').replace('RELIEF6','RELIEF7');ast.parse(s);(native/'compare.py').write_text(s)
print('V7 continuous erosional strata prepared.')

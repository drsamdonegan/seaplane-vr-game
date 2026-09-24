"""Prepare fracture-bounded partial bed exposure, preserving the qualified scene."""
from pathlib import Path
import json,shutil,ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v008')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','evaluator.py','refine.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text());q.pop('fracture_spalls');q.pop('erosional_strata')
q['outcrop_exposures']=dict(seed=241,u_range_m=[-45,50],z_range_m=[-8,60],site_spacing_u_m=5.2,site_spacing_z_m=4.0,minimum_site_distance=1.05,site_attempts=900,transition_m=.18,
    mass_offset_m=.6,mass_tilt_u=.20,mass_tilt_z=.22,bed_thickness_m=[.4,1.5],thick_bed_fraction=.16,thick_bed_multiplier=1.65,bed_dip=.035,
    bed_warp_scales_m=[16,4.3],bed_warp_amplitudes_m=[.22,.08],bed_offset_m=.65,bed_transition_m=[.10,.26],bed_lean=[-.23,.30],bed_exposure_probability=.68,
    exposure_width_m=[1.2,4.2],exposure_edge_m=.5,exposure_lean=.16,exposure_shift_m=.8,small_facets_m=.075)
q['intent']='Replace global shelf exposure with irregular fracture-bounded outcrops. Nonperiodic domains carry tilted planar faces crossing several shared beds. Bed relief is exposed only along finite tapered intervals; adjacent faces use distinct exposure and lean. Join face values directly without recessed cell outlines. No stacked sheets or added actors.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'field.py';s=p.read_text().replace("H/'spalled-field.py'","H/'outcrop-field.py'");ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV8_','CliffReliefV9_').replace('CliffRelief_V8','CliffRelief_V9').replace('_island02_cliff_relief_v8','_island02_cliff_relief_v9');p.write_text(s)
for new,old in [('aaa03-cliff-relief-source-8','aaa03-cliff-relief-source-7'),('aaa03-cliff-relief-native-9','aaa03-cliff-relief-native-8')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):(dest/name).write_text((prior/name).read_text().replace(old,new).replace("previousGoalTurn='46446c57'","previousGoalTurn='ca469354'"))
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-8'
for name in ('inspect-input.json','open-input.json'):shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-7'/name,control/name)
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
native=ROOT/'gates/mcp/aaa03-cliff-relief-native-9'
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-8/capture-ready.py',native/'capture-ready.py')
s=(ROOT/'gates/mcp/aaa03-cliff-relief-native-8/compare.py').read_text().replace('relief8','relief9').replace('RELIEF8','RELIEF9');ast.parse(s);(native/'compare.py').write_text(s)
s=(OLD/'prepare-native.py').read_text().replace('aaa03-cliff-relief-source-7','aaa03-cliff-relief-source-8').replace("'strata-field.py','spalled-field.py'","'outcrop-field.py'");ast.parse(s);(H/'prepare-native.py').write_text(s)
print('V9 fracture-bounded exposure prepared.')

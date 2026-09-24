"""Test the measured bed-front correlation defect without planar region outlines."""
from pathlib import Path
import json,shutil,ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v007')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','evaluator.py','refine.py','closure.py','inspect-source.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py','strata-field.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text());p=q['erosional_strata']
# The long continuous radial correlation was measured in V7. Change its structural
# support, keeping the same bed heights, amplitude, broad massing and shading.
p['profile_knot_spacing_m']=[.55,2.2]
q['short_front_erosion']=dict(seed=347,scales_m=[1.9,.7],amplitudes_m=[.16,.055])
q['intent']='V9 partial outcrop exposures terminate shelves but add large polygon outlines. Return to connected V7 bed topology, replacing the long-support front curves with short irregular faceted profiles and bed-correlated erosion. Same bed heights, broad mass structure, chart, refinement and native shading; no 2D region boundaries or spall masks. Measure reduction of continuous relief jumps before native judgment.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
# Perturb shared exposed profiles inside each bed, not a decorative layer of
# independent surface noise. Front and adjacent transition sample the same function.
path=H/'strata-field.py';s=path.read_text()
s=s.replace("    def field(u,z):", "    e=q['short_front_erosion']\n    def profile(b,i,x):\n        base=np.interp(x,b['u'],b['front'])\n        return base+sum(a*(noise(x/scale+e['seed']*.01,160+i*7+k)*2-1) for k,(scale,a) in enumerate(zip(e['scales_m'],e['amplitudes_m'])))\n    def field(u,z):")
s=s.replace("np.interp(x,b['u'],b['front'])+b['lean']", "profile(b,i,x)+b['lean']")
s=s.replace("np.interp(x,nxt['u'],nxt['front'])-nxt['lean']", "profile(nxt,i+1,x)-nxt['lean']")
ast.parse(s);path.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    path=H/name;s=path.read_text().replace('CliffReliefV7_','CliffReliefV10_').replace('CliffRelief_V7','CliffRelief_V10').replace('_island02_cliff_relief_v7','_island02_cliff_relief_v10');path.write_text(s)
for new,old in [('aaa03-cliff-relief-source-9','aaa03-cliff-relief-source-8'),('aaa03-cliff-relief-native-10','aaa03-cliff-relief-native-9')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):(dest/name).write_text((prior/name).read_text().replace(old,new))
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-9'
for name in ('inspect-input.json','open-input.json','complete-source.py'):shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-8'/name,control/name)
path=control/'complete-source.py';path.write_text(path.read_text().replace('V9_','V10_'))
for label,name in [('source-inspect','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
native=ROOT/'gates/mcp/aaa03-cliff-relief-native-10'
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-9/capture-ready.py',native/'capture-ready.py')
s=(ROOT/'gates/mcp/aaa03-cliff-relief-native-9/compare.py').read_text().replace('relief9','relief10').replace('RELIEF9','RELIEF10');ast.parse(s);(native/'compare.py').write_text(s)
s=(OLD/'prepare-native.py').read_text().replace('aaa03-cliff-relief-source-6','aaa03-cliff-relief-source-9');ast.parse(s);(H/'prepare-native.py').write_text(s)
print('V10 short-support connected profiles prepared.')

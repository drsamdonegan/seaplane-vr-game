"""Preserve failed V1 and prepare a deformation in the stable pre-composition chart."""
from pathlib import Path
import json,shutil,ast
H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v001')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists(), 'Completed source revision is immutable'
for name in ('author.py','config.json','field.py','closure.py','source-inspection.json','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text());q['boundary_fade_m']=1.3
q['intent']='Use the stable pre-composition angular chart to prevent folded faces. Preserve every existing section-cap perimeter during this two-section visual pilot; later seamless whole-wall treatment remains open. Other reference-led forms and all822 approved plants remain as in V1.'
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'field.py';s=p.read_text();s=s.replace('import numpy as np,math,runpy','import numpy as np,math,runpy,json')
s=s.replace("columns=[];boundaries=[];tops=[]", "columns=[];boundaries=[];tops=[];charts={}\n    composition=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']\n    composition_config=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text())")
s=s.replace("g=v[:33640].reshape(145,232,3).astype(float);xy=g[:,:,:2]*[1,-1]-q['centre_xy_m']", "g=v[:33640].reshape(145,232,3).astype(float)\n        original=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m'];charts[name]=original\n        mapped=composition(original.astype(float)*[1,-1,1],composition_config)*[1,-1,1]\n        assert np.max(abs(mapped[:,:2]-v[:,:2]))<.00003\n        xy=original[:33640].reshape(145,232,3)[:,:,:2].astype(float)*[1,-1]-q['centre_xy_m']")
s=s.replace("if k==0:boundaries.append(np.interp(zs,g[0,3:132,2],u[0,3:132]))\n        if k==len(arrays)-1:boundaries.append(np.interp(zs,g[-1,3:132,2],u[-1,3:132]))", "boundaries.extend([np.interp(zs,g[j,3:132,2],u[j,3:132]) for j in (0,144)])")
s=s.replace("xyz=v[indices].astype(float);xy=xyz[:,:2]*[1,-1]-q['centre_xy_m'];z=xyz[:,2];r=np.linalg.norm(xy,axis=1)","xyz=v[indices].astype(float);chart=charts[name][indices].astype(float);xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];z=xyz[:,2];r=np.linalg.norm(xy,axis=1)")
s=s.replace("weight*=smooth(0,q['boundary_fade_m'],np.minimum(u-lo,hi-u))", "distance=np.min(np.array([abs(u-np.interp(z,zs,b)) for b in boundaries]),axis=0)\n        weight*=smooth(0,q['boundary_fade_m'],distance)")
s=s.replace("if name==next(iter(arrays)):weight[:129]=0\n        if name==list(arrays)[-1]:weight[-129:]=0", "weight[:129]=0;weight[-129:]=0")
s=s.replace("n[select,:2]=((xy[active]*(1+delta[active,None]/r[active,None])+q['centre_xy_m'])*[1,-1]).astype(np.float32)", "raw=chart[active].copy();raw[:,:2]=(xy[active]*(1+delta[active,None]/r[active,None])+q['centre_xy_m'])*[1,-1]\n        mapped_new=composition(raw*[1,-1,1],composition_config)[:,:2]*[1,-1]\n        mapped_old=composition(chart[active]*[1,-1,1],composition_config)[:,:2]*[1,-1]\n        n[select,:2]=(v[select,:2]+mapped_new-mapped_old).astype(np.float32)")
ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV1_','CliffReliefV2_').replace('CliffRelief_V1','CliffRelief_V2').replace('_island02_cliff_relief_v1','_island02_cliff_relief_v2');p.write_text(s)
p=H/'candidate-native.py';s=p.read_text().replace("'VIEW_BEACH','VIEW_WIDE'","'VIEW_BEACH','VIEW_WIDE','VIEW_DETAIL'").replace("'VIEW_WIDE':'whole_lagoon'","'VIEW_WIDE':'whole_lagoon','VIEW_DETAIL':'relief_detail'");ast.parse(s);p.write_text(s)
p=H/'native-config.json';config=json.loads(p.read_text());config['camera_overrides']['relief_detail']=dict(position=[30,174,10],target=[55,189,21]);p.write_text(json.dumps(config,indent=2)+'\n')
controller=Path('C:/Users/User/Desktop/seaplane-vr-game/gates/mcp/aaa03-cliff-relief-source-1')
for label,name in [('v2-author','author.py'),('v2-roots','scope-roots.py'),('v2-geometry','geometry-review.py'),('v2-export','export.py'),('v2-contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (controller/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
shutil.copy2(controller/'open-input.json',controller/'reopen-parent-input.json')
print('V2 ready; V1 crossing evidence preserved.')

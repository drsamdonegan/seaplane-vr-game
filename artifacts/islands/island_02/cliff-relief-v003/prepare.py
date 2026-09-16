"""Prepare stronger beds and selective normal breaks on the proven stable chart."""
from pathlib import Path
import json,shutil,ast
H=Path(__file__).parent
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OLD=H.with_name('cliff-relief-v002')
assert not (H/'DriftwoodCove_CliffRelief.blend').exists()
for name in ('author.py','config.json','field.py','closure.py','source-inspection.json','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-config.json','candidate-native.py','native-pilot.py'):
    shutil.copy2(OLD/name,H/name)
q=json.loads((H/'config.json').read_text())
q.update(old_relief_fraction=0.015, relief_blur_sigma_m=0.06, crease_angle_degrees=42,
    intent='Project stronger irregular limestone ledges and planar fractures, with current-dihedral selective hard edges. Preserve all cap perimeters and the complete approved source scene. V2 was technically sound but visually rounded; this is a new visual trial, not approved art.')
q['fractured_slabs'].update(thickness_m=[0.75,3.25],length_m=[2.4,9.5],front_offset_m=2.8,
    front_tilt_u=0.06,front_tilt_z=0.14,edge_bevel_m=[0.13,0.25],
    side_bevel_slope=3.5,lower_bevel_slope=6.5,upper_bevel_slope=3.2,
    missing_fragment_fraction=0.15,missing_fragment_depth_m=0.9,
    maximum_recess_m=1.55,macro_amplitude_m=0.9)
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
p=H/'field.py';s=p.read_text().replace('relief,.15/step,0),.15/step,1)',"relief,q['relief_blur_sigma_m']/step,0),q['relief_blur_sigma_m']/step,1)");ast.parse(s);p.write_text(s)
p=H/'author.py';s=p.read_text().replace('import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback','import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback,math')
s=s.replace("updated=sharp.copy();updated[np.all(changed[edges],axis=1)]=False", """updated=sharp.copy();interior=np.all(changed[edges],axis=1);updated[interior]=False
            # Creases follow the revised geometry, never obsolete radial shard flags.
            bm=bmesh.new();bm.from_mesh(m);bm.normal_update();bm.edges.ensure_lookup_table()
            angle=np.array([e.calc_face_angle(0.0) for e in bm.edges]);bm.free()
            assert len(angle)==len(edges)
            updated[interior & (angle>=math.radians(q['crease_angle_degrees']))]=True""")
s=s.replace("sharp_edges_cleared=int((sharp!=updated).sum())", "sharp_edges_cleared=int((sharp & ~updated).sum()),sharp_edges_added=int((~sharp & updated).sum()),revised_interior_crease_count=int((updated & interior).sum()),dihedral_degrees_percentiles=np.percentile(np.degrees(angle[interior]),[0,25,50,75,90,95,99,100]).tolist()")
ast.parse(s);p.write_text(s)
for name in ('export.py','candidate-native.py','native-config.json'):
    p=H/name;s=p.read_text().replace('CliffReliefV2_','CliffReliefV3_').replace('CliffRelief_V2','CliffRelief_V3').replace('_island02_cliff_relief_v2','_island02_cliff_relief_v3');p.write_text(s)
for new,old in [('aaa03-cliff-relief-source-2','aaa03-cliff-relief-source-1'),('aaa03-cliff-relief-native-3','aaa03-cliff-relief-native-2')]:
    dest=ROOT/'gates/mcp'/new;prior=ROOT/'gates/mcp'/old
    for name in ('launch.ps1','invoke.py'):
        s=(prior/name).read_text().replace(old,new).replace("previousGoalTurn='abf8d5bb'","previousGoalTurn='7ed42190'")
        (dest/name).write_text(s)
control=ROOT/'gates/mcp/aaa03-cliff-relief-source-2'
for name in ('inspect-input.json','open-input.json'):
    shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-source-1'/name,control/name)
for label,name in [('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (control/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
shutil.copy2(ROOT/'gates/mcp/aaa03-cliff-relief-native-2/capture-ready.py',ROOT/'gates/mcp/aaa03-cliff-relief-native-3/capture-ready.py')
print('V3 source and serial controllers prepared.')

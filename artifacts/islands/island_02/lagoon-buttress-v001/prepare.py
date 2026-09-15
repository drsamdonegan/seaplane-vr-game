"""Set up a different large-form study, keeping only the verified transport/closure code."""
from pathlib import Path
import json
H=Path(__file__).parent;ROOT=H.parents[3];C=ROOT/'gates/mcp/aaa02-buttress-source-1'
assert not (H/'DriftwoodCove_LagoonButtress.blend').exists(),'One-time setup only; preserve the authored recipe and review helpers'
q=json.loads((H.parent/'lagoon-composition-v002/config.json').read_text());q.pop('strata')
q.update(candidate='DriftwoodCove_LagoonButtress.blend',old_relief_fraction=0.18,maximum_displacement_m=12,shoulder_profile_exponents=[1.25,1.8],
 intent='First establish the large lagoon composition from named projecting buttresses, broad intervening recesses and a few discontinuous ledges. No rectangle fragment grid, repeated bed rows or closed polygon fractures. Compare plain and production materials in the whole lagoon before adding fine strata.')
q['buttresses']=[
 {'name':'east_split_promontory','angle':-7,'left_width':11,'right_width':8,'z':[3,8,15,24,32,38],'depth':[0,-3.5,-6,-4.2,-2,0],'bend':[2,1,0,-2,-1,1]},
 {'name':'east_sloping_shoulder','angle':39,'left_width':9,'right_width':14,'z':[3,11,21,30,42],'depth':[0,-3,-4.5,-3.8,0],'bend':[-3,-2,0,2,3]},
 {'name':'beach_right_buttress','angle':69,'left_width':14,'right_width':9,'z':[3,8,17,28,38,46],'depth':[0,-5.5,-7,-4.5,-2,0],'bend':[1,0,1,4,3,1]},
 {'name':'high_wall_buttress','angle':116,'left_width':10,'right_width':17,'z':[3,12,25,39,51,66],'depth':[0,-3,-7.5,-8,-4,0],'bend':[-3,-2,0,3,5,3]},
 {'name':'west_diagonal_shoulder','angle':151,'left_width':17,'right_width':11,'z':[3,9,23,38,52,63],'depth':[0,-2,-6,-5,-2,0],'bend':[4,4,2,-1,-4,-6]},
 {'name':'west_low_buttress','angle':187,'left_width':9,'right_width':13,'z':[3,8,17,29,39,46],'depth':[0,-3.5,-5,-3.8,-1,0],'bend':[-2,-1,0,-2,1,2]}
]
q['recesses']=[
 {'name':'east_recess','angle':20,'left_width':18,'right_width':15,'z':[3,10,20,31,43],'depth':[0,1.6,3,1.8,0],'bend':[0,1,2,1,-1]},
 {'name':'sheltered_beach_recess','angle':96,'left_width':20,'right_width':18,'z':[3,8,20,36,50],'depth':[0,2.5,3.5,2.5,0],'bend':[0,-2,-2,1,0]},
 {'name':'west_cleft_recess','angle':170,'left_width':15,'right_width':13,'z':[3,14,27,39,52],'depth':[0,2.5,2,1,0],'bend':[2,1,-1,-2,-2]}
]
q['ledges']=[
 {'name':'east_falling_ledge','angle':[-22,-15,-3,7,14],'z':[19,20,18.6,17.2,15.7],'depth':[0,-.9,-1.15,-.65,0],'below':.65,'above':2.8},
 {'name':'east_high_shelf','angle':[15,25,34,43,51],'z':[32,32.4,31.1,29.2,30],'depth':[0,-.7,-1,-.55,0],'below':.5,'above':2.0},
 {'name':'right_beach_shelf','angle':[43,54,63,75,84],'z':[12,13,11.8,12.3,10],'depth':[0,-1.1,-1.4,-.6,0],'below':.8,'above':3.2},
 {'name':'back_low_shelf','angle':[82,93,107,116,125],'z':[8,8.5,10.4,11.7,10.1],'depth':[0,-.8,-1.2,-.6,0],'below':.5,'above':2.4},
 {'name':'high_broken_shelf','angle':[96,104,114,127,137],'z':[40,41.2,39.7,42.3,43],'depth':[0,-.8,-1.25,-.9,0],'below':.55,'above':2.3},
 {'name':'west_long_ledge','angle':[129,137,151,162,171],'z':[25,25.8,26.5,24.1,24],'depth':[0,-.75,-1.2,-.7,0],'below':.7,'above':3.0},
 {'name':'west_low_ledge','angle':[170,182,191,201],'z':[12,11.2,13,14],'depth':[0,-.95,-.8,0],'below':.65,'above':2.1}
]
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
for filename in ('author.py','scope-roots.py','geometry-review.py','export.py','contact-rays.py','native-pilot.py'):
 s=(H/filename).read_text().replace('DriftwoodCove_LagoonComposition.blend','DriftwoodCove_LagoonButtress.blend').replace('LagoonCompositionV2','LagoonButtressV1').replace('_composition_v2','_buttress_v1').replace('LAGOON_COMPOSITION','LAGOON_BUTTRESS')
 s=s.replace("OUT/'fractured-field.py'","OUT/'composition-field.py'").replace("OUT/'fragment-layout.json'","OUT/'composition-layout.json'")
 (H/filename).write_text(s)
q=json.loads((H.parent/'lagoon-composition-v002/native-config.json').read_text());q['native_directory']='/Game/SeaplaneVR/Islands/Island02/LagoonButtress_V1';(H/'native-config.json').write_text(json.dumps(q,indent=2)+'\n')
for op,filename in [('source-inspection','inspect-source.py'),('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
 (C/(op+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code="import runpy;result=runpy.run_path("+repr(str(H/filename))+")['run']()")),indent=2)+'\n')
for op in ('inspect','open'):(C/(op+'-input.json')).write_bytes((ROOT/'gates/mcp/aaa02-lagoon-composition-source-1'/(op+'-input.json')).read_bytes())
print('Prepared named buttresses, intervening recesses and seven separate ledges')

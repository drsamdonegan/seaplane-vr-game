from pathlib import Path
import json
H=Path(__file__).parent;ROOT=H.parents[3];C=ROOT/'gates/mcp/aaa02-lagoon-composition-source-1'
q=json.loads((H/'config.json').read_text());plants=json.loads((H.parent/'canopy-v024/manifest.json').read_text())['placements']
q['protected_roots']=[dict(id=r['id'],location_m=r['location_m'],core_radius_m=2.2,outer_radius_m=5.0,vertical_scale=0.45) for r in plants if r['id'] in (156,456,513,565)]
assert len(q['protected_roots'])==4
(H/'config.json').write_text(json.dumps(q,indent=2)+'\n')
for filename in ('native-pilot.py','export.py'):
    s=(H/filename).read_text().replace('LagoonCompositionV1','LagoonCompositionV2').replace('_composition_v1','_composition_v2')
    (H/filename).write_text(s)
q=json.loads((H/'native-config.json').read_text());q['native_directory']='/Game/SeaplaneVR/Islands/Island02/LagoonComposition_V2';(H/'native-config.json').write_text(json.dumps(q,indent=2)+'\n')
for operation,filename in [('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    (C/('v2-'+operation+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code="import runpy;result=runpy.run_path("+repr(str(H/filename))+")['run']()")),indent=2)+'\n')
(C/'reopen-parent-input.json').write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code="import bpy,hashlib;from pathlib import Path;p=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/lagoon-composition-v001/DriftwoodCove_LagoonComposition.blend');assert Path(bpy.data.filepath).resolve()==p.resolve() and not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()=='34d9231fbef1df2a8c8844cbbf50921353861de131e4612fb956289ca78b8e4c';bpy.ops.wm.open_mainfile(filepath='C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/canopy-v024/DriftwoodCove_Canopy.blend',use_scripts=False,load_ui=False);result=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects))")),indent=2)+'\n')

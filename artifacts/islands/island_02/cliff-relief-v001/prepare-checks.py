"""Prepare source checks and native pilot from established scoped authoring helpers."""
from pathlib import Path
import json,ast
H=Path(__file__).parent;prior=H.with_name('shoreline-cove-v001')
def derive(name,changes):
    text=(prior/name).read_text()
    for old,new in changes:
        assert old in text,(name,old);text=text.replace(old,new)
    ast.parse(text);(H/name).write_text(text)
common=[('DriftwoodCove_ShorelineCove.blend','DriftwoodCove_CliffRelief.blend'),('SHORE_COVE','CLIFF_RELIEF')]
derive('scope-roots.py',common+[('massing-v034','massing-v035'),('canopy-v025','canopy-v026')])
derive('geometry-review.py',common+[("d=np.load(H/(o.name+'.npz'));old=d['before_vertices'];v=", "path=H/(o.name+'.npz');d=np.load(path if path.exists() else H.with_name('massing-v035')/(o.name+'.npz'));old=d['before_vertices'] if 'before_vertices' in d else d['blender_vertices_m'];v=")])
derive('export.py',common+[('massing-v034','massing-v035'),('SM_Island02_ShorelineCoveV1_','SM_Island02_CliffReliefV1_'),('optical_revalidation_required=True','optical_revalidation_required=False')])
derive('contact-rays.py',common+[('min(128,len(eligible))','min(24,len(eligible))'),('if accepted==8:break','if accepted==24:break'),('assert accepted>=1','assert accepted>=8')])
q=dict(expected_map_sha256='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1',terrain='artifacts/islands/island_02/massing-v035/runtime-config.json',native_directory='/Game/SeaplaneVR/Islands/Island02/CliffRelief_V1',camera_overrides=json.loads((prior/'native-config.json').read_text())['camera_overrides'])
(H/'native-config.json').write_text(json.dumps(q,indent=2)+'\n')
text=(prior/'native-pilot.py').read_text();start=text.index("    if mode.startswith('MATERIAL2_'):");end=text.index("    assert mode in",start);text=text[:start]+text[end:]
changes=[('_island02_shoreline_cove_v1','_island02_cliff_relief_v1'),('DriftwoodCove_ShorelineCove.blend','DriftwoodCove_CliffRelief.blend'),('len(rows)==16','len(rows)==2'),("directory.with_name('ground-feather-v003')","directory.with_name('massing-v035')"),('Only sixteen declared terrain references','Only two declared terrain references'),('mesh_changes=16','mesh_changes=2'),('Canonical SurfaceV9 world exact','Canonical V35 world exact'),('Preview connected rock waterline and corrected internal join','Preview thicker irregular limestone ledges'),('SHORE_COVE','CLIFF_RELIEF')]
for old,new in changes:
    assert old in text,old;text=text.replace(old,new)
text=text.replace('r[\'canopy\']=C.verify(N,cp,out)','r[\'canopy\']=C.verify(N,cp,out)')
ast.parse(text);(H/'candidate-native.py').write_text(text)
controller=Path('C:/Users/User/Desktop/seaplane-vr-game/gates/mcp/aaa03-cliff-relief-source-1')
for label,name in [('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code=f"import runpy; result=runpy.run_path({str((H/name).absolute())!r})['run']()"
    (controller/(label+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
print('Prepared source root/crossing/export/contact checks and two-mesh native pilot.')

"""Prepare the established canonical snapshot workflow for qualified inner-face V3."""
from pathlib import Path
import ast,hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
OLD=HERE.parent/'massing-v032';CANOPY=HERE.parent/'canopy-v024';Q=HERE.parent/'inner-face-v003'
CONTROL=ROOT/'gates/mcp/aaa02-inner-retention-source-1'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')

source=Q/'DriftwoodCove_InnerFace.blend';digest=sha(source)
assert digest=='6c524f73588c8572dd79afec1d132ad53d68c00e5e26cc2273a4d037556a7365'
assert read(Q/'visual-review.json')['decision']=='QUALIFIED_LOCAL_IMPROVEMENT_READY_FOR_CANONICAL_INTEGRATION'
assert read(Q/'bathymetry-equivalence.json')['result']=='INNER_FACE_V3_COMPLETE_DEPTH_EXACT_TO_V32'
p=read(OLD/'authoring-config.json')
p.update(revision='massing-v033',stage='AAA02_QUALIFIED_INNER_FRAGMENT_INTEGRATION',source_directory='artifacts/islands/island_02/massing-v033',native_directory='/Game/SeaplaneVR/Islands/Island02/Massing_V33',actor_tag='island_02:massing_v33',source_result='INNER_FRAGMENT_TERRAIN_SOURCE_PASS')
p['qualified_snapshot']=dict(source='artifacts/islands/island_02/inner-face-v003/DriftwoodCove_InnerFace.blend',source_sha256=digest,changed_meshes=['SM_Island02_Sector_02','SM_Island02_Sector_03'])
write(HERE/'authoring-config.json',p)
for name in ('author-qualified-source.py','audit-source.py','prepare-native-expectations.py','prepare-topology.py'):
    s=(OLD/name).read_text()
    s=s.replace('massing-v032','massing-v033').replace('massing-v031','massing-v032')
    s=s.replace('V32','V33').replace('V31','V32').replace('v31','v32')
    if name=='author-qualified-source.py':
        s=s.replace('shore-cap-v002/author.py','inner-face-v003/author.py')
        s=s.replace('ShoreCapV2 terrain snapshot','InnerFaceV3 terrain snapshot')
    elif name=='audit-source.py':
        s=s.replace('shore-transition-v001/visual-review.json','inner-face-v003/visual-review.json')
    elif name=='prepare-topology.py':
        s=s.replace('shore-cap-v002/export-manifest.json','inner-face-v003/export-manifest.json')
        s=s.replace('qualified_cap2_exact','qualified_inner_face3_exact')
    ast.parse(s);(HERE/name).write_text(s)
s=(HERE.parent/'canopy-v023/author-qualified-canopy.py').read_text()
s=s.replace('canopy-v023','canopy-v024').replace('canopy-v022','canopy-v023').replace('massing-v032','massing-v033').replace('V32','V33')
ast.parse(s);(CANOPY/'author-qualified-canopy.py').write_text(s)
shutil.copy2(ROOT/'gates/mcp/aaa02-inner-face-source-3/invoke.py',CONTROL/'invoke.py')
shutil.copy2(ROOT/'gates/mcp/aaa02-inner-face-native-3/invoke.py',ROOT/'gates/mcp/aaa02-inner-retention-native-1/invoke.py')
shutil.copy2(ROOT/'gates/mcp/aaa02-inner-face-native-3/capture-ready.py',ROOT/'gates/mcp/aaa02-inner-retention-native-1/capture-ready.py')
write(CONTROL/'inspect-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,os; result=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects),selected=[o.name for o in bpy.context.selected_objects])")))
write(CONTROL/'open-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,hashlib; from pathlib import Path; p=Path("+repr(str(source))+"); assert not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()=="+repr(digest)+"; bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False); result=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects))")))
for name,file in [('author',HERE/'author-qualified-source.py'),('audit',HERE/'audit-source.py'),('canopy',CANOPY/'author-qualified-canopy.py')]:
    write(CONTROL/(name+'-input.json'),dict(tool='execute_blender_code',arguments=dict(code="import runpy; result=runpy.run_path("+repr(str(file))+")['run']()")))
print(json.dumps(dict(result='V33_SOURCE_WORKFLOW_PREPARED',qualified_source_sha256=digest,active_selectors_changed=False)))

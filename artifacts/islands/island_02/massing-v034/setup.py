"""Stage exact qualified shape/canopy snapshots; no production selector changes."""
from pathlib import Path
import ast,hashlib,json,shutil,math
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game'); HERE=Path(__file__).parent
OLD=HERE.with_name('massing-v033'); Q=HERE.with_name('lagoon-shape-v002'); CANOPY=HERE.with_name('canopy-v025')
CONTROL=ROOT/'gates/mcp/aaa02-shape-retention-source-1'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')
def script(p,s):
    assert not p.exists(),p
    ast.parse(s);p.write_text(s)

source=Q/'DriftwoodCove_LagoonShape.blend'; digest=sha(source)
assert digest=='971b0f2b849881e7445f0485278fb85164a300ea7d0b2946957dbe460bcdbe7e'
assert read(Q/'visual-review.json')['decision']=='QUALIFIED_COMPOSITION_FOR_MATCHING_DEPTH_AND_CANONICAL_INTEGRATION'
assert read(Q.with_name('lagoon-shape-depth-v001')/'visual-review.json')['decision']=='QUALIFIED_MATCHING_DEPTH_FOR_CANONICAL_INTEGRATION'
changes=[r['name'] for r in read(Q/'export-manifest.json')['meshes']];assert len(changes)==14
p=read(OLD/'authoring-config.json')
p.update(revision='massing-v034',stage='AAA02_QUALIFIED_LAGOON_SHAPE_INTEGRATION',source_directory='artifacts/islands/island_02/massing-v034',native_directory='/Game/SeaplaneVR/Islands/Island02/Massing_V34',actor_tag='island_02:massing_v34',source_result='LAGOON_SHAPE_TERRAIN_SOURCE_PASS')
p['qualified_snapshot']=dict(source='artifacts/islands/island_02/lagoon-shape-v002/DriftwoodCove_LagoonShape.blend',source_sha256=digest,changed_meshes=changes)
write(HERE/'authoring-config.json',p)
for name in ('author-qualified-source.py','audit-source.py','prepare-native-expectations.py','prepare-topology.py'):
    s=(OLD/name).read_text().replace('massing-v033','massing-v034').replace('massing-v032','massing-v033').replace('v32','v33').replace('V32','V33')
    s=s.replace('inner-face-v003','lagoon-shape-v002').replace('InnerFaceV3','LagoonShapeV2')
    if name=='author-qualified-source.py':
        s=s.replace('**controls(o, p))',"**(controls(o, p) if name.startswith('SM_Island02_Sector_') else {}))")
        s=s.replace('Two FBXs re-exported under canonical names; other sixteen','Fourteen FBXs re-exported under canonical names; other four')
    if name=='prepare-topology.py':
        s=s.replace('qualified_inner_face3_exact','qualified_shape2_exact').replace('remaining_v33_16_exact','remaining_v33_4_exact')
    script(HERE/name,s)

s=(HERE.with_name('canopy-v024')/'author-qualified-canopy.py').read_text().replace('canopy-v024','canopy-v025').replace('canopy-v023','canopy-v024').replace('massing-v033','massing-v034').replace('V33','V34')
s=s.replace("assert q['changed_placement_ids']==[]","assert len(q['changed_placement_ids'])==703")
start=s.index('    for i,a in enumerate(rows):');end=s.index('    prior=json.loads',start)
s=s[:start]+'''    # Crown overlap is qualified deliberately in V2; keep the original scatter
    # metric as a reported diagnostic, while root support and protected prisms remain gates.
    spacing=[]
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            required=d['spacing_factor']*(a['radius_m']+b['radius_m'])
            distance=math.dist(a['location_m'][:2],b['location_m'][:2])
            if distance+1e-6<required:spacing.append(dict(ids=[a['id'],b['id']],distance_m=distance,scatter_required_m=required))
    assert len(spacing)==p['qualified_crown_overlap']['pairs_below_original_scatter_metric']
'''+s[end:]
s=s.replace("('location_m','ground_z_m','ground_mesh','root_relief_m','bounds_m')","('location_m','ground_z_m','ground_mesh','root_relief_m','bounds_m','scale','radius_m')")
s=s.replace("all_spacing_and_prisms_pass=True","protected_prisms_pass=True,original_scatter_metric_exceptions=spacing,qualified_crown_overlap=p['qualified_crown_overlap']")
script(CANOPY/'author-qualified-canopy.py',s)
shutil.copy2(ROOT/'gates/mcp/aaa02-shape-source-1/invoke.py',CONTROL/'invoke.py')
for name in ('invoke.py','capture-ready.py'):shutil.copy2(ROOT/'gates/mcp/aaa04-shape-depth-native-1'/name,ROOT/'gates/mcp/aaa02-shape-retention-native-1'/name)
write(CONTROL/'inspect-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,os; result=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects),selected=[o.name for o in bpy.context.selected_objects])")))
write(CONTROL/'open-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,hashlib; from pathlib import Path; p=Path("+repr(str(source))+"); assert not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()=="+repr(digest)+"; bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False); result=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects))")))
for name,file in [('author',HERE/'author-qualified-source.py'),('audit',HERE/'audit-source.py'),('canopy',CANOPY/'author-qualified-canopy.py')]:
    write(CONTROL/(name+'-input.json'),dict(tool='execute_blender_code',arguments=dict(code="import runpy; result=runpy.run_path("+repr(str(file))+")['run']()")))
print(json.dumps(dict(result='V34_SOURCE_WORKFLOW_PREPARED',qualified_source_sha256=digest,active_selectors_changed=False)))

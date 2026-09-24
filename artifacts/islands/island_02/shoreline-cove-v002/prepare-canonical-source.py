"""Prepare inactive V35 authoring recipes only after the runtime review is qualified."""
from pathlib import Path
import ast,copy,hashlib,json,subprocess
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('massing-v034');Q=H.with_name('shoreline-cove-v001')
T=H.with_name('massing-v035');P=H.with_name('canopy-v026')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):
    assert not p.exists(),p;p.write_text(json.dumps(v,indent=2)+'\n')
review=read(H/'qualification.json');assert review['decision']=='RETAIN_QUALIFIED_COMPACT_SHORE_COVE'
for name,digest in review['pins'].items():assert sha(Path(name))==digest
assert not T.exists() and not P.exists()
for path in (T,P):
    target=Path('D:/SeaplaneVR-Authoring/new-island/sources')/path.name;assert not target.exists();target.mkdir()
    # Fixed checked workspace paths; this creates junctions, never moves/deletes sources.
    subprocess.run(['powershell','-NoProfile','-Command',"New-Item -ItemType Junction -Path '"+str(path)+"' -Target '"+str(target)+"' | Out-Null"],check=True)
m=read(Q/'manifest.json');export=read(Q/'export-manifest.json');assert sha(Q/'DriftwoodCove_ShorelineCove.blend')==m['source_sha256']
p=read(OLD/'authoring-config.json');p.update(revision='massing-v035',stage='AAA04_QUALIFIED_COMPACT_SHORE_INTEGRATION',source_directory='artifacts/islands/island_02/massing-v035',native_directory='/Game/SeaplaneVR/Islands/Island02/Massing_V35',actor_tag='island_02:massing_v35',source_result='SHORELINE_COVE_TERRAIN_SOURCE_PASS')
p['qualified_snapshot']=dict(source='artifacts/islands/island_02/shoreline-cove-v001/DriftwoodCove_ShorelineCove.blend',source_sha256=m['source_sha256'],changed_meshes=[r['name'] for r in export['meshes']])
for key in ('native_expectations_sha256','native_trace_expectations_sha256'):p.pop(key,None)
assert len(p['qualified_snapshot']['changed_meshes'])==16
write(T/'authoring-config.json',p)
for name in ('author-qualified-source.py','audit-source.py','prepare-native-expectations.py','prepare-topology.py'):
    s=(OLD/name).read_text().replace('massing-v034','MASSING_NEXT').replace('massing-v033','massing-v034').replace('MASSING_NEXT','massing-v035')
    s=s.replace('lagoon-shape-v002','shoreline-cove-v001').replace('V34','V35').replace('V33','V34').replace('copied_exact_v33','copied_exact_v34')
    s=s.replace('qualified_shape2_exact','qualified_shore_cove_exact').replace('remaining_v33_4_exact','remaining_v34_2_exact')
    s=s.replace('Fourteen FBXs','Sixteen FBXs').replace('other four FBXs','other two FBXs')
    ast.parse(s);(T/name).write_text(s)
s=(H.with_name('canopy-v025')/'author-qualified-canopy.py').read_text()
s=s.replace('canopy-v025','CANOPY_NEXT').replace('canopy-v024','canopy-v025').replace('CANOPY_NEXT','canopy-v026').replace('massing-v034','massing-v035').replace('V34','V35')
s=s.replace("assert len(q['changed_placement_ids'])==703","assert q['changed_placement_ids']==[]")
ast.parse(s);(P/'author-qualified-canopy.py').write_text(s)
write(H/'canonical-source-preparation.json',dict(result='V35_C26_INACTIVE_AUTHORING_READY',qualified_source_sha256=m['source_sha256'],changed_meshes=16,plant_changes=0,selectors_changed=False))
print('V35_C26_INACTIVE_AUTHORING_READY')

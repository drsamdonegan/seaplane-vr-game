"""Record manually viewed native comparisons, without altering the image pixels."""
from pathlib import Path
import hashlib,json,shutil,struct
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
HERE=ROOT/'artifacts/islands/island_02/lagoon-shape-v002'
DATA=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-shape'

def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

rows=[
 ('baseline-aerial','whole_island','before-aerial','Regular near-circular bowl, broad bare pale slopes between thin canopy masses.'),
 ('baseline-wide','whole_lagoon','before-wide','Broad continuous inner wall, repetitive fragmented courses and pale beach band.'),
 ('baseline-plain-wide','whole_lagoon','before-plain-wide','Plain rock material confirms repeated relief and regular broad bowl rather than a texture-only problem.'),
 ('candidate-aerial','whole_island','after-aerial','Narrower east profile and stronger inward headland make the perimeter less regular. Wider approved small-tree crowns increase green coverage; pale slopes and main bowl remain prominent.'),
 ('candidate-wide','whole_lagoon','after-wide','Closer left-hand headland and fuller canopy frame a more sheltered interior. Its smooth exposed face and repetitive far wall remain unfinished.'),
 ('candidate-plain-wide','whole_lagoon','after-plain-wide','Plain material confirms a genuine closer landform on the left. Coarse cliff relief remains; this qualifies composition, not detailed geology.'),
 ('candidate-plain-aerial','whole_island','after-plain-aerial','Connected headland and uneven outer silhouette remain readable without rock textures. Only thirteen changed nonempty rock slots are plain; unchanged sectors remain lit.'),
 ('candidate-flank','shore_flank','after-flank','Closer shore wall has larger readable faces but still includes thin sharp fragments and a pale water-contact band. Baseline optical atlas is not yet matched to moved underwater XY.'),
 ('baseline-flank','shore_flank','before-flank','Saved shore flank comparison establishes the original face scale and pale contact treatment.'),
 ('baseline-plain-aerial','whole_island','before-plain-aerial','Matching partial plain-material baseline for overall outline and wooded-rim comparison.'),
]
images=[]
for run,name,alias,finding in rows:
    run='aaa02-shape-'+run+'-1';folder=DATA/run;result=read(folder/'result.json')
    assert result['result']=='CAPTURE_REQUESTED'
    p=folder/(name+'.png');data=p.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n' and data[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
    assert struct.unpack('>II',data[16:24])==(1280,900)
    target=OUT/(alias+'.png');assert not target.exists();shutil.copy2(p,target)
    assert sha(p)==sha(target)
    images.append(dict(run=run,path=str(p),audit=target.name,sha256=sha(p),viewed=True,view_definition=result['view_definition'],finding=finding))
for a,b in [('before-aerial','after-aerial'),('before-wide','after-wide'),('before-plain-wide','after-plain-wide'),('before-plain-aerial','after-plain-aerial'),('before-flank','after-flank')]:
    assert next(x['view_definition'] for x in images if x['audit']==a+'.png')==next(x['view_definition'] for x in images if x['audit']==b+'.png')
check=read(DATA/'aaa02-shape-check-1/result.json');assert check['result']=='LAGOON_SHAPE_CHECK_PASS_UNSAVED'
assert read(DATA/'aaa02-shape-restore-1/result.json')['result']=='LAGOON_SHAPE_EXACT_WORLD_RESTORED'
lit=read(DATA/'aaa02-shape-candidate-lit-1/result.json');assert lit['result']=='PRODUCTION_MATERIALS_EXACTLY_RESTORED' and not lit['baseline_map_reopened']
assert read(DATA/'aaa02-shape-baseline-final-lit-1/result.json')['result']=='PRODUCTION_MATERIALS_EXACTLY_RESTORED'
review=dict(decision='QUALIFIED_COMPOSITION_FOR_MATCHING_DEPTH_AND_CANONICAL_INTEGRATION',
 source_sha256=sha(HERE/'DriftwoodCove_LagoonShape.blend'),images=images,
 improvements=['Connected asymmetric east coast and inward headland replace part of the regular perimeter.','Sheltered interior framing and fuller approved small-tree crowns improve large-form composition.'],
 remaining=['Broad pale ground between canopy masses.','Main lagoon wall still regular with repeated fragmented courses, smooth face patches and thin projections.','Continuous pale beach/contact band and matching native optical depth still unresolved.','Close beach/jetty/camp finish, moving review, performance and current package remain open.'],
 next_action='Preview the regenerated full depth atlas with this exact geometry/plant preview, verify the shared water chain/home scope and shoreline in native views, then retain the qualified combined result as new canonical terrain/canopy revisions. Do not restart the broad shape study or reject it solely because later detail remains unfinished.',
 native=dict(mesh_changes=14,plant_transform_changes=703,roots=check['canopy'],contacts=check['shore_contacts'],maximum_contact_error_cm=check['maximum_shore_contact_error_cm'],route_sweeps=check['route_sweeps'],preservation=check['preservation']),
 optical=read(HERE/'bathymetry-comparison.json'),candidate_retained=False,full_AAA_complete=False,user_visual_approval=False,
 scope='Ten actual static Unreal captures manually viewed. Plain previews cover thirteen changed nonempty rock slots; other sectors retain production materials. No new water binding, moving footage, package or headset evidence.')
(HERE/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
print(json.dumps(dict(result='LAGOON_SHAPE_NATIVE_COMPARISONS_RECORDED',images=len(images),decision=review['decision'])))

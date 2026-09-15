"""Record actual reviewed images, bounded qualification and closed native ownership."""
from pathlib import Path
import hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');DATA=Path('D:/SeaplaneVR-Authoring/new-island')
HERE=ROOT/'artifacts/islands/island_02/inner-face-v003'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

control=DATA/'aaa02-inner-face-native-3'
inventory=read(control/'exit-inventory.json');close=read(DATA/'native/aaa02-face3-close-1/result.json')
assert not inventory['owners'] and not inventory['listeners']
assert close['pid']==10556 and close['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
assert 'LogExit: Exiting.' in (control/'editor.log').read_text()
assert 'httpx.ReadError' in (control/'aaa02-face3-close-1-client.log').read_text()
assert read(DATA/'art-native/aaa02-face3-restore-1/result.json')['result']=='INNER_FACE_EXACT_WORLD_RESTORED'
write(control/'closed-readback.json',dict(result='AUTHORING_OWNERS_EXIT_VERIFIED',pid=10556,owners=[],listeners=[],normal_exit=True,restore='aaa02-face3-restore-1',transport='Native close receipt precedes expected HTTP ReadError; normal exit and empty process/listener inventory verified.'))

before=['aaa02-face2-before-'+a+'-1/'+b for a,b in [('flank','shore_flank.png'),('close','inner_wall.png'),('aerial','whole_island.png')]]
v2=['aaa02-face2-after-'+a+'-1/'+b for a,b in [('flank','shore_flank.png'),('close','inner_wall.png'),('aerial','whole_island.png')]]
v3=['aaa02-face3-after-'+a+'-1/'+b for a,b in [('flank','shore_flank.png'),('close','inner_wall.png'),('aerial','whole_island.png')]]
for name in before+v2+v3:assert (DATA/'art-native'/name).is_file()
common=dict(references=['docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg'],full_AAA_complete=False,new_package=False,all822_plant_replacements_retained=True)
write(HERE.parent/'inner-face-v002/visual-review.json',dict(common,
    decision='REJECT_V2_NORMAL_SEAM_SUPERSEDED_BY_V3',source_sha256='63a3c70421ddf9bb4c1033deee3cc88f59b9732d42756b08d4b316e0046426a2',reviewed=before+v2,
    findings=['Thinner interrupted beds and staggered joints improve the smooth inner wall and remove the previous common lower extrusion.',
    'A thin continuous line appears at the shared 02/03 boundary. The native exterior-normal comparison finds a maximum 122.588149-degree mismatch; the original was 12.548802 degrees.',
    'The shared-cap rebuild cleared 119 original boundary sharp edges per mesh, incorrectly averaging internal-cap and external-wall normals. Geometry itself remains coincident.',
    'Broader rock masses remain soft; the right-hand retained wall is too blocky and repetitive. Aerial composition remains largely unchanged.'],
    repair='V3 restores only the 119 inspected edge flags on each mesh; V2 author and failed winding helper are preserved for diagnosis.',retained=False))
check=read(DATA/'art-native/aaa02-face3-check-1/result.json')
join=read(DATA/'art-native/aaa02-face3-join-1/result.json')
depth=read(HERE/'bathymetry-equivalence.json');assert depth['result']=='INNER_FACE_V3_COMPLETE_DEPTH_EXACT_TO_V32'
next_action='Integrate qualified inner-face-v003 source6c524f73 as complete canonical V33 terrain and c24 canopy using the established source/native retention workflow. Preserve exact V3 geometry, sharp-edge/corner-normal signatures and all822 plants. Other16 terrain meshes remain V32-exact; retain ShoreDepth_V1 and the six ShoreTransition_V1 overrides. Compare canonical imports against this qualified preview, save/reopen and checkpoint. Then address broader cliff massing and pale rim/beach transitions; do not repeat this study or tree replacement.'
write(HERE/'visual-review.json',dict(common,decision='QUALIFIED_LOCAL_IMPROVEMENT_READY_FOR_CANONICAL_INTEGRATION',source_sha256='6c524f73588c8572dd79afec1d132ad53d68c00e5e26cc2273a4d037556a7365',reviewed=before+v2+v3,
    findings=['Actual close and flank V3 views remove the pronounced straight shading line seen in V2. Only the inspected cap-boundary edge flags changed between those versions.',
    'Compared with canonical V32, the edited inner wall has thinner interrupted bedding, staggered fractures and more varied recesses. Its lower edge blends without the rejected V1 raised rectangular badge.',
    'This is a local improvement, not a finished reference-quality cliff: broad masses remain soft, neighbouring cliffs retain jagged repeated slabs, and pale smooth beach/rim slopes remain conspicuous.',
    'The whole-island view preserves the compact lagoon and approved vegetation but still has a regular bowl/ring silhouette and insufficiently varied wooded masses. These remain open art work.',
    'Native boundary angles fall from V2 maximum122.588149deg to V3 maximum20.400336deg; canonical maximum12.548802deg. Small remaining angular variation is measured, not claimed to be zero.',
    'First flank baseline has coarser streaming. Fresh sessions differ in the observed world only by the inspected memory address in a white Color repr; actual channels and every other field match. Texture warmup and tree wind are not counted as geometry improvement.'],
    normal_comparison={row['phase']:row['maximum_angle_degrees'] for row in join['rows']},
    checks=dict(source_saved_reopened=True,geometry_exact_to_V2=True,sharp_edges_restored_per_mesh=119,source_roots=822,native_roots=822,face_contacts=check['shore_contacts'],maximum_face_contact_error_cm=check['maximum_shore_contact_error_cm'],clear_route_sweeps=check['route_sweeps'],jetty_contacts=16,home_actors=529,home_packages=1697,full18_optical_arrays_and_PNG_exact=True),
    retained=False,canonical_map='V32/c23 restored exactly; two private V3 mesh assets remain saved and unbound.',next_action=next_action,
    limitations='No new playable package, continuous moving/played traversal, cost comparison or stereo acceptance. Existing public launcher remains lagoon-ripples1-1.',
    engine_log_note='D3D11 FDebugViewModePS diagnostic compilation error for CustomDepthWorldUnits occurs in the baseline session. No production material graph changed; ordinary lit images complete. Raw logs preserved.'))
print(json.dumps(dict(result='INNER_FACE_V3_REVIEW_AND_CLOSED_OWNER_RECORDED',decision='QUALIFIED_LOCAL_IMPROVEMENT',reviewed_images=9,canonical_retained=False,depth_exact=True)))

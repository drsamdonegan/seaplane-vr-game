from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(R/'gates/journey-package/runtime-aaa186-home-approach-1/review-plan.json');views={}
for index in [0,180,360,540,719]:
    p=plan['poses'][index];views[f'approach_{index:03d}']=dict(position_cm=p['position_cm'],rotation_deg=p['rotation_deg'],source_index=index)
for name,row in read(H.with_name('near-leaf-family-v001')/'views.json').items():views['close_'+name]=row
(H/'views.json').write_text(json.dumps(views,indent=2)+'\n')
engine=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Engine/Private/HierarchicalInstancedStaticMesh.cpp')
(H/'engine-diagnostic-source.json').write_text(json.dumps(dict(path=str(engine),sha256=hashlib.sha256(engine.read_bytes()).hexdigest(),command='foliage.LogFoliageFrame',registration_line=1047,log_line=1317,alternate_log_line=1420,scope='Built-in draw batch diagnostics record LOD, section, instances, triangles, material, mesh and shadow frustum. Counts are submitted batch instances, not unique visible plants or a complete GPU pass-time breakdown.'),indent=2)+'\n')
router=R/'scripts/game/new_island_rock_patch_native.py';b=router.read_bytes();needle=b"    if mode.startswith('NEAR_LEAF_FAMILY1_'):";assert b.count(needle)==1
b=b.replace(needle,b"    if mode.startswith('HOME_FOLIAGE_LOD1_'):\r\n        sub='home-foliage-lod-v001';mode=mode.removeprefix('HOME_FOLIAGE_LOD1_')\r\n    elif mode.startswith('NEAR_LEAF_FAMILY1_'):",1);router.write_bytes(b)
print('Prepared eight original cameras and native diagnostic route')

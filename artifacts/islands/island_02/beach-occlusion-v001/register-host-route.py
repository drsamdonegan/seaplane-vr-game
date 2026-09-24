from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();old=b"    if mode.startswith('SHORE_CONTACT2_'):"
assert b.count(old)==1 and b'BEACH_OCCLUSION1_' not in b
b=b.replace(old,b"    if mode.startswith('BEACH_OCCLUSION1_'):\r\n        sub='beach-occlusion-v001';mode=mode.removeprefix('BEACH_OCCLUSION1_')\r\n    elif mode.startswith('SHORE_CONTACT2_'):")
p.write_bytes(b);print('Host route registered; no C++ toolset change')

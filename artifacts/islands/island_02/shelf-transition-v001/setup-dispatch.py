from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();old=b"    if mode.startswith('SHORE_INTEGRATION1_'):";new=b"    if mode.startswith('SHELF_TRANSITION1_'):\r\n        sub='shelf-transition-v001';mode=mode.removeprefix('SHELF_TRANSITION1_')\r\n    elif mode.startswith('SHORE_INTEGRATION1_'):";assert b.count(old)==1;p.write_bytes(b.replace(old,new))
p=R/'docs/goals/GAME-STATE.md';t=p.read_text();i=t.index('**Current AAA-32');t=t[:i]+'''**Current AAA-33 / shelf transition diagnosis, from verified 32ff79ab.**
Previous AAA-32 classified PROGRESS: saved/reopened stone treatment, current package,
launchers and scoped 67-file/19-LFS commit verified. Seven unrelated edits preserved.
Fresh inventory clear before sole editor16012 launch, controlaaa33-shelf-transition-native-1.
Original reference1 and packaged reef close inspected. H=shelf-transition-v001.
Next inspect the current 593-actor world and render sections, map the visible shelf line
against triangle/material boundaries, and make a bounded prototype only after diagnosis.
Map4ef6a5f5... and both ShoreIntegration launchers unchanged. No asset changes yet.
One host dispatcher insertion attempt failed on shell quoting before any file edit; recovered
with explicit byte-preserving helper. NI-AAA ACTIVE; no final acceptance.

'''+t[i:].replace('**Current AAA-32','**Previous AAA-32',1);p.write_text(t,encoding='utf-8')
print('Shelf transition dispatcher and current state prepared')

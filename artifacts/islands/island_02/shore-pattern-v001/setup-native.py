from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa29-shore-pattern-native-1'
p=R/'scripts/game/new_island_rock_patch_native.py';raw=p.read_bytes();needle=b"    if mode.startswith('CANOPY_VOLUME1_'):";assert raw.count(needle)==1;raw=raw.replace(needle,b"    if mode.startswith('SHORE_PATTERN1_'):\r\n        sub='shore-pattern-v001';mode=mode.removeprefix('SHORE_PATTERN1_')\r\n    elif mode.startswith('CANOPY_VOLUME1_'):",1);p.write_bytes(raw)
(C/'launch.ps1').write_text((R/'gates/mcp/aaa28-canopy-volume-native-1/launch.ps1').read_text().replace('aaa28-canopy-volume-native-1','aaa29-shore-pattern-native-1').replace('d7b9ee1ea7c801b0dfc71d7bbb14b422c9ddcacc','03270e3d8baf67b66e0e1823d4e81745a4951ee6'))
p=R/'docs/goals/GAME-STATE.md';s=p.read_text();marker='**Current AAA-28';i=s.index(marker);s=s[:i]+'''**Current AAA-29 / shore pattern study, from verified03270e3d.**
Previous AAA-28 classified PROGRESS: saved/reopened/packaged/delivered CanopyVolume01.
Fresh HEAD, seven unrelated edits and empty GPU ownership verified. Reference later6/
original1 compared with current reef views: shelf too uniform and isolated round stones.
Inspect current native shore material before testing irregular sand/limestone transitions.
H=shore-pattern-v001, nativeShorePattern_V1Trial, controlaaa29-shore-pattern-native-1.
No production mutation yet. Current delivery remains CanopyVolume01.
Completed20runtime review evidence folders moved to D with hash-exact verification and
junctions preserving every original path; C free increased132MBto935MB. No evidence deleted.

'''+s[i:].replace(marker,'**Previous AAA-28',1);p.write_text(s)

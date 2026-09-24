"""Preserve the dispatcher's original mixed line endings around the new branch."""
from pathlib import Path
import subprocess,re,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');p=R/'scripts/game/new_island_rock_patch_native.py'
old=subprocess.check_output(['git','show','HEAD:scripts/game/new_island_rock_patch_native.py'],cwd=R)
match=re.search(rb"    if mode.startswith\('CAGE63_'\):(\r?\n)",old);assert match;newline=match[1];needle=match[0];assert old.count(needle)==1
replacement=newline.join([b"    if mode.startswith('CONTINUOUS67_'):",b"        sub='cliff-cage-v068';mode=mode.removeprefix('CONTINUOUS67_')",b"    elif mode.startswith('CAGE63_'):"])+newline
wanted=old.replace(needle,replacement);assert p.read_bytes().replace(b'\r\n',b'\n')==wanted.replace(b'\r\n',b'\n');p.write_bytes(wanted)
result=dict(result='DISPATCHER_ORIGINAL_MIXED_LINE_ENDINGS_PRESERVED',prior_attempt='V1 assumed one newline convention and failed before writing; V2 uses the exact matched line ending. No semantic change.')
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n');print(result['result'])

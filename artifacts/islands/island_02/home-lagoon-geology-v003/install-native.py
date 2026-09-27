from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
owner=json.loads((H/'editor-owner.json').read_text(encoding='utf-8-sig'));assert owner['pid']==15728
p=R/'scripts/game/new_island_rock_patch_native.py';before=H/'dispatcher.before.py'
assert p.read_bytes()==before.read_bytes()
text=p.read_text(encoding='utf-8');needle="    if mode.startswith('DISTANT_BRANCH1_'):"
assert needle in text
text=text.replace(needle,"    if mode.startswith('HOME_LAGOON3_'):\n        sub='home-lagoon-geology-v003';mode=mode.removeprefix('HOME_LAGOON3_')\n    elif mode.startswith('DISTANT_BRANCH1_'):",1)
text=text.replace("sub/'native-pilot.py'", "sub/('native.py' if sub=='home-lagoon-geology-v003' else 'native-pilot.py')")
p.write_text(text,encoding='utf-8')
native=H/'native.py';text=native.read_text(encoding='utf-8');assert 'OWNER=None' in text;native.write_text(text.replace('OWNER=None','OWNER=15728'),encoding='utf-8')
print('Installed owned native helper dispatch.')

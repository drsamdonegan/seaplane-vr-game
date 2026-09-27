from pathlib import Path
import json
H=Path(__file__).absolute().parent
for name in ['editor-owner.json','editor-exit.json','blender-owner.json','blender-ready-to-close.json','blender-closed.json','native-pilot.py']:
 p=H/name;out=H/('section01-'+name);assert not out.exists();out.write_bytes(p.read_bytes())
s=(H/'source.py').read_text().replace('HomeCliffJoin01','HomeCliffJoin02').replace('SM_HomeCoastJoin01','SM_HomeCoastJoin02').replace('SM_HomeUpperJoin01','SM_HomeUpperJoin02').replace('join-','wall-');(H/'wall-source.py').write_text(s);(H/'wall-bindings.json').write_bytes((H/'bindings.json').read_bytes())
s=(H/'native-pilot.py').read_text().replace('_aaa230_cliff_join','_aaa230_cliff_wall').replace('join-','wall-');(H/'native-pilot.py').write_text(s)
s=(H/'verify-native.py').read_text().replace('join-','wall-');(H/'verify-wall.py').write_text(s)
(H/'section-review.json').write_text(json.dumps(dict(result='PROMISING_JOIN_METHOD_EXTEND',images=['join01-buttress_close.png','join01-buttress_coast.png','join01-wooded_coast.png'],observation='The continuous meeting groove is much less conspicuous in the treated section, and the cliff reads more cohesively. Extend with a two-metre soft displacement limit to retain complex overhangs.',accepted_for_delivery=False,source_saved=True,trial_native_assets_removed=True,map_restored=True,editor8996_exit=0),indent=2))

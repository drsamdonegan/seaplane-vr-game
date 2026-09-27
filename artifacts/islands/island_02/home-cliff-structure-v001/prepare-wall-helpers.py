from pathlib import Path
import json
H=Path(__file__).absolute().parent
for name in ['editor-owner.json','editor-exit.json','blender-owner.json','blender-ready-to-close.json','blender-closed.json','native-pilot.py']:
 p=H/name;target=H/('section01-'+name);assert not target.exists();target.write_bytes(p.read_bytes())
s=(H/'section-source.py').read_text().replace('HomeCliffStructure01','HomeCliffStructure02').replace('section-','wall-')
(H/'wall-source.py').write_text(s);(H/'wall-bindings.json').write_bytes((H/'section-bindings.json').read_bytes())
s=(H/'native-pilot.py').read_text().replace('_aaa229_section_cliff','_aaa229_wall_cliff').replace('section-','wall-');(H/'native-pilot.py').write_text(s)
s=(H.with_name('home-coast-buttresses-v001')/'verify-connected.py').read_text().replace('connected-','wall-').replace('CONNECTED','WALL');(H/'verify-wall.py').write_text(s)
(H/'section-visual-review.json').write_text(json.dumps(dict(result='METHOD_PROMISING_EXTEND_FOR_CONTEXT_REVIEW',accepted_for_delivery=False,images=['section01-buttress_close.png','section01-buttress_coast.png','section01-wooded_coast.png'],observation='Long repeated ridges are broken into a quieter irregular face in the treated section; surrounding wall still dominates. Extend before deciding delivery.',native_map_restored=True,trial_asset_removed=True,editor4004_exit=0),indent=2))

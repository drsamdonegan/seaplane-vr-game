"""Prepare bounded transfer helpers. Asset authoring remains in official MCP."""
from pathlib import Path
import json,shutil
H=Path(__file__).parent;P=H.with_name('shelf-transition-v001');R=Path('C:/Users/User/Desktop/seaplane-vr-game')
assert not (H/'export.py').exists()
(H/'profile-config.json').write_text(json.dumps(dict(target_blend='DriftwoodCove_ShorelineForm01.blend',target_mesh='SM_Island02_ShorelineForm01'),indent=2)+'\n')
for name in ('export.py','prepare-atlas.py','dump-native.py','verify-native.py','verify-colors.py','water-native.py'):
 text=(P/name).read_text().replace('SHELF_FAIRING1','SHORELINE_FORM1').replace('ShelfTransition_V1Trial','ShorelineForm_V1Trial').replace('ShelfFairing01','ShorelineForm01').replace('aaa33-fairing-candidate-dump-1','aaa51-candidate-dump-1').replace('aaa33-fairing-color-dump-1','aaa51-color-dump-1')
 if name=='prepare-atlas.py':
  text=text.replace("OLD=H.with_name('beach-profile-v002')","OLD=H.with_name('shelf-transition-v001')").replace("OLD/'T_BeachProfile02_Bathymetry.png'","OLD/'T_ShelfFairing01_Bathymetry.png'")
  text=text.replace('assert np.max(abs(after-before))<40','assert np.min(after-before)>-17 and np.max(after-before)<47')
 if name=='water-native.py':
  proof=json.loads((H/'baseline.json').read_text())['saved']
  start=text.index('OLD_PARENT=');end=text.index('PROPS=')
  text=text[:start]+f"OLD_PARENT={proof['parent']!r}\nOLD_MI={proof['material']!r}\nOLD_TEX='/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial/T_ShelfFairing01_Bathymetry.T_ShelfFairing01_Bathymetry'\n"+text[end:]
  text=text.replace("for k in R.PROPERTIES+", "for k in R.PROPERTIES+")
  # The common graph helper omits TextureObject.texture. Pin all direct bindings too.
  text=text.replace("N.write(out/'candidate-water-graph.json',after);errors=", "N.write(out/'candidate-water-graph.json',after);bindings=lambda m:{n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(m) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')};expected_bindings={k:(tex.get_path_name() if v==OLD_TEX else v) for k,v in bindings(parent).items()};assert bindings(mat)==expected_bindings;N.write(out/'direct-texture-bindings.json',expected_bindings);errors=")
 (H/name).write_text(text)
shutil.copyfile(P/'expected-colors.npz',H/'expected-colors.npz')
control=R/'gates/mcp/aaa51-shoreline-form-source-1'
(control/'export-request.json').write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=f"import runpy\nresult=runpy.run_path({str(H/'export.py')!r})['export']()")),indent=2)+'\n')
state=R/'docs/goals/GAME-STATE.md';text=state.read_text();a=text.index('**Current AAA51 /');b=text.index('**Delivered AAA50',a)
text=text[:a]+'''**Current AAA51 / shoreline form source saved and reopened; native transfer pending.**
Parent 7bcb5304 verified;239 protected /31 external files pinned. Unreal12612 inspected
the current bank in lit/unlit views and closed cleanly. Sole Blender owner9312, official
MCP9876. Saved source shoreline-form-v001/DriftwoodCove_ShorelineForm01.blend,
SHA58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5.
1136 vertices /2533 faces regraded -.16846/+.46793m;693 stones reanchored.
XY/topology/UV/colors exact;6054 other source objects exact. Protected whole jetty/turn
faces exact. Thresholds constrain vertices, not every interpolated triangle surface.
13 grass roots retain at least2.04cm burial; grass placements unchanged. Source1/native0.
Next: export terrain and updated optical-depth atlas, close Blender, import isolated
ShorelineForm_V1Trial, verify source fidelity/contact/collision, review native views.
No production map mutation yet. All launchers still select AAA50. NI-AAA ACTIVE.

'''+text[b:];state.write_text(text)
print('Prepared transfer scripts and durable source checkpoint')

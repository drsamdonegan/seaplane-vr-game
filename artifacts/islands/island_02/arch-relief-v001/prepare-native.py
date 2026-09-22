"""Adapt verified source/native transfer helpers for the current625actor world."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];B=H.with_name('passage-slope-native-v001')
assert not (H/'native-pilot.py').exists()
for name in ('native-pilot.py','dump-native.py','verify-native.py','verify-colors.py','prepare-colors.py','check-atlas.py','prepare-atlas.py','water.py','source-probes.py','collision.py'):
 s=(B/name).read_text().replace('PassageSlope_V1Trial','ArchRelief_V1Trial').replace('PassageSlope01','ArchRelief01').replace('passage_slope1','arch_relief1').replace('aaa87-passage-slope-native-1','aaa113-arch-relief-native-1').replace('aaa87-candidate-dump-1','aaa113-candidate-dump-1').replace('aaa87-color-dump-1','aaa113-color-dump-1')
 if name=='native-pilot.py':s=s.replace("P=H.with_name('coastal-boulders-v001')","P=H.with_name('entrance-review-v001')").replace('Canonical AAA85 full world exact','Canonical AAA111 full625actor world exact')
 if name=='water.py':
  s=s.replace("read(H.with_name('coherent-offshore-v001')/'fields-manifest.json')['candidates']['CoastalEnvelope20']","read(H.with_name('entrance-fields-v001')/'shadow-candidate.json')")
  old="U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1').set_editor_property('texture',tex);expected="
  new="U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1').set_editor_property('texture',tex);object3=U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureObject_3');assert object3.get_editor_property('texture')==old;object3.set_editor_property('texture',tex);expected="
  assert old in s;s=s.replace(old,new)
  s=s.replace("N.write(H/'water-manifest.json',row);", "bindings={}\n for n in base['graph']['nodes']:\n  if n['class']=='MaterialExpressionTextureObject' or n['class'].startswith('MaterialExpressionTextureSample'):\n   suffix=n['node'].split(':')[-1];a=U.find_object(None,parent.get_path_name()+':'+suffix).get_editor_property('texture');b=U.find_object(None,mat.get_path_name()+':'+suffix).get_editor_property('texture');assert b==(tex if a==old else a),suffix;bindings[suffix]=dict(original=a.get_path_name() if a else None,candidate=b.get_path_name() if b else None)\n row['texture_bindings']=bindings;row['scope']='Only measured bathymetry sample/object changes; current EntranceVolume02 equations, roof visibility, reflections and home atlas retained.'\n N.write(H/'water-manifest.json',row);")
 (H/name).write_text(s,encoding='utf-8')
(H/'views.json').write_bytes((H.with_name('arch-talus-v001')/'views.json').read_bytes())
s=(H.with_name('entrance-review-v001')/'launch-owned.ps1').read_text().replace('aaa111-entrance-review','aaa113-arch-relief-native').replace('aaa110-entrance-fields','aaa112-arch-talus');(H/'launch-owned.ps1').write_text(s.rstrip()+'\n')
print('Native helpers prepared; no editor changes yet.')

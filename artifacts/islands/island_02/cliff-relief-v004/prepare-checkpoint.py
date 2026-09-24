"""Adapt the completed prior archive gate to this bounded V3/V4 comparison."""
from pathlib import Path
import ast
H=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
s=(H.with_name('cliff-relief-v002')/'checkpoint.py').read_text()
s=s.replace("OLD=H.with_name('cliff-relief-v001')","OLD=H.with_name('cliff-relief-v003')")
s=s.replace('2026-09-16-cliff-relief','2026-09-16-cliff-beds')
s=s.replace("('aaa03-cliff-relief-native-1','aaa03-cliff-relief-source-1','aaa03-cliff-relief-native-2')", "('aaa03-cliff-relief-source-2','aaa03-cliff-relief-native-3','aaa03-cliff-relief-source-3','aaa03-cliff-relief-native-4')")
s=s.replace('aaa03-relief2-editor-close-1','aaa03-relief4-editor-close-1').replace('aaa03-relief2-restore-1','aaa03-relief4-restore-1').replace('aaa03-relief2-check-1','aaa03-relief4-check-1')
s=s.replace("base=read(H.with_name('massing-v035')/'retained-packages.json')", "base=read(DATA/'art-native/aaa03-relief3-inspect-1/packages-before.json')")
s=s.replace("assert len(added)==6 and set(added)==set(read(DATA/'art-native/aaa03-relief2-import-1/result.json')['new_packages'])", "assert len(added)==12 and set(added)==set(read(DATA/'art-native/aaa03-relief3-import-1/result.json')['new_packages'])|set(read(DATA/'art-native/aaa03-relief4-import-1/result.json')['new_packages'])")
s=s.replace("('aaa03-relief-*','aaa03-relief2-*')", "('aaa03-relief3-*','aaa03-relief4-*')")
s=s.replace("('aaa03-relief-editor-close-1','aaa03-relief4-editor-close-1')", "('aaa03-relief3-editor-close-1','aaa03-relief4-editor-close-1')")
s=s.replace("content/'SeaplaneVR/Islands/Island02/CliffRelief_V2'", "content/'SeaplaneVR/Islands/Island02/CliffRelief_V3',content/'SeaplaneVR/Islands/Island02/CliffRelief_V4'")
ast.parse(s);(H/'checkpoint.py').write_text(s)
v=(ROOT/'gates/mcp/aaa03-cliff-relief-native-2/verify-head.py').read_text()
v=v.replace('abf8d5bbbed074c3cac92b2d9dada6703c9b0bc1','7ed42190f53a6521e7cb2027723c9f94bd88669e').replace('2026-09-16-cliff-relief','2026-09-16-cliff-beds')
ast.parse(v);(ROOT/'gates/mcp/aaa03-cliff-relief-native-4/verify-head.py').write_text(v)
print('Scoped checkpoint and HEAD verification prepared.')

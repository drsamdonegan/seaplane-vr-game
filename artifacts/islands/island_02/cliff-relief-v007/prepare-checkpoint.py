"""Prepare one-version preservation audit for the continuous strata pilot."""
from pathlib import Path
import ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
s=(H.with_name('cliff-relief-v004')/'checkpoint.py').read_text()
s=s.replace(";OLD=H.with_name('cliff-relief-v003')",'')
s=s.replace('2026-09-16-cliff-beds','2026-09-16-continuous-strata')
s=s.replace("('aaa03-cliff-relief-source-2','aaa03-cliff-relief-native-3','aaa03-cliff-relief-source-3','aaa03-cliff-relief-native-4')", "('aaa03-cliff-relief-source-6','aaa03-cliff-relief-native-7')")
s=s.replace('aaa03-relief4-','aaa03-relief7-').replace('aaa03-relief3-inspect-1','aaa03-relief7-inspect-1')
s=s.replace("assert len(added)==12 and set(added)==set(read(DATA/'art-native/aaa03-relief3-import-1/result.json')['new_packages'])|set(read(DATA/'art-native/aaa03-relief7-import-1/result.json')['new_packages'])", "assert len(added)==6 and set(added)==set(read(DATA/'art-native/aaa03-relief7-import-1/result.json')['new_packages'])")
s=s.replace('for folder in (H,OLD):','for folder in (H,):')
s=s.replace("('aaa03-relief3-*','aaa03-relief7-*')", "('aaa03-relief7-*',)")
s=s.replace("('aaa03-relief3-editor-close-1','aaa03-relief7-editor-close-1')", "('aaa03-relief7-editor-close-1',)")
s=s.replace("(H,OLD,content/'SeaplaneVR/Islands/Island02/CliffRelief_V3',content/'SeaplaneVR/Islands/Island02/CliffRelief_V4')", "(H,content/'SeaplaneVR/Islands/Island02/CliffRelief_V7')")
ast.parse(s);(H/'checkpoint.py').write_text(s)
v=(ROOT/'gates/mcp/aaa03-cliff-relief-native-6/verify-head.py').read_text()
v=v.replace('2cf14a0b55f6dcb0f8118fb71688ba92c754ddab','46446c57aeb546fc24a81f1f7e864f66e23263dd').replace('2026-09-16-weathered-bedding','2026-09-16-continuous-strata')
ast.parse(v);(ROOT/'gates/mcp/aaa03-cliff-relief-native-7/verify-head.py').write_text(v)
print('V7 scoped archive/HEAD verification prepared.')

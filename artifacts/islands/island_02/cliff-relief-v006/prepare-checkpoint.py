"""Carry the verified archive/commit procedure forward for the V5/V6 study."""
from pathlib import Path
import ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
s=(H.with_name('cliff-relief-v004')/'checkpoint.py').read_text()
s=s.replace("OLD=H.with_name('cliff-relief-v003')","OLD=H.with_name('cliff-relief-v005')")
s=s.replace('2026-09-16-cliff-beds','2026-09-16-weathered-bedding')
s=s.replace("('aaa03-cliff-relief-source-2','aaa03-cliff-relief-native-3','aaa03-cliff-relief-source-3','aaa03-cliff-relief-native-4')", "('aaa03-cliff-relief-source-4','aaa03-cliff-relief-native-5','aaa03-cliff-relief-source-5','aaa03-cliff-relief-native-6')")
s=s.replace('aaa03-relief3-','aaa03-relief5-').replace('aaa03-relief4-','aaa03-relief6-')
s=s.replace('CliffRelief_V3','CliffRelief_V5').replace('CliffRelief_V4','CliffRelief_V6')
ast.parse(s);(H/'checkpoint.py').write_text(s)
v=(ROOT/'gates/mcp/aaa03-cliff-relief-native-4/verify-head.py').read_text()
v=v.replace('7ed42190f53a6521e7cb2027723c9f94bd88669e','2cf14a0b55f6dcb0f8118fb71688ba92c754ddab').replace('2026-09-16-cliff-beds','2026-09-16-weathered-bedding')
ast.parse(v);(ROOT/'gates/mcp/aaa03-cliff-relief-native-6/verify-head.py').write_text(v)
print('Scoped V5/V6 checkpoint and HEAD verification prepared.')

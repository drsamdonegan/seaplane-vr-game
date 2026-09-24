"""Archive the paired connected-strata/fracture studies with exact preservation."""
from pathlib import Path
import ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
s=(H.with_name('cliff-relief-v006')/'checkpoint.py').read_text()
s=s.replace("OLD=H.with_name('cliff-relief-v005')","OLD=H.with_name('cliff-relief-v007')")
s=s.replace('2026-09-16-weathered-bedding','2026-09-16-continuous-strata')
s=s.replace("('aaa03-cliff-relief-source-4','aaa03-cliff-relief-native-5','aaa03-cliff-relief-source-5','aaa03-cliff-relief-native-6')", "('aaa03-cliff-relief-source-6','aaa03-cliff-relief-native-7','aaa03-cliff-relief-source-7','aaa03-cliff-relief-native-8')")
s=s.replace('((5,CONTROLS[0],CONTROLS[1]),(6,CONTROLS[2],CONTROLS[3]))','((7,CONTROLS[0],CONTROLS[1]),(8,CONTROLS[2],CONTROLS[3]))')
s=s.replace('aaa03-relief5-','aaa03-relief7-').replace('aaa03-relief6-','aaa03-relief8-').replace('CliffRelief_V5','CliffRelief_V7').replace('CliffRelief_V6','CliffRelief_V8')
ast.parse(s);(H/'checkpoint.py').write_text(s)
v=(ROOT/'gates/mcp/aaa03-cliff-relief-native-6/verify-head.py').read_text()
v=v.replace('2cf14a0b55f6dcb0f8118fb71688ba92c754ddab','46446c57aeb546fc24a81f1f7e864f66e23263dd').replace('2026-09-16-weathered-bedding','2026-09-16-continuous-strata')
ast.parse(v);(ROOT/'gates/mcp/aaa03-cliff-relief-native-8/verify-head.py').write_text(v)
print('V7/V8 scoped checkpoint and HEAD verification prepared.')

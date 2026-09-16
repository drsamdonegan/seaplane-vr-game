"""Prepare a two-trial archive without altering the canonical scene."""
from pathlib import Path
import ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
s=(H.with_name('cliff-relief-v008')/'checkpoint.py').read_text()
for a,b in [('cliff-relief-v007','cliff-relief-v009'),('2026-09-16-continuous-strata','2026-09-16-fracture-exposures'),('aaa03-cliff-relief-source-7','aaa03-cliff-relief-source-9'),('aaa03-cliff-relief-source-6','aaa03-cliff-relief-source-8'),('aaa03-cliff-relief-native-8','aaa03-cliff-relief-native-10'),('aaa03-cliff-relief-native-7','aaa03-cliff-relief-native-9'),('aaa03-relief8-','aaa03-relief10-'),('aaa03-relief7-','aaa03-relief9-'),('CliffRelief_V8','CliffRelief_V10'),('CliffRelief_V7','CliffRelief_V9'),('((7,CONTROLS[0],CONTROLS[1]),(8,CONTROLS[2],CONTROLS[3]))','((9,CONTROLS[0],CONTROLS[1]),(10,CONTROLS[2],CONTROLS[3]))')]:s=s.replace(a,b)
ast.parse(s);(H/'checkpoint.py').write_text(s)
v=(ROOT/'gates/mcp/aaa03-cliff-relief-native-8/verify-head.py').read_text().replace('46446c57aeb546fc24a81f1f7e864f66e23263dd','ca4693540f8c5ff481cb2a90aa0244c8efceb95b').replace('2026-09-16-continuous-strata','2026-09-16-fracture-exposures')
ast.parse(v);(ROOT/'gates/mcp/aaa03-cliff-relief-native-10/verify-head.py').write_text(v)
print('V9/V10 scoped archive/HEAD verification prepared.')

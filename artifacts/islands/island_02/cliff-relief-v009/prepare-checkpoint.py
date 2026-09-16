"""Prepare the bounded V9 archive after visual judgment and exact restoration."""
from pathlib import Path
import ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
s=(H.with_name('cliff-relief-v007')/'checkpoint.py').read_text()
s=s.replace('2026-09-16-continuous-strata','2026-09-16-fracture-exposures').replace('aaa03-cliff-relief-source-6','aaa03-cliff-relief-source-8').replace('aaa03-cliff-relief-native-7','aaa03-cliff-relief-native-9').replace('aaa03-relief7-','aaa03-relief9-').replace('CliffRelief_V7','CliffRelief_V9')
s=s.replace("assert not live['owners'] and not live['listeners']", "assert not live['owners'] and not live['listeners']\nsource_close=read(CONTROLS[0]/'close-result.json')['structuredContent']['result']\nassert source_close['result']=='CLEAN_CLIFF_RELIEF_SOURCE_CLOSE' and source_close['dirty'] is False")
ast.parse(s);(H/'checkpoint.py').write_text(s)
v=(ROOT/'gates/mcp/aaa03-cliff-relief-native-8/verify-head.py').read_text().replace('46446c57aeb546fc24a81f1f7e864f66e23263dd','ca4693540f8c5ff481cb2a90aa0244c8efceb95b').replace('2026-09-16-continuous-strata','2026-09-16-fracture-exposures')
ast.parse(v);(ROOT/'gates/mcp/aaa03-cliff-relief-native-9/verify-head.py').write_text(v)
print('V9 scoped archive/HEAD verification prepared.')

"""Prepare a guarded normal Blender shutdown and serial native comparison."""
from pathlib import Path
import ast,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
source=ROOT/'gates/mcp/aaa03-cliff-relief-source-5';native=ROOT/'gates/mcp/aaa03-cliff-relief-native-6'
m=json.loads((H/'manifest.json').read_text())
code=f"import bpy,os,hashlib; from pathlib import Path; p=Path({m['source']!r}); assert os.getpid()=={m['pid']} and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve() and hashlib.sha256(p.read_bytes()).hexdigest()=={m['source_sha256']!r}; result=dict(result='CLEAN_CLIFF_RELIEF_SOURCE_CLOSE',pid=os.getpid(),source=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects)); from bl_ext.user_default.mcp import mcp_to_blender_server; mcp_to_blender_server.stop()"
(source/'close-input.json').write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
s=(ROOT/'gates/mcp/aaa03-cliff-relief-native-5/compare.py').read_text().replace('relief5','relief6').replace('RELIEF5','RELIEF6');ast.parse(s);(native/'compare.py').write_text(s)
print('Source close and native six-view comparison prepared.')

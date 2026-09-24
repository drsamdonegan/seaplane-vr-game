"""Pin field provenance and prepare the guarded normal Blender shutdown."""
from pathlib import Path
import hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
source=ROOT/'gates/mcp/aaa03-cliff-relief-source-7'
m=json.loads((H/'manifest.json').read_text())
code=f"import bpy,os,hashlib; from pathlib import Path; p=Path({m['source']!r}); assert os.getpid()=={m['pid']} and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve() and hashlib.sha256(p.read_bytes()).hexdigest()=={m['source_sha256']!r}; result=dict(result='CLEAN_CLIFF_RELIEF_SOURCE_CLOSE',pid=os.getpid(),source=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects)); from bl_ext.user_default.mcp import mcp_to_blender_server; mcp_to_blender_server.stop()"
(source/'close-input.json').write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
names=['author.py','config.json','strata-field.py','spalled-field.py','field.py','evaluator.py','refine.py','wall-field.npz','fragment-layout.json']
provenance=dict(source_sha256=m['source_sha256'],inputs={n:hashlib.sha256((H/n).read_bytes()).hexdigest() for n in names})
(H/'field-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print(json.dumps(dict(source_sha256=m['source_sha256'],triangles=sum(r['triangles'] for r in m['records']),added_vertices=sum(r['added_vertices'] for r in m['records']),maximum_displacement_m=max(r['maximum_displacement_m'] for r in m['records']))))

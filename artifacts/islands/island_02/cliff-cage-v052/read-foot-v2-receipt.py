from pathlib import Path
import bpy,json,hashlib,os
def run():
 h=Path(__file__).parent;p=h.with_name('cliff-cage-v051')/'DriftwoodCove_CliffCage.blend';d=json.loads((h/'foot-v2-collision-geometry.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve();result=dict(result='FOOT_V2_COMPLETED_SOURCE51_CLEAN',pid=os.getpid(),source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),completed_geometry_result=d['result'],crossings=[len(r['proper_intersections']) for r in d['records']]);(h/'foot-v2-completion-receipt.json').write_text(json.dumps(result,indent=2)+'\n');return result

from pathlib import Path
import bpy,os,json,hashlib
H=Path(__file__).parent
def main():
 assert os.getpid()==json.loads((H/'blender-owner.json').read_text(encoding='utf-8-sig'))['pid'] and not bpy.data.is_dirty
 p=H/'HomeUpperLimestone12.blend';assert Path(bpy.data.filepath).resolve()==p.resolve();assert hashlib.sha256(p.read_bytes()).hexdigest()==json.loads((H/'source12.json').read_text())['sha256']
 r=dict(pid=os.getpid(),dirty=False,source_saved=True,source=str(p));(H/'blender-ready-to-close.json').write_text(json.dumps(r));return r

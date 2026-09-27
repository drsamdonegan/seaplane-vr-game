from pathlib import Path
import bpy,os,json,hashlib
H=Path(__file__).parent
def main():
 owner=json.loads((H/'blender-final-owner.json').read_text(encoding='utf-8-sig'));source=json.loads((H/'source-final.json').read_text());p=Path(source['source']);assert os.getpid()==owner['pid'] and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve();assert hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256'];assert len(json.loads(bpy.context.scene['home_edge_tree_recipe']))==93
 r=dict(pid=os.getpid(),source=str(p),source_saved=True,dirty=False,source_sha256=source['sha256']);(H/'blender18-ready-to-close.json').write_text(json.dumps(r));return r

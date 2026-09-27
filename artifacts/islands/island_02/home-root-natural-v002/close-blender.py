from pathlib import Path
import bpy,os,json,hashlib
H=Path(__file__).parent
def main():
 assert os.getpid()==json.loads((H/'config.json').read_text())['owner_pid'] and not bpy.data.is_dirty
 assert Path(bpy.data.filepath).resolve()==(H/'HomeRootContacts02.blend').resolve()
 assert hashlib.sha256((H/'HomeRootContacts02.blend').read_bytes()).hexdigest()==json.loads((H/'source-manifest.json').read_text())['sha256']
 result=dict(result='SOURCE_SAVED_READY_FOR_OWNED_PROCESS_CLOSE',pid=os.getpid(),source=bpy.data.filepath,dirty=bpy.data.is_dirty)
 (H/'blender-ready-to-close.json').write_text(json.dumps(result));return result

from pathlib import Path
import bpy,os,json,hashlib
H=Path(__file__).parent
def main():
 d=json.loads((H/'source-final.json').read_text());assert os.getpid()==15816 and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(d['source']).resolve();assert hashlib.sha256(Path(d['source']).read_bytes()).hexdigest()==d['sha256'];return dict(pid=os.getpid(),file=bpy.data.filepath,dirty=False,sha256=d['sha256'])

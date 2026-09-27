from pathlib import Path
import bpy,os,json,hashlib
H=Path(__file__).parent
def main():
 proof=json.loads((H/'source-manifest.json').read_text());p=Path(proof['source']);assert Path(bpy.data.filepath).resolve()==p.resolve() and not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()==proof['sha256']
 r=dict(pid=os.getpid(),source=str(p),sha256=proof['sha256'],saved_reopened=True,dirty=False);(H/'blender-ready-to-close.json').write_text(json.dumps(r));return r

from pathlib import Path
import bpy,os,json
H=Path(__file__).parent
def main():
 r=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=[o.name for o in bpy.data.objects]);(H/'blender-inspection.json').write_text(json.dumps(r,indent=2));return r

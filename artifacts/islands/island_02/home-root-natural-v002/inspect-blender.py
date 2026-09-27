from pathlib import Path
import bpy,os,json
def main():
 result=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=[o.name for o in bpy.data.objects]);(Path(__file__).parent/'blender-inspection.json').write_text(json.dumps(result));return result

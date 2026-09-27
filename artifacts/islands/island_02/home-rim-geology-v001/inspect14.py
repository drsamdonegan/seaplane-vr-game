from pathlib import Path
import bpy,os,json,hashlib,numpy as np
H=Path(__file__).parent
def main():
 assert os.getpid()==json.loads((H/'blender-final-owner.json').read_text(encoding='utf-8-sig'))['pid']
 assert not bpy.data.is_dirty
 source=H/'HomeUpperLimestone12.blend';assert hashlib.sha256(source.read_bytes()).hexdigest()=='71d37809c924be9d58e92f63e01691bc6506d86ce25431d7e2da14c214761484'
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 d=np.load(H/'rebuild-plan07.npz');v=d['vertices'];b=json.loads((H/'physical-boundary07.json').read_text())['top'];p=v[b];a=np.arctan2(p[:,1]-195.25,p[:,0])
 result=dict(source=str(source),dirty=bpy.data.is_dirty,objects=[o.name for o in bpy.data.objects],top_vertices=len(b),angle_endpoints=a[[0,-1]].tolist(),backtracking=bool((np.diff(a)<0).any()))
 (H/'inspection14.json').write_text(json.dumps(result,indent=2));return result

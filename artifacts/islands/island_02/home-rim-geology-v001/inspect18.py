from pathlib import Path
import bpy,os,json,hashlib,numpy as np
H=Path(__file__).parent
def main():
 assert os.getpid()==json.loads((H/'blender-final-owner.json').read_text(encoding='utf-8-sig'))['pid']
 assert not bpy.data.is_dirty
 source=H/'HomeUpperLimestone17.blend';assert hashlib.sha256(source.read_bytes()).hexdigest()=='b2ad4ea8c2d1f12696fd4d4098b92b352224189132acdeaf37676ec7d4bdec1c'
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 d=np.load(H/'rebuild-plan07.npz');v=d['vertices'];b=json.loads((H/'physical-boundary07.json').read_text())['top'];p=v[b];a=np.arctan2(p[:,1]-195.25,p[:,0])
 result=dict(source=str(source),dirty=bpy.data.is_dirty,objects=[o.name for o in bpy.data.objects],top_vertices=len(b),angle_endpoints=a[[0,-1]].tolist(),backtracking=bool((np.diff(a)<0).any()))
 (H/'inspection18.json').write_text(json.dumps(result,indent=2));return result

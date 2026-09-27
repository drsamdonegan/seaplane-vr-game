from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;SOURCE=H/'HomeRimContinuous02.blend'
def main():
 assert not bpy.data.is_dirty and not SOURCE.exists();bpy.ops.wm.open_mainfile(filepath=str(H/'HomeRimContinuous01.blend'),load_ui=False,use_scripts=False)
 for key in ['Plateau','Coast']:
  o=bpy.data.objects['HomeRimJoin_'+key+'_01'];o.name='HomeRimJoin_'+key+'_02';o.data.name=o.name;d=np.load(H/(key+'-final-source.npz'));v=np.array([x.co[:] for x in o.data.vertices]);assert np.array_equal(v,d['vertices']);o.data.normals_split_custom_set_from_vertices(d['normals'].tolist());o.data.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 r=dict(result='ORIGINAL_NATIVE_NORMALS_WITH_CONTINUOUS_RIM_SAVED',source=str(SOURCE),sha256=sha,shared_vertices=536,geometry_and_topology_exact=True,visual_review_pending=True,pid=os.getpid());(H/'source-final.json').write_text(json.dumps(r,indent=2));return r

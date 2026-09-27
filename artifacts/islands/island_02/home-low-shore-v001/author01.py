"""Blender MCP: apply a source-derived lower rock-foot profile and save a version."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr'];SOURCE=H/'HomeLowShore01.blend'
def fingerprint(o):
 result=dict(type=o.type,matrix=[list(r) for r in o.matrix_world])
 if o.type=='MESH':
  m=o.data;result['mesh']=hashlib.sha256(arr(m.vertices,'co',3).tobytes()+arr(m.loops,'vertex_index',dtype=np.int32).tobytes()+arr(m.polygons,'material_index',dtype=np.int32).tobytes()).hexdigest()
 return result
def main():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S['SOURCE'].resolve() and not SOURCE.exists();d=np.load(H/'proposal01.npz');p=json.loads((H/'proposal01.json').read_text());assert p['collapsed_faces']==0 and p['radial_orientation_reversals']==0
 o=bpy.data.objects['HomeUnited_Rear03_01'];m=o.data;old=arr(m.vertices,'co',3);assert np.array_equal(old,d['previous_vertices']);others={ob.name:fingerprint(ob) for ob in bpy.data.objects if ob!=o};uv=arr(m.uv_layers[0].data,'uv',2);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32)
 assert np.array_equal(f,d['triangles']) and np.array_equal(mat,d['materials']);o.name='HomeLowShore01';m.vertices.foreach_set('co',d['vertices'].astype(np.float32).ravel());m.update()
 assert np.array_equal(arr(m.uv_layers[0].data,'uv',2),uv) and not m.has_custom_normals
 np.savez_compressed(H/'geometry01.npz',vertices=arr(m.vertices,'co',3),triangles=f,materials=mat,normals=arr(m.corner_normals,'vector',3),uv0=uv)
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 assert {name:fingerprint(bpy.data.objects[name]) for name in others}==others;assert np.array_equal(arr(bpy.data.objects['HomeLowShore01'].data.vertices,'co',3),d['vertices'])
 report=dict(result='HOME_LOW_SHORE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(SOURCE),sha256=sha,mesh='HomeLowShore01',parent_sha256=S['BASE'],other_objects_exact=len(others),geometry=p,visual_review_pending=True);(H/'source-manifest.json').write_text(json.dumps(report,indent=2));return report

from pathlib import Path
import bpy,numpy as np,json,os,hashlib
H=Path(__file__).parent
def main():
 assert os.getpid()==14788 and not bpy.data.is_dirty and not bpy.data.filepath
 rows=[]
 for key,path,name in [('Plateau',H.with_name('home-crest-v001')/'HomeNaturalCrest.blend','HomeCrest_Plateau_01'),('Coast',H.with_name('home-geology-v003')/'HomeEastGeology.blend','SM_HomeEastGeology01')]:
  bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False);o=bpy.data.objects[name];mesh=o.data;v=np.array([x.co[:] for x in mesh.vertices]);f=np.array([p.vertices[:] for p in mesh.polygons]);row=dict(key=key,source=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),object=name,transform=[list(x) for x in o.matrix_world],vertices=len(v),triangles=len(f),custom_normals=mesh.has_custom_normals,materials=[m.name for m in mesh.materials],uvs=[u.name for u in mesh.uv_layers],bounds=[v.min(0).tolist(),v.max(0).tolist()]);rows.append(row)
 result=dict(result='CURRENT_SOURCE_MESHES_INSPECTED',pid=os.getpid(),sources=rows);(H/'source-inspection.json').write_text(json.dumps(result,indent=2));return result

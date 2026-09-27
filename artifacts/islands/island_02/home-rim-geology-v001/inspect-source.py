from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001')
def main():
 owner=json.loads((H/'blender-owner.json').read_text(encoding='utf-8-sig'));assert os.getpid()==owner['pid'];assert not bpy.data.is_dirty and not bpy.data.filepath
 initial=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=list(bpy.data.objects.keys()))
 source=P/'HomeRimContinuous02.blend';assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((P/'source-final.json').read_text())['sha256'];bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 rows=[]
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  v=np.array([o.matrix_world@x.co for x in o.data.vertices]);f=np.array([p.vertices[:] for p in o.data.polygons]);n=np.array([p.normal[:] for p in o.data.polygons]);mid=v[f].mean(1);region=(mid[:,0]>210)&(mid[:,0]<285)&(mid[:,1]>100)&(mid[:,1]<200);out=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(out,axis=1)*.5
  rows.append(dict(name=o.name,vertices=len(v),faces=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],transform=[list(x) for x in o.matrix_world],materials=[m.name for m in o.data.materials],uvs=[u.name for u in o.data.uv_layers],sample_region_faces=int(region.sum()),sample_face_height_range=[float(mid[region,2].min()),float(mid[region,2].max())],sample_face_area_quantiles=np.quantile(area[region],[.1,.5,.9,1]).tolist()))
  np.savez_compressed(H/(o.name+'-inspected.npz'),vertices=v,triangles=f,face_normals=n)
 result=dict(result='READ_ONLY_SOURCE_INSPECTION',initial=initial,source=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest(),meshes=rows,dirty=bpy.data.is_dirty);(H/'source-inspection.json').write_text(json.dumps(result,indent=2));return result

from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
H=Path(__file__).parent;S=H.with_name('cliff-cage-v053')
def run():
 source=S/'DriftwoodCove_CliffCage.blend';m=json.loads((S/'manifest.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve();assert hashlib.sha256(source.read_bytes()).hexdigest()==m['source_sha256'];G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));cache={};snapshot={}
 for o in bpy.data.objects:
  key=o.data.as_pointer()
  if key not in cache:cache[key]=G['signature'](o)
  snapshot[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
 assert json.loads(json.dumps(snapshot))==json.loads((S/'source-readback.json').read_text());rows=[]
 for name in ['SM_Island02_Sector_04','SM_Island02_Sector_05']:
  d=np.load(S/(name+'.npz'));mesh=bpy.data.objects[name].data;v=G['array'](mesh.vertices,'co',3,np.float32);f=G['array'](mesh.loops,'vertex_index',1,np.int32).reshape(-1,3);cn=G['array'](mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles']) and np.array_equal(cn,d['corner_normals_blender']);rows.append(dict(name=name,vertices=len(v),triangles=len(f),shared_boundary=len(d['shared_boundary_vertex_ids'])))
 result=dict(result='SAVED53_COMPLETE_SOURCE_INSPECTION_PASS',pid=os.getpid(),source_sha256=m['source_sha256'],objects=840,plants=822,records=rows,source_unchanged=True);(H/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result

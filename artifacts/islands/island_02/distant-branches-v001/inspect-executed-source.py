"""Measured distant-branch prototype, through official Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
SRC=H.with_name('twig-continuity-v001')/'SM_Island02_CrownLOD01/DriftwoodCove_TwigContinuity01.blend'
SOURCE_SHA='d106234537ce74c03e0a7222f735b1e0ed1031f4954e016f38529c3cd5aac53f'
SOURCE_OBJ='SM_Island02_Twig01_CrownLOD01_LOD2'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):Path(p).write_text(json.dumps(x,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def owner():assert os.getpid()==read(R/'gates/mcp/aaa190-distant-branches-source-1/blender-mcp-process.json')['pid']
def inspect():
 owner();assert not bpy.data.is_dirty and sha(SRC)==SOURCE_SHA;bpy.ops.wm.open_mainfile(filepath=str(SRC),use_scripts=False,load_ui=False)
 obj=bpy.data.objects[SOURCE_OBJ];a=arrays(obj.data);exp=read(SRC.parent/'export-1/manifest.json')['rows'][2];assert sha(R/exp['arrays'])==exp['arrays_sha256'];b=dict(np.load(R/exp['arrays']))
 assert np.array_equal(a['vertices_cm']*100,b['vertices_cm'])
 for k in ['faces','material_indices','corner_uvs']:assert np.array_equal(a[k],b[k]),k
 assert np.max(abs(a['corner_normals']-b['corner_normals']))<.0001 and len(a['faces'])==8116
 np.savez_compressed(H/'original-far.npz',**a)
 branch=np.where(a['material_indices']==2)[0];faces=a['faces'][branch];parent=np.arange(len(a['vertices_cm']))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=int(parent[i])
  return i
 for face in faces:
  for i in face[1:]:parent[root(int(i))]=root(int(face[0]))
 groups={}
 for index,face in zip(branch,faces):groups.setdefault(root(int(face[0])),[]).append(int(index))
 components=[]
 for key,indices in groups.items():
  verts=np.unique(a['faces'][indices]);xyz=a['vertices_cm'][verts];components.append(dict(id=int(key),triangles=len(indices),vertices=len(verts),extent_m=(xyz.max(0)-xyz.min(0)).tolist(),face_indices=indices))
 write(H/'branch-components.json',components)
 result=dict(result='DISTANT_BRANCH_SOURCE_INSPECTED',pid=os.getpid(),source=str(SRC),source_sha256=SOURCE_SHA,source_object=SOURCE_OBJ,vertices=len(a['vertices_cm']),triangles=len(a['faces']),material_triangle_counts={str(i):int(np.sum(a['material_indices']==i)) for i in np.unique(a['material_indices'])},branch_components=len(components),component_triangle_counts=sorted([r['triangles'] for r in components]),modifiers=[m.type for m in obj.modifiers],transforms=dict(location=list(obj.location),scale=list(obj.scale),rotation=list(obj.rotation_euler)));write(H/'inspection.json',result);return result

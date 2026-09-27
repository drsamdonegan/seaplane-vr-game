from pathlib import Path
import bpy,os,json,numpy as np,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v002');SOURCE=P/'HomeLagoonFourWalls.blend'
assert os.getpid()==24124 and not bpy.data.is_dirty
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='b90231c96a25b83746d5a8cce96370dc23b459e074550133e933511469fd7a95'
bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
o=bpy.data.objects['HomeLagoon_Rear03_02'];v=np.array([p.co[:] for p in o.data.vertices]);f=np.array([p.vertices[:] for p in o.data.polygons]);tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
low=(v[f,2].min(1)<3)&(v[f,2].max(1)>-3)
lengths=np.linalg.norm(v[f[low,1]]-v[f[low,0]],axis=1)
sections=[]
for x in [-55,-50,-48,-46,-40,-30,0]:
    for y in np.arange(70,83,.25):
        p,n,face,d=tree.ray_cast(Vector((x,float(y),4)),Vector((0,0,-1)),30)
        if p is not None:sections.append(dict(x=x,y=float(y),z=p.z,normal=list(n),face=face,vertices=v[f[face]].tolist()))
report=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=[dict(name=q.name,vertices=len(q.data.vertices) if q.type=='MESH' else 0) for q in bpy.data.objects],vertices=len(v),triangles=len(f),low_faces=int(low.sum()),low_edge_percentiles_m=np.percentile(lengths,[0,25,50,75,90,100]).tolist(),low_bounds=[v[np.unique(f[low])].min(0).tolist(),v[np.unique(f[low])].max(0).tolist()],sections=sections)
(H/'source-inspection.json').write_text(json.dumps(report,indent=2));result={k:q for k,q in report.items() if k!='sections'}

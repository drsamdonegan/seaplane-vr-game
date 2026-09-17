"""Map reference cameras onto actual saved terrain; no source mutation."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')
VIEWS=[('context',(0,-160,9),(49,-194,19)),('wide',(0,-113,3.2),(0,-232,27)),('right',(28,-195,12),(46,-211,21))]
def run():
    q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    deps=bpy.context.evaluated_depsgraph_get();trees={};objects=[]
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        assert np.array_equal(np.asarray(o.matrix_world),np.eye(4))
        trees[o.name]=BVHTree.FromObject(o,deps);coords=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',coords);coords=coords.reshape(-1,3)
        objects.append(dict(name=o.name,vertices=len(coords),triangles=len(o.data.polygons),bounds=[coords.min(0).tolist(),coords.max(0).tolist()]))
    views=[]
    for label,pos,aim in VIEWS:
        origin=Vector(pos);direction=(Vector(aim)-origin).normalized();right=direction.cross(Vector((0,0,1))).normalized();up=right.cross(direction).normalized();hits=[];counts={}
        for py in range(41):
            for px in range(59):
                x=(2*(px+.5)/59-1)*.45;y=(1-2*(py+.5)/41)*.45*(788/1120)
                ray=(direction+right*x+up*y).normalized();found=[]
                for name,tree in trees.items():
                    p,n,f,d=tree.ray_cast(origin,ray,1000)
                    if p is not None:found.append((d,name,p,n,f))
                if not found:continue
                d,name,p,n,f=min(found,key=lambda r:r[0]);counts[name]=counts.get(name,0)+1
                hits.append(dict(pixel=[px,py],mesh=name,face=f,point=list(p),normal=list(n),distance=d))
        views.append(dict(label=label,position=pos,target=aim,grid=[59,41],counts=counts,hits=hits))
    result=dict(result='SOURCE63_VISIBLE_SECTORS_MAPPED',pid=os.getpid(),source_sha256=q['source_sha256'],objects=objects,views=views,source_unchanged=not bpy.data.is_dirty,scope='Geometry-only59x41 source rays per camera; excludes trees/water/materials and is not native visibility evidence.')
    target=H/'visible-sector-survey.json';assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],views=[dict(label=r['label'],counts=r['counts']) for r in views],objects=objects)

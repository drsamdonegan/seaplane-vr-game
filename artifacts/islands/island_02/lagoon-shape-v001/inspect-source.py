from pathlib import Path
import bpy,numpy as np,json,hashlib,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def array(c,k,w,d=np.float32):
    a=np.empty(len(c)*w,d);c.foreach_get(k,a);return a.reshape(-1,w)
def run():
    p=ROOT/'artifacts/islands/island_02/canopy-v024/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==p.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='dabdc1180c4144ec8874b89126b108939223cada7fb3feb1ee9f969f4a8d4a81'
    rows=[]
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if not o.name.startswith('SM_Island02_'):continue
        m=o.data;v=array(m.vertices,'co',3)*[1,-1,1]
        row=dict(name=o.name,matrix=[list(x) for x in o.matrix_world],bounds=[v.min(0).tolist(),v.max(0).tolist()],vertices=len(v),triangles=len(m.polygons),materials=[x.name for x in m.materials],attributes=[(a.name,a.domain,a.data_type) for a in m.attributes],custom_normals=m.has_custom_normals)
        if 'Sector' in o.name:
            row['middle_profile']=[dict(index=i,xyz=v[72*232+i].tolist()) for i in [0,1,2,3,10,30,70,131,132,133,160,200,231]]
        rows.append(row)
    r=dict(result='SHAPE_SOURCE_INSPECTED',pid=os.getpid(),objects=len(bpy.data.objects),plants=sum(o.name.startswith('Island02_Tree_') for o in bpy.data.objects),selected=[o.name for o in bpy.context.selected_objects],rows=rows)
    (H/'inspection.json').write_text(json.dumps(r,indent=2)+'\n')
    return dict(result=r['result'],pid=r['pid'],objects=r['objects'],plants=r['plants'],meshes=[dict(name=x['name'],bounds=x['bounds'],custom_normals=x['custom_normals']) for x in rows])

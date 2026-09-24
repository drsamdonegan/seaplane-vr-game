"""Verify saved geometry stays nondegenerate in the exact exported centimetre-float32 basis."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent
def run():
    m=json.loads((H/'manifest.json').read_text());source=H/'DriftwoodCove_CliffCage.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==m['source_sha256'];rows=[]
    for row in m['records']:
        name=row['name'];d=np.load(H/(name+'.npz'));mesh=bpy.data.objects[name].data;v=np.asarray([tuple(x.co) for x in mesh.vertices],np.float32);f=np.asarray([tuple(x.vertices) for x in mesh.polygons],np.int32)
        assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles'])
        cm=v*np.array([100,-100,100],np.float32);tri=cm[f].astype(float);area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
        repeated=sum(int(np.sum(np.all(tri[:,i]==tri[:,(i+1)%3],axis=1))) for i in range(3));assert repeated==0 and area.min()>0
        rows.append(dict(name=name,triangles=len(f),minimum_native_area_cm2=float(area.min()),zero_area_triangles=int(np.sum(area==0)),repeated_triangle_corners=repeated))
    r=dict(result='CENTIMETRE_FLOAT32_PREFLIGHT_PASS',source_sha256=m['source_sha256'],meshes=rows,scope='Exact saved positions and topology after the same float32 centimetre scale used in exported expectations. Native import still requires independent correspondence verification.')
    (H/'native-preflight.json').write_text(json.dumps(r,indent=2)+'\n');return r

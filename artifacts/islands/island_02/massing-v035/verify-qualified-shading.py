"""Exact oriented native attributes against all16 qualified meshes."""
import hashlib,struct,json
from pathlib import Path
def fingerprint(N,mesh):
    result=[]
    for section in range(mesh.get_num_sections(0)):
        v,indices,n,uv,tangents=N.U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
        assert len(v)==len(n)==len(uv)==len(tangents)
        vertices=[tuple(N.xyz(a)+N.xyz(b)+[c.x,c.y]+N.xyz(t.tangent_x)+[float(t.flip_tangent_y)]) for a,b,c,t in zip(v,n,uv,tangents)]
        triangles=[]
        for i in range(0,len(indices),3):
            t=tuple(vertices[int(j)] for j in indices[i:i+3]);triangles.append(min(t,t[1:]+t[:1],t[2:]+t[:2]))
        digest=hashlib.sha256()
        for t in sorted(triangles):digest.update(struct.pack('<36f',*(x for corner in t for x in corner)))
        result.append(dict(section=section,triangles=len(triangles),oriented_triangle_attributes_sha256=digest.hexdigest()))
    return result

def verify(N):
    q=json.loads((Path(__file__).parent.with_name('shoreline-cove-v001')/'export-manifest.json').read_text())
    rows=[]
    for row in q['meshes']:
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShorelineCove_V1/'+row['native_name'])
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V35/'+row['name'])
        assert old and new
        a=fingerprint(N,old);b=fingerprint(N,new)
        assert a==b,dict(name=row['name'],qualified=a,canonical=b)
        rows.append(dict(mesh=new.get_path_name(),qualified=old.get_path_name(),bit_exact=True,sections=b))
    assert len(rows)==16
    return dict(result='QUALIFIED_NATIVE_SHADING_EXACT',meshes=rows,scope='All16 modified meshes have bit-exact oriented positions/normals/UV0/tangents/handedness. Other2 FBXs are unchanged V34 copies.')
inspect=verify

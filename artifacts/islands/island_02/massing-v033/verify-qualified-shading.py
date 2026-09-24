"""Compare actual oriented native triangle attributes with the reviewed two meshes."""
import hashlib,struct,json
from pathlib import Path

def inspect(N):
    from collections import defaultdict,Counter
    result=[]
    def triangles(mesh,section):
        v,indices,n,uv,tangents=N.U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
        vertices=[tuple(N.xyz(a)+N.xyz(b)+[c.x,c.y]+N.xyz(t.tangent_x)+[float(t.flip_tangent_y)]) for a,b,c,t in zip(v,n,uv,tangents)]
        result=defaultdict(list)
        for i in range(0,len(indices),3):
            t=tuple(vertices[int(j)] for j in indices[i:i+3]);rotations=(t,t[1:]+t[:1],t[2:]+t[:2])
            t=min(rotations,key=lambda t:tuple(x[:3] for x in t));result[tuple(x[:3] for x in t)].append(t)
        return {k:sorted(v) for k,v in result.items()}
    for suffix in ('02','03'):
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/InnerFace_V3/SM_Island02_InnerFaceV3_'+suffix)
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V33/SM_Island02_Sector_'+suffix)
        assert old.get_num_sections(0)==new.get_num_sections(0)
        for section in range(old.get_num_sections(0)):
            a=triangles(old,section);b=triangles(new,section);assert set(a)==set(b)
            count=Counter();maximum=[0.]*12;examples=[];zero_sign=Counter()
            for key in a:
                assert len(a[key])==len(b[key])
                for x,y in zip(a[key],b[key]):
                    for av,bv in zip(x,y):
                        for j,(u,v) in enumerate(zip(av,bv)):
                            if u!=v:
                                count[j]+=1;maximum[j]=max(maximum[j],abs(u-v))
                                if len(examples)<12:examples.append(dict(position=av[:3],channel=j,before=u,after=v))
                            elif struct.pack('<f',u)!=struct.pack('<f',v):zero_sign[j]+=1
            result.append(dict(suffix=suffix,section=section,triangles=sum(map(len,a.values())),differing_channels=dict(count),maximum_differences=maximum,signed_zero_differences=dict(zero_sign),examples=examples))
    return dict(result='QUALIFIED_SHADING_DIFFERENCES_INSPECTED',sections=result)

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
    observed=inspect(N)
    assert all(not r['differing_channels'] and not r['signed_zero_differences'] for r in observed['sections']),observed
    rows=[]
    for suffix in ('02','03'):
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/InnerFace_V3/SM_Island02_InnerFaceV3_'+suffix)
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V33/SM_Island02_Sector_'+suffix)
        a=fingerprint(N,old);b=fingerprint(N,new);assert a==b
        rows.append(dict(mesh=new.get_path_name(),qualified=old.get_path_name(),bit_exact=True,sections=b))
    return dict(result='QUALIFIED_NATIVE_SHADING_EXACT',meshes=rows,inspection=observed,scope='Both modified sections have bit-exact oriented positions, normals, UV0, tangents and handedness compared with the reviewed V3 meshes. Other16 FBXs are unchanged V32 copies.')

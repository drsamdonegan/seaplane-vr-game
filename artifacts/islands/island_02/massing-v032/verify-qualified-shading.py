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
    for suffix in ('03','04'):
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreCap_V2/SM_Island02_ShoreCapV2_'+suffix)
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V32/SM_Island02_Sector_'+suffix)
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
    result=[]
    observed=json.loads(json.dumps(inspect(N)))
    expected=json.loads((Path(__file__).parent/'qualified-tangent-delta.json').read_text())
    assert observed==expected,'Native triangle attributes changed from inspected delta'
    changed=[r for r in observed['sections'] if r['differing_channels']]
    assert len(changed)==1 and changed[0]['suffix']=='04' and changed[0]['section']==0
    assert changed[0]['differing_channels']=={'8':8}
    assert all(not r['signed_zero_differences'] for r in observed['sections'])
    allowed=dict(position=[11340.25390625,19295.7421875,-163.476806640625],channel=8,before=.4015747904777527,after=.3937007784843445)
    assert changed[0]['examples']==[allowed]*8
    for suffix in ('03','04'):
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreCap_V2/SM_Island02_ShoreCapV2_'+suffix)
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V32/SM_Island02_Sector_'+suffix)
        before=fingerprint(N,old);after=fingerprint(N,new)
        if suffix=='03':assert before==after
        result.append(dict(mesh=new.get_path_name(),qualified=old.get_path_name(),bit_exact=before==after,qualified_sections=before,sections=after))
    return dict(result='QUALIFIED_NATIVE_SHADING_VERIFIED',meshes=result,pinned_difference=changed[0],scope='Both meshes have exact oriented positions, normals, UV0 and handedness. One sector04 underwater vertex has the recorded one-step packed tangent-X difference at eight triangle corners. Every other tangent component is exact. No global tolerance or source normal guard changed.')

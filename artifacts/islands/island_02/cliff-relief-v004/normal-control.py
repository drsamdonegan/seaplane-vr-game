"""Compare imported V3/V4 by oriented triangle positions, preserving UV identity."""
import math

def inspect(N):
    rows=[]
    def surface(mesh,section):
        v,indices,n,uv,t=N.U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
        vertices=[(tuple(N.xyz(a)),tuple(N.xyz(b)),(c.x,c.y)) for a,b,c in zip(v,n,uv)]
        result=[]
        for i in range(0,len(indices),3):
            tri=[vertices[int(j)] for j in indices[i:i+3]]
            k=min(range(3),key=lambda k:tuple(x[0] for x in tri[k:]+tri[:k]))
            tri=tri[k:]+tri[:k]
            result.append((tuple(x[0] for x in tri),tuple(x[2] for x in tri),tuple(x[1] for x in tri)))
        return sorted(result,key=lambda x:x[:2])
    for sector in (4,5):
        a=N.U.load_asset(f'/Game/SeaplaneVR/Islands/Island02/CliffRelief_V3/SM_Island02_CliffReliefV3_Sector_{sector:02d}')
        b=N.U.load_asset(f'/Game/SeaplaneVR/Islands/Island02/CliffRelief_V4/SM_Island02_CliffReliefV4_Sector_{sector:02d}')
        assert a and b and a.get_num_sections(0)==b.get_num_sections(0)
        changed=0;corners=0;maximum=0;sum_angle=0;section_rows=[]
        for section in range(a.get_num_sections(0)):
            before=surface(a,section);after=surface(b,section);assert len(before)==len(after)
            local=0
            for x,y in zip(before,after):
                assert x[:2]==y[:2], 'Native geometry or material UVs differ in normal control'
                for nx,ny in zip(x[2],y[2]):
                    corners+=1
                    if nx!=ny:
                        local+=1;changed+=1
                        dot=sum(p*q for p,q in zip(nx,ny))/math.sqrt(sum(p*p for p in nx)*sum(p*p for p in ny))
                        angle=math.degrees(math.acos(max(-1,min(1,dot))))
                        maximum=max(maximum,angle);sum_angle+=angle
            section_rows.append(dict(section=section,triangles=len(before),changed_corner_normals=local))
        assert changed>0
        rows.append(dict(sector=sector,oriented_geometry_and_uv_exact=True,corners=corners,changed_corner_normals=changed,maximum_angle_degrees=maximum,mean_changed_angle_degrees=sum_angle/changed,sections=section_rows))
    return dict(result='NATIVE_NORMAL_CONTROL_VERIFIED',meshes=rows,scope='V3/V4 native positions, winding and material UVs identical; imported normals differ. Same lighting/materials/cameras are required for visual interpretation.')

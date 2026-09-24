"""Match every declared exported flat/smooth corner normal by exact triangle positions."""
import json,gzip,math

def verify(N,mesh,row,directory,export):
    path=directory/'native-normal-expectations.json.gz'
    assert N.sha(path)==export['normal_expectations_sha256']
    data=json.loads(gzip.decompress(path.read_bytes()))[row['name']]
    wanted={}
    for face,points,normals in zip(data['faces'],data['positions_cm'],data['normals']):
        key=tuple(sorted(tuple(v) for v in points));assert key not in wanted
        wanted[key]=(face,{tuple(v):n for v,n in zip(points,normals)})
    angles=[];matched=set();worst=[]
    for section in range(mesh.get_num_sections(0)):
        values=N.U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
        positions=[tuple(N.xyz(v)) for v in values[0]];indices=values[1];normals=[N.xyz(v) for v in values[2]]
        assert len(normals)==len(positions)
        for j in range(0,len(indices),3):
            ids=indices[j:j+3];key=tuple(sorted(positions[i] for i in ids))
            if key not in wanted:continue
            assert key not in matched;matched.add(key);face,expected=wanted[key]
            for i in ids:
                a=normals[i];b=expected[positions[i]];den=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b));assert den>.5
                angle=math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))/den))))
                angles.append(angle)
                if angle>.5:worst.append(dict(face=face,angle_deg=angle,position=positions[i],native=a,source=b))
    assert len(matched)==len(wanted),(len(matched),len(wanted))
    result=dict(result='EXPORTED_DECLARED_NORMALS_NATIVE_PASS',matched_triangles=len(matched),matched_corners=len(angles),maximum_angle_degrees=max(angles),threshold_degrees=1.,above_half_degree=worst[:20],scope='Every explicit flat and deliberately bounded-smooth source face corner against native LOD0 imported normal; no claim about other faces or final visual quality.')
    assert max(angles)<1.,result
    return result

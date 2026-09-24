"""Read-only old/new exterior normals at matching source02/03 inner boundary controls."""
from pathlib import Path
import json,math,os
def main(N,run_id):
    U=N.U;HERE=Path(__file__).parent;out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    s=getattr(U,'_island02_inner_face_v3');assert s['pid']==os.getpid()
    V=N.module('make_navigation_scene');observe=lambda:N.module('assign_production_cockpit').observe(U,V)
    V.C.equal(observe(),s['after'],'Owned preview before read-only join inspection');assert N.packages()==s['packages']
    # Host-prepared read-only coordinates are derived from pinned source arrays.
    q=json.loads((HERE/'join-controls.json').read_text());rows=[]
    def key(v):return tuple(round(c,3) for c in v)
    for phase in ('old','new'):
        targets={key(r[phase+'_cm']):r['row'] for r in q['controls']};normals={}
        for suffix in ('02','03'):
            path=('/Game/SeaplaneVR/Islands/Island02/Massing_V32/SM_Island02_Sector_'+suffix) if phase=='old' else ('/Game/SeaplaneVR/Islands/Island02/InnerFace_V3/SM_Island02_InnerFaceV3_'+suffix)
            mesh=U.load_asset(path);found={}
            for slot in range(mesh.get_num_sections(0)):
                v,f,n,uv,t=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,slot)
                for k in range(0,len(f),3):
                    ids=f[k:k+3];a,b,c=[v[i] for i in ids];ab=b-a;ac=c-a;fn=U.MathLibrary.cross_vector_vector(ab,ac)
                    mid=(a+b+c)/3;rx,ry=mid.x,mid.y-16116
                    # Unreal's imported front triangles use clockwise winding.
                    # Their Euclidean cross points opposite the shading normal.
                    if fn.x*rx+fn.y*ry<=.1*math.sqrt((fn.x**2+fn.y**2+fn.z**2)*(rx**2+ry**2)):continue
                    for i in ids:
                        match=targets.get(key([v[i].x,v[i].y,v[i].z]))
                        if match is not None:
                            normal=[n[i].x,n[i].y,n[i].z];found.setdefault(match,[]).append(dict(normal=normal,uv=[uv[i].x,uv[i].y],slot=slot))
            normals[suffix]=found
        comparison=[]
        for row in q['controls']:
            i=row['row'];sides=[normals[x].get(i,[]) for x in ('02','03')]
            if not all(sides):continue
            mean=[]
            for side in sides:
                v=[sum(x['normal'][j] for x in side)/len(side) for j in range(3)];mag=math.sqrt(sum(x*x for x in v));mean.append([x/mag for x in v])
            angle=math.degrees(math.acos(max(-1,min(1,sum(a*b for a,b in zip(*mean))))))
            comparison.append(dict(row=i,normal_angle_degrees=angle,mean_normals=mean,corners=sides))
        assert len(comparison)==len(q['controls']),(phase,len(comparison),len(q['controls']))
        rows.append(dict(phase=phase,controls=comparison,maximum_angle_degrees=max(r['normal_angle_degrees'] for r in comparison)))
    V.C.equal(observe(),s['after'],'Read-only join inspection preserves preview');assert N.packages()==s['packages']
    report=dict(result='INNER_FACE_SHARED_NORMALS_INSPECTED',pid=os.getpid(),rows=rows,helper_sha256=N.sha(Path(__file__)),controls_sha256=N.sha(HERE/'join-controls.json'))
    N.write(out/'result.json',report);return json.dumps({k:v for k,v in report.items() if k!='rows'}|dict(maximum_angles={r['phase']:r['maximum_angle_degrees'] for r in rows}))

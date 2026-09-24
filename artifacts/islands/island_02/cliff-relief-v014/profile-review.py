"""Blender MCP: first-hit cross-sections of the saved V12 and V14 solids."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=Path(__file__).parent
def run():
    source=S/'DriftwoodCove_CliffRelief.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    rows=[]
    for folder in (S.with_name('cliff-relief-v013'),S):
        trees=[]
        for i in (4,5):
            name=f'SM_Island02_Sector_{i:02d}';d=np.load(folder/(name+'.npz'))
            trees.append((name,BVHTree.FromPolygons([Vector(v) for v in d['blender_vertices_m']],d['triangles'].tolist(),all_triangles=True)))
        profiles=[]
        for y in (174.,187.,201.):
            samples=[]
            for z in np.arange(8.,30.0001,.05):
                hits=[]
                for name,tree in trees:
                    point,normal,face,distance=tree.ray_cast(Vector((0,-y,z)),Vector((1,0,0)),120)
                    if point is not None:hits.append((distance,name,point,normal,face))
                assert hits,(folder,y,z)
                distance,name,point,normal,face=min(hits,key=lambda x:x[0])
                samples.append(dict(z_m=float(z),x_m=float(point.x),mesh=name,face=int(face),normal=list(normal),face_tilt_from_vertical_deg=math.degrees(math.asin(min(1,abs(normal.z))))))
            tilt=np.array([s['face_tilt_from_vertical_deg'] for s in samples]);xx=np.array([s['x_m'] for s in samples]);spans=[float(np.ptp(xx[j:j+21])) for j in range(0,len(xx)-20,20)]
            profiles.append(dict(local_y_m=y,samples=samples,face_tilt_percentiles_deg=np.percentile(tilt,[50,75,90,95,100]).tolist(),fraction_sampled_faces_tilt_above45deg=float((tilt>45).mean()),one_m_window_horizontal_span_percentiles_m=np.percentile(spans,[10,50,90]).tolist()))
        rows.append(dict(revision=folder.name,source_sha256=hashlib.sha256((folder/'DriftwoodCove_CliffRelief.blend').read_bytes()).hexdigest(),profiles=profiles))
    r=dict(result='SAVED_GEOMETRIC_PROFILE_COMPARISON',scope='Finite +X first hits on the two pilot solids at local Y=174/187/201m, Z=8..30m in 0.05m steps. Geometric triangle normals, not shading normals. 1m-window spans include broad cliff slope and are not isolated bed depths. Does not establish appearance or global collision.',revisions=rows)
    (S/'profile-review.json').write_text(json.dumps(r,indent=2)+'\n')
    return dict(result=r['result'],profiles=[dict(revision=row['revision'],profiles=[{k:v for k,v in p.items() if k!='samples'} for p in row['profiles']]) for row in rows])

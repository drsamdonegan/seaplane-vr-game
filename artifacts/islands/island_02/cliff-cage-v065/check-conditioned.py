"""Check float32 proposed surfaces and actual root support after volume refinement."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,gc
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty
    assert not (H/'conditioned-geometry-review.json').exists()
    started=time.monotonic();d=np.load(H/'conditioned-union.npz');v=d['vertices'].astype(np.float32);ref=d['reference_vertices'].astype(np.float32);f=d['triangles'];parent=d['source_faces'];bary=d['source_barycentric'];ranges=json.loads((H/'source-face-ranges.json').read_text())['records'];rows=[];trees=[]
    for rec in ranges:
        name=rec['name'];start=rec['source_face_start'];mask=(parent>=start)&(parent<start+rec['source_face_count']);faces=f[mask];used,inv=np.unique(faces,return_inverse=True);local=inv.reshape(-1,3);coords=v[used];reference=ref[used];changed=bool(np.any(coords!=reference))
        original=np.load(H/('base-'+name+'.npz'))
        if not changed:
            coords=original['vertices'];reference=coords;local=original['triangles']
        else:
            np.savez_compressed(H/('conditioned-'+name+'.npz'),vertices=coords,reference_vertices=reference,triangles=local,source_faces=parent[mask]-start,source_barycentric=bary[mask].astype(np.float32))
        p=coords[local].astype(float);areas=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
        cm=(coords*np.array([100,-100,100],np.float32))[local].astype(float);cmarea=np.linalg.norm(np.cross(cm[:,1]-cm[:,0],cm[:,2]-cm[:,0]),axis=1)*.5
        rows.append(dict(name=name,changed=changed,vertices=coords,reference=reference,triangles=local,source_precision_failures=np.flatnonzero(areas<=1e-10).tolist(),native_collapsed_faces=np.flatnonzero(cmarea<=0).tolist(),minimum_source_area_m2=float(areas.min()),minimum_native_area_cm2=float(cmarea.min())))
        trees.append((name,BVHTree.FromPolygons([Vector(p) for p in coords],local.tolist(),all_triangles=True)))
    plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];distribution=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution'];roots=[]
    def ground(x,y):
        hits=[]
        for name,tree in trees:
            p,n,face,dist=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
            if p is not None:hits.append((p.z,n.z,name))
        return max(hits) if hits else None
    for plant in plants:
        x,y,z=plant['location_m'];hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in [(.3,0),(-.3,0),(0,.3),(0,-.3)]];relief=max(p[0] for p in feet)-min(p[0] for p in feet) if all(feet) else None
        good=bool(hit and all(feet) and hit[0]>=distribution['minimum_height_m'] and hit[1]>=distribution['minimum_normal_z'] and abs(hit[0]-plant['ground_z_m'])<.0001 and relief<=distribution['maximum_root_relief_m'])
        roots.append(dict(id=plant['id'],hit=hit,relief_m=relief,passed=good))
    write('conditioned-root-review.json',dict(result='CONDITIONED_VOLUME65_ROOT_CHECK',roots=roots,failed=[r for r in roots if not r['passed']]))
    trees.clear();gc.collect();by_name={r['name']:r for r in rows};units=[[by_name['SM_Island02_Sector_04'],by_name['SM_Island02_Sector_05']]]+[[r] for r in rows if r['changed'] and r['name'] not in ['SM_Island02_Sector_04','SM_Island02_Sector_05']]
    screen=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'];topology=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'];checks=[]
    for group in units:
        points=[];faces=[];offset=0
        for row in group:
            used,inv=np.unique(row['triangles'],return_inverse=True);points.append(row['vertices'][used]);faces.append(inv.reshape(-1,3)+offset);offset+=len(used)
        vv,inv=np.unique(np.concatenate(points),axis=0,return_inverse=True);ff=inv[np.concatenate(faces)];top=topology(ff)
        write('conditioned-check-progress.json',dict(pid=os.getpid(),current=[r['name'] for r in group],completed=checks,elapsed=time.monotonic()-started))
        hits,tested=screen(vv,ff)
        checks.append(dict(names=[r['name'] for r in group],vertices=len(vv),triangles=len(ff),topology=top,proper_intersections=hits,nonadjacent_pairs_tested=tested))
    reportrows=[{k:value for k,value in row.items() if k not in ['vertices','reference','triangles']}|dict(vertices=len(row['vertices']),triangles=len(row['triangles'])) for row in rows]
    good=all(not r['source_precision_failures'] and not r['native_collapsed_faces'] for r in rows) and all(not r['proper_intersections'] and not r['topology']['not_two'] and not r['topology']['bad_winding'] for r in checks) and all(r['passed'] for r in roots)
    result=dict(result='CONDITIONED_VOLUME65_SOURCE_GEOMETRY_PASS' if good else 'CONDITIONED_VOLUME65_SOURCE_GEOMETRY_REJECTED',pid=os.getpid(),records=reportrows,units=checks,root_count=len(roots),failed_root_count=sum(not r['passed'] for r in roots),source63_clean=not bpy.data.is_dirty,source_saved=False,native_accepted=False,elapsed=time.monotonic()-started,scope='Float32 source/native-centimetre areas, within-unit finite proper-crossing screen and822 actual source root controls. Global volume monotonicity does not waive quantization, source topology, normals, contact or native checks.')
    write('conditioned-geometry-review.json',result)
    return {k:value for k,value in result.items() if k not in ['records','units']}|dict(changed=[r['name'] for r in rows if r['changed']],precision_failures=sum(len(r['source_precision_failures']) for r in rows),native_collapses=sum(len(r['native_collapsed_faces']) for r in rows),units=[dict(names=r['names'],topology=r['topology'],crossings=len(r['proper_intersections'])) for r in checks])

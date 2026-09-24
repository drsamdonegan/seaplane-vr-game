"""Localized affine relaxation of measured fold groups in blended faces.

Original vertices, Z, full-weight cage surfaces, caps and UVs stay fixed. Only
inserted transition vertices near actual confirmed crossings may move in XY.
"""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent;OLD=H.with_name('cliff-cage-v018')
def build(radius=.45,repair_cap=False):
    q=json.loads((OLD/'config.json').read_text());e=runpy.run_path(str(OLD/'evaluator.py'));crossings=json.loads((OLD/'crossing-diagnosis.json').read_text());result={};reports=[]
    for row in crossings['records']:
        d=dict(np.load(OLD/(row['name']+'.npz')));v=d['blender_vertices_m'].astype(float);ref=d['before_vertices'];f=d['triangles'];p=d['parent_faces'];coarse=d['before_triangles'];original=int(d['original_vertex_count']);cap=int(d['common_cap_face_count']);diag=e['diagnostic'](q,ref,d['top_values'],d['stable_chart']);centres=[]
        for hit in row['records']:
            if any(hit['cap']):continue
            center=np.array([a['point'] for a in hit['hits']]).mean(axis=0)
            if all(np.linalg.norm(center-c)>.2 for c in centres):centres.append(center)
        distance=np.min([np.linalg.norm(v-center,axis=1) for center in centres],axis=0);alpha=1-e['smooth'](.10,radius,distance)
        alpha[:original]=0;alpha[diag['weight']>.999999]=0;alpha[np.unique(f[-cap:])]=0
        # First referencing noncap face determines original parent; shared edges
        # have the same affine value on either side. Keep unused bookkeeping fixed.
        used,first=np.unique(f[:-cap].ravel(),return_index=True);parent=np.full(len(v),-1,np.int32);parent[used]=p[first//3];alpha[parent<0]=0;ids=np.flatnonzero(alpha>0)
        cf=coarse[parent[ids]];basis=ref[cf];delta=ref[ids]-basis[:,0];a=basis[:,1]-basis[:,0];b=basis[:,2]-basis[:,0];aa=np.einsum('ij,ij->i',a,a);ab=np.einsum('ij,ij->i',a,b);bb=np.einsum('ij,ij->i',b,b);det=aa*bb-ab*ab;da=np.einsum('ij,ij->i',delta,a);db=np.einsum('ij,ij->i',delta,b);s=(da*bb-db*ab)/det;t=(db*aa-da*ab)/det;weights=np.c_[1-s-t,s,t]
        reference_fit=np.einsum('ij,ijk->ik',weights,basis);assert np.max(abs(reference_fit-ref[ids]))<1e-5 and weights.min()>-1e-3 and weights.max()<1.001
        target=np.einsum('ij,ijk->ik',weights,v[cf]);new=v.copy();new[ids,:2]+=(target[:,:2]-v[ids,:2])*alpha[ids,None];new=new.astype(np.float32)
        assert np.array_equal(new[:original],d['blender_vertices_m'][:original]) and np.array_equal(new[:,2],d['blender_vertices_m'][:,2]);assert np.array_equal(new[np.unique(f[-cap:])],d['blender_vertices_m'][np.unique(f[-cap:])])
        moved=np.any(new!=d['blender_vertices_m'],axis=1);assert not np.any(moved&(diag['weight']>.999999));maximum=float(np.linalg.norm(new-v,axis=1).max());assert maximum<.10
        report=dict(name=row['name'],centres=[x.tolist() for x in centres],outer_radius_m=radius,inner_radius_m=.10,moved_inserted_vertices=int(moved.sum()),maximum_adjustment_m=maximum,maximum_reference_interpolation_error_m=float(np.max(abs(reference_fit-ref[ids]))),all_original_vertices_exact=True,all_z_exact=True,full_weight_cage_exact=True,all_caps_exact=True,uvs_unchanged=True)
        d['blender_vertices_m']=new;result[row['name']]=d;reports.append(report)
    if repair_cap:
        repair=runpy.run_path(str(H/'repair-cap-diagonal.py'))['run']
        for name in result:
            result[name],report=repair(result[name],name);reports.append(report)
    return result,reports

def run(radius=.45,repair_cap=False):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import intersect_ray_tri
    source=OLD/'DriftwoodCove_CliffCage.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    ds,reports=build(radius,repair_cap);rows=[]
    for name,d in ds.items():
        v=d['blender_vertices_m'];f=d['triangles'];changed=np.any(v!=d['before_vertices'],axis=1);outside=~np.any(changed[f],axis=1);outside[-int(d['common_cap_face_count']):]=False
        vec=[Vector(x) for x in v];tree=BVHTree.FromPolygons(vec,f.tolist(),all_triangles=True);pairs=tree.overlap(tree);hits=[];tested=0
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
                if direction.length_squared<1e-16:continue
                point=intersect_ray_tri(*tri,direction,start,True)
                if point is not None and 1e-5<(point-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        for i,j in pairs:
            if i>=j or (outside[i] and outside[j]) or any(x in f[j] for x in f[i]):continue
            tested+=1
            if crosses(i,j) or crosses(j,i):hits.append([int(i),int(j)])
        xyz=v.astype(float);areas=np.linalg.norm(np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]),axis=1)*.5
        rows.append(dict(name=name,proper_intersections=hits,nonadjacent_pairs_tested=tested,minimum_area_m2=float(areas.min())))
    r=dict(result='LOCAL_TRANSITION_REPAIR_ARRAY_SCREEN',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),repairs=reports,geometry=rows,scene_unchanged=True)
    (H/('coupled-repair-screen.json' if repair_cap else 'local-repair-screen.json')).write_text(json.dumps(r,indent=2)+'\n');return r

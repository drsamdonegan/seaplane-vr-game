"""Identical constrained cap topology for the two refined, deformed pilot sections."""
from pathlib import Path
import numpy as np,runpy,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent

def masks(name,f):
    history=np.load(H.with_name('lagoon-shape-v002')/(name+'.npz'))
    xy=history['before_vertices'][:,:2].astype(float)*[1,-1]-[0,161.16];angle=np.arctan2(xy[:,1],xy[:,0]);out=[]
    for col in (0,144):
        at=abs(np.arctan2(np.sin(angle-angle[col*232]),np.cos(angle-angle[col*232])))<1e-6
        mask=np.all(at[history['before_triangles']],axis=1);assert mask.sum()==232;out.append(mask)
    return out

def ring(f):
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);edge,count=np.unique(edges,axis=0,return_counts=True)
    return np.array(runpy.run_path(str(H.with_name('lagoon-wall-v003')/'rebuild-caps.py'))['ring'](edge[count==1].tolist()),np.int32)

def run(rows,q,evaluate):
    lib=runpy.run_path(str(H.with_name('cliff-closure-v001')/'author.py'))
    centre=np.array(q['centre_xy_m']);boundaries=[]
    for row in rows:
        d=row['refined'];f=d['triangles'];mask=row['shared_mask'][d['parents']];b=ring(f[mask]);v=d['vertices']
        revised=evaluate(d['chart'][b],d['reference_vertices'][b].astype(float),d['top'][b],return_chart=True)
        # Unmoved perimeter portions must retain their original stable chart.
        unchanged=np.all(v[b]==d['reference_vertices'][b],axis=1);revised[unchanged]=d['chart'][b][unchanged]
        # Parameterize the actual new boundary, not its obsolete radial coordinates.
        # The harmonic fill then preserves this planar projection exactly.
        direction=d['chart'][b[0],:2]*[1,-1]-centre;direction/=np.linalg.norm(direction)
        poly=np.c_[(v[b,:2]*[1,-1]-centre)@direction,v[b,2]]
        if np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))<0:b=b[::-1];poly=poly[::-1]
        start=int(np.lexsort((poly[:,1],poly[:,0]))[0]);boundaries.append((np.roll(b,-start),np.roll(poly,-start,axis=0),mask))
    b,poly,mask=boundaries[0];master=rows[0]['refined'];v=master['vertices']
    keys={v[i].tobytes():j for j,i in enumerate(b)};assert len(keys)==len(b)
    other=rows[1]['refined']['vertices'];ob,op,om=boundaries[1]
    assert set(keys)=={other[i].tobytes() for i in ob},'Refined shared perimeter differs'
    for i,p in zip(ob,op):assert np.max(abs(p-poly[keys[other[i].tobytes()]]))<1e-6
    step=q['closure']['interior_spacing_m'];x,y=np.meshgrid(np.arange(np.ceil(poly[:,0].min()/step)*step,poly[:,0].max(),step),np.arange(np.ceil(poly[:,1].min()/step)*step,poly[:,1].max(),step))
    points=np.c_[x.ravel(),y.ravel()];points=points[lib['inside'](points,poly)];clearance=np.full(len(points),np.inf)
    for a,z in zip(poly,np.roll(poly,-1,axis=0)):
        delta=z-a;t=np.clip(((points-a)*delta).sum(1)/np.dot(delta,delta),0,1);clearance=np.minimum(clearance,np.linalg.norm(points-a-t[:,None]*delta,axis=1))
    points=points[clearance>.12*step];coords=np.concatenate([poly,points])
    cv,ce,cf,orig,unused,regions=delaunay_2d_cdt([Vector(p) for p in coords],[],[list(range(len(poly)))],0,1e-7,True)
    assert len(cv)==len(coords) and all(len(ids)==1 for ids in orig)
    mapping=np.array([ids[0] for ids in orig]);tri=mapping[np.array([f for f,ids in zip(cf,regions) if 0 in ids],np.int32)]
    assert set(np.unique(tri))==set(range(len(coords)))
    raw=master['chart'][b[0],:2]*[1,-1]-centre;theta=np.arctan2(raw[1],raw[0])
    compose=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform'];config=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text())
    chart=np.c_[centre[0]+np.cos(theta)*coords[:,0],centre[1]+np.sin(theta)*coords[:,0],coords[:,1]]
    initial=compose(chart,config)*[1,-1,1];initial[:,2]=coords[:,1];initial[:len(poly)]=v[b]
    solved,solver=lib['harmonic'](coords,tri,initial,len(poly),q['closure']['harmonic_residual_limit_m']);assert np.max(abs(solved[:,2]-coords[:,1]))<1e-6
    capv=solved.astype(np.float32);capv[:len(poly)]=v[b]
    radial=((capv[:,:2]*[1,-1]-centre)*[np.cos(theta),np.sin(theta)]).sum(1);actual=np.c_[radial,capv[:,2]]
    def area(p):
        a=p[tri[:,1]]-p[tri[:,0]];b=p[tri[:,2]]-p[tri[:,0]];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    assert np.all(area(actual)*area(coords)>0),'Shared cap projection folded'
    paired=[];normals=[]
    for row,(b,poly,mask) in zip(rows,boundaries):
        d=row['refined'];v=d['vertices'];f=d['triangles'];ids_by_key={keys[v[i].tobytes()]:int(i) for i in b}
        ids=np.r_[[ids_by_key[i] for i in range(len(poly))],np.arange(len(v),len(v)+len(points))];nf=ids[tri];nv=np.concatenate([v,capv[len(poly):]])
        oldnormal=np.cross(v[f[mask,1]]-v[f[mask,0]],v[f[mask,2]]-v[f[mask,0]]).sum(0)
        newnormal=np.cross(nv[nf[:,1]]-nv[nf[:,0]],nv[nf[:,2]]-nv[nf[:,0]]).sum(0)
        if np.dot(oldnormal,newnormal)<0:nf=nf[:,[0,2,1]]
        paired.append({tuple(sorted(nv[i].tobytes() for i in t)) for t in nf});normals.append(np.cross(nv[nf[:,1]]-nv[nf[:,0]],nv[nf[:,2]]-nv[nf[:,0]]).sum(0))
        coord_by_id={int(i):coords[j] for j,i in enumerate(ids)};cuv=np.array([[coord_by_id[int(i)]/8 for i in t] for t in nf],np.float32)
        parent=d['parents'];assert len(set(row['roles'][parent[mask]]))==1
        row['final']=dict(vertices=nv,triangles=np.concatenate([f[~mask],nf]),uv=np.concatenate([d['uv'][~mask],cuv]),parents=np.r_[parent[~mask],np.full(len(nf),parent[mask][0],np.int32)],reference_vertices=np.concatenate([d['reference_vertices'],capv[len(poly):]]),common_cap_vertex_ids=ids,common_cap_face_count=len(nf),cap_added_vertices=len(points),cap_boundary_count=len(poly))
        assert np.array_equal(row['final']['triangles'][:(~mask).sum()],f[~mask])
        assert np.array_equal(row['final']['uv'][:(~mask).sum()],d['uv'][~mask])
    assert paired[0]==paired[1] and np.dot(*normals)<0
    return dict(exact_shared_cap_faces=len(paired[0]),exact_shared_boundary_vertices=len(keys),solver=solver,minimum_projected_double_area_m2=float(abs(area(actual)).min()),cap_added_vertices_per_mesh=len(points))

"""Anisotropic fracture network with exact shared Voronoi vertex provenance."""
from pathlib import Path
import numpy as np, json, hashlib, math
H=Path(__file__).parent; R=Path('C:/Users/User/Desktop/seaplane-vr-game')

def build():
    q=json.loads((H/'config.json').read_text()); cfg=q['network']; p=R/q['base_cage']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==q['base_cage_sha256']
    d=np.load(p); bv=d['control_vertices_m']; bf=d['control_triangles']; bc=d['control_coordinates']
    rng=np.random.default_rng(cfg['seed'])
    def sample(points):
        points=np.asarray(points); out=np.zeros((len(points),3)); owner=np.full(len(points),-1)
        for k,tri in enumerate(bf):
            c=bc[tri]; b=(points-c[0])@np.linalg.inv(np.stack((c[1]-c[0],c[2]-c[0]),axis=1)).T
            ids=np.flatnonzero((owner<0)&(b[:,0]>=-1e-8)&(b[:,1]>=-1e-8)&(b.sum(1)<=1+1e-8)); bb=b[ids]
            out[ids]=(1-bb.sum(1))[:,None]*bv[tri[0]]+bb[:,0,None]*bv[tri[1]]+bb[:,1,None]*bv[tri[2]];owner[ids]=k
        assert np.all(owner>=0),points[owner<0];return out
    umin,umax=cfg['u_range_m']; zmin,zmax=cfg['z_range_m']
    levels=[zmin]
    while levels[-1]<zmax:
        span=cfg['large_bed_height_m'] if rng.random()<cfg['large_bed_probability'] else cfg['bed_height_m']
        levels.append(min(zmax,levels[-1]+rng.uniform(*span)))
    if levels[-1]-levels[-2]<.3:levels.pop(-2)
    levels=np.array(levels); heights=np.diff(levels); nr=len(heights)
    knots=np.linspace(umin,umax,math.ceil((umax-umin)/cfg['edge_sample_spacing_m'])+1)
    bed_z=[]
    # Whole-bed dip changes slowly across U, shared by adjoining cells. Small
    # independent wander is bounded by BOTH adjacent thicknesses, not a global cap.
    for j,z in enumerate(levels):
        limit=min(heights[max(0,j-1)],heights[min(j,nr-1)])*cfg['edge_wander_fraction']
        bed_z.append(z+.12*np.sin(knots*.16)+rng.uniform(-limit,limit,len(knots)))
    bed_z=np.array(bed_z); assert np.all(np.diff(bed_z,axis=0)>.05)
    def edge(j,u):return np.interp(u,knots,bed_z[j])
    # Each row has its own joints; lower and upper endpoints lean independently.
    joints=[]
    for j in range(nr):
        cuts=[umin]
        while cuts[-1]<umax:
            width=rng.uniform(*cfg['cell_width_m'])
            if rng.random()<cfg['long_cell_probability']:width*=cfg['long_cell_multiplier']
            cuts.append(min(umax,cuts[-1]+width))
        if cuts[-1]-cuts[-2]<.6:cuts.pop(-2)
        cuts=np.array(cuts); minspan=np.minimum(np.diff(cuts)[:-1],np.diff(cuts)[1:])
        lower=cuts.copy();upper=cuts.copy()
        lower[1:-1]+=rng.uniform(-1,1,len(minspan))*minspan*cfg['joint_slant_fraction']
        upper[1:-1]+=rng.uniform(-1,1,len(minspan))*minspan*cfg['joint_slant_fraction']
        joints.append((lower,upper))
    seeds=[];rows=[]
    for j,(lower,upper) in enumerate(joints):
        for i in range(len(lower)-1):
            u=(lower[i]+lower[i+1]+upper[i]+upper[i+1])*.25
            z=(edge(j,u)+edge(j+1,u))*.5+rng.uniform(-1,1)*heights[j]*cfg['vertical_seed_jitter_fraction']
            seeds.append([u,z]);rows.append(j)
    seeds=np.array(seeds);scale=np.array(cfg['voronoi_scale_m']);sites=seeds/scale
    lo=np.array([umin,zmin])/scale;hi=np.array([umax,zmax])/scale
    box=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]])
    def clip(poly,normal,offset):
        distance=poly@normal-offset;out=[]
        for a in range(len(poly)):
            b=(a+1)%len(poly);da=distance[a];db=distance[b]
            if da<=0:out.append(poly[a])
            if (da<=0)!=(db<=0):out.append(poly[a]+(poly[b]-poly[a])*(da/(da-db)))
        assert len(out)>=3
        return np.array(out)
    polygons=[];vertex_keys=[];canonical={};maximum_shared_coordinate_error=0.
    for ci,site in enumerate(sites):
        normals=sites-site;offsets=(np.sum(sites*sites,axis=1)-site@site)*.5
        order=np.argsort(np.sum(normals*normals,axis=1))[1:41];poly=box.copy()
        for other in order:poly=clip(poly,normals[other],offsets[other])
        # Confirm the local neighbour search against ALL sites; clip any farther
        # active planes rather than silently truncating the Voronoi diagram.
        extra=np.flatnonzero(np.max(poly@normals.T-offsets,axis=0)>1e-9)
        for other in extra:
            assert other!=ci;poly=clip(poly,normals[other],offsets[other])
        assert np.max(poly@normals.T-offsets)<1e-8
        indices=[];clean=[]
        for point in poly:
            active=np.flatnonzero(abs(point@normals.T-offsets)<1e-8)
            bounds=[]
            for axis in range(2):
                for side,value in enumerate((lo[axis],hi[axis])):
                    if abs(point[axis]-value)<1e-8:bounds.append((axis,side))
            key=(tuple(sorted(set(active.tolist()+[ci]))),tuple(bounds))
            # Recompute shared positions from canonical incident-site identities,
            # avoiding independent rounding of each polygon's clip intersections.
            if key not in canonical:
                members,boundaries=key;anchor=sites[members[0]];eq=[];rhs=[]
                for other in members[1:]:eq.append(sites[other]-anchor);rhs.append((sites[other]@sites[other]-anchor@anchor)*.5)
                for axis,side in boundaries:
                    n=np.zeros(2);n[axis]=1;eq.append(n);rhs.append((lo,hi)[side][axis])
                eq=np.array(eq);rhs=np.array(rhs);assert len(eq)>=2
                pos=np.linalg.solve(eq[:2],rhs[:2]);assert np.max(abs(eq@pos-rhs))<1e-7
                canonical[key]=pos
            maximum_shared_coordinate_error=max(maximum_shared_coordinate_error,float(np.linalg.norm(point-canonical[key])))
            assert np.linalg.norm(point-canonical[key])<1e-7
            if not indices or key!=indices[-1]:indices.append(key);clean.append(canonical[key]*scale)
        if indices[0]==indices[-1]:indices.pop();clean.pop()
        assert len(indices)>=3
        polygons.append(np.array(clean));vertex_keys.append(indices)
    # Physical Y is a single monotonic chart mapping, including explicit macro
    # breakpoints. All front positions satisfy one physical X=aY+bZ+c plane.
    yu=np.unique(bc[:,0]); yv=sample(np.c_[yu,np.full(len(yu),25.)])[:,1]
    assert np.all(np.diff(yv)<0)
    def y_at(u):return np.interp(u,yu,yv)
    outer=[];outer_c=[];registry={};incident=[];cells=[]
    def vertex(pt,key):
        if key not in registry:
            registry[key]=len(outer);outer.append([0,y_at(pt[0]),pt[1]]);outer_c.append(pt);incident.append([])
        return registry[key]
    minimum_chart_fan=float('inf')
    bed_depth=rng.uniform(*cfg['bed_depth_range_m'],nr)
    for ci,polygon in enumerate(polygons):
            j=rows[ci];centre=polygon.mean(0)
            a=polygon-centre;b=np.roll(a,-1,axis=0);signed=a[:,0]*b[:,1]-a[:,1]*b[:,0]
            minimum_chart_fan=min(minimum_chart_fan,float(signed.min()))
            assert np.all(signed>1e-9),dict(row=j,cell=ci,minimum=float(signed.min()))
            eps=.08;ss=sample([centre,centre+[eps,0],centre+[-eps,0],centre+[0,eps],centre+[0,-eps]])
            yaw=(ss[1,0]-ss[2,0])/(y_at(centre[0]+eps)-y_at(centre[0]-eps))+rng.uniform(-cfg['yaw_variation'],cfg['yaw_variation'])
            lean=(ss[3,0]-ss[4,0])/(2*eps)+rng.uniform(-cfg['lean_variation'],cfg['lean_variation'])
            x=ss[0,0]+bed_depth[j]+rng.uniform(*cfg['cell_depth_range_m'])+.13*math.sin(centre[0]*.25+centre[1]*.2)
            plane=np.array([yaw,lean,x-yaw*y_at(centre[0])-lean*centre[1]])
            indices=[vertex(pt,key) for pt,key in zip(polygon,vertex_keys[ci])]
            cell=dict(row=j,ids=indices,centre=centre,plane=plane,inset=rng.uniform(*cfg['inset_fraction']))
            index=len(cells);cells.append(cell)
            for k in indices:incident[k].append(index)
    vertices=np.asarray(outer); chart=np.asarray(outer_c)
    for i,owners in enumerate(incident):
        x=[np.dot(cells[k]['plane'],[vertices[i,1],vertices[i,2],1]) for k in owners]
        vertices[i,0]=max(x)+rng.uniform(*cfg['seam_recess_m'])
    verts=vertices.tolist();coords=chart.tolist();faces=[];face_cell=[];front=[]
    def face(tri,owner,is_front):faces.append(tri);face_cell.append(owner);front.append(is_front)
    for ci,cell in enumerate(cells):
        ids=cell['ids'];polygon=chart[ids];centre=cell['centre'];plane=cell['plane'];inner=polygon*(1-cell['inset'])+centre*cell['inset']
        centerid=len(verts);y=y_at(centre[0]);verts.append([np.dot(plane,[y,centre[1],1]),y,centre[1]]);coords.append(centre.tolist())
        start=len(verts)
        for point in inner:
            y=y_at(point[0]);verts.append([np.dot(plane,[y,point[1],1]),y,point[1]]);coords.append(point.tolist())
        for k in range(len(ids)):
            nxt=(k+1)%len(ids);a=ids[k];b=ids[nxt];c=start+nxt;dd=start+k
            face((a,b,c),ci,False);face((a,c,dd),ci,False);face((centerid,dd,c),ci,True)
    verts=np.array(verts);coords=np.array(coords);faces=np.array(faces,np.int32);front=np.array(front,bool);face_cell=np.array(face_cell,np.int32)
    tri=coords[faces];signed=np.linalg.det(np.stack((tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=-1));assert np.all(signed>0)
    edges=np.sort(np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1);unique,counts=np.unique(edges,axis=0,return_counts=True);assert counts.max()==2
    boundary=unique[counts==1];points=coords[boundary].mean(1)
    boundary_ok=np.isclose(points[:,0],umin)|np.isclose(points[:,0],umax)
    # Only the first/last bed edges and chart side endpoints may be open.
    for n,(a,b) in enumerate(boundary):
        pa,pb=coords[a],coords[b]
        boundary_ok[n]|=(abs(pa[1]-zmin)<1e-9 and abs(pb[1]-zmin)<1e-9) or (abs(pa[1]-zmax)<1e-9 and abs(pb[1]-zmax)<1e-9)
    assert boundary_ok.all(),boundary[~boundary_ok]
    xyz=verts.astype(np.float32).astype(float);cr=np.cross(xyz[faces[:,1]]-xyz[faces[:,0]],xyz[faces[:,2]]-xyz[faces[:,0]]);areas=np.linalg.norm(cr,axis=1)*.5
    assert areas.min()>1e-10
    planes=np.array([c['plane'] for c in cells]);errors=[]
    for ci,cell in enumerate(cells):
        ids=np.unique(faces[front&(face_cell==ci)]);p=verts[ids];errors.extend(abs(p[:,0]-(p[:,1]*planes[ci,0]+p[:,2]*planes[ci,1]+planes[ci,2])))
    assert max(errors)<1e-10
    # Disk Euler characteristic plus oriented paired half-edges, no internal holes.
    assert len(verts)-len(unique)+len(faces)==1
    directed=np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]));assert len(np.unique(directed,axis=0))==len(directed)
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=verts,control_coordinates=coords,control_triangles=faces,front_face=front,face_cell=face_cell,cell_planes=planes,z_m=d['z_m'],boundaries_u_m=d['boundaries_u_m'])
    result=dict(result='CONNECTED_VORONOI_FRACTURE_CELLS_BUILT',vertices=len(verts),triangles=len(faces),cells=len(cells),beds=nr,front_triangles=int(front.sum()),boundary_edges=len(boundary),internal_edges=int((counts==2).sum()),euler_characteristic=1,oriented_conforming_network=True,maximum_shared_coordinate_error_m=maximum_shared_coordinate_error,minimum_chart_fan_area2=minimum_chart_fan,minimum_float32_triangle_area_m2=float(areas.min()),maximum_front_plane_residual_m=float(max(errors)),scope='Open unfitted connected control disk only; source shape study. Not production terrain, native, roots, routes, closed shell, motion or performance acceptance.',face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest())
    (H/'prototype-build.json').write_text(json.dumps(result,indent=2)+'\n');return result

"""Shared weathered edges and explicitly clipped planar fractures on primary cells."""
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
    # Build each shared edge ONCE. Add weathered outline knots, respecting both
    # adjacent cells' star kernels, so no displaced edge crosses a neighbour.
    centres=[poly.mean(0) for poly in polygons];edge_map={}
    for ci,(poly,keys) in enumerate(zip(polygons,vertex_keys)):
        for k,a in enumerate(keys):
            b=keys[(k+1)%len(keys)];pair=tuple(sorted((a,b),key=repr))
            edge_map.setdefault(pair,[]).append(ci)
    edges_expanded={};maximum_weathered_offset=0.;clamped_edges=0
    for pair,owners in edge_map.items():
        pa=canonical[pair[0]]*scale;pb=canonical[pair[1]]*scale;delta=pb-pa;length=float(np.linalg.norm(delta));count=max(1,math.ceil(length/cfg['weathered_edge_step_m']))
        t=np.linspace(0,1,count+1);base=pa+t[:,None]*delta;perp=np.array([-delta[1],delta[0]])/length
        amplitude=min(cfg['weathered_edge_offset_m'],length*.1) if len(owners)==2 else 0.
        random=rng.uniform(-1,1,len(t));random[[0,-1]]=0
        signs=[np.sign(delta[0]*(centres[ci]-pa)[1]-delta[1]*(centres[ci]-pa)[0]) for ci in owners]
        for attempt in range(21):
            points=base+(random*amplitude)[:,None]*perp;seg=np.diff(points,axis=0);valid=True
            for ci,sign in zip(owners,signs):
                to=centres[ci]-points[:-1];cross=seg[:,0]*to[:,1]-seg[:,1]*to[:,0]
                valid &= np.all(cross*sign>1e-9)
            if valid:break
            amplitude*=.5
        assert valid
        clamped_edges+=int(attempt>0);maximum_weathered_offset=max(maximum_weathered_offset,float(abs(random*amplitude).max()))
        keys=[pair[0]]+[('edge',repr(pair),k) for k in range(1,count)]+[pair[1]]
        edges_expanded[pair]=(points,keys)
    expanded_polygons=[];expanded_keys=[]
    for poly,keys in zip(polygons,vertex_keys):
        new=[];new_keys=[]
        for k,a in enumerate(keys):
            b=keys[(k+1)%len(keys)];pair=tuple(sorted((a,b),key=repr));points,part_keys=edges_expanded[pair]
            if pair[0]!=a:points=points[::-1];part_keys=part_keys[::-1]
            new.extend(points[:-1]);new_keys.extend(part_keys[:-1])
        expanded_polygons.append(np.array(new));expanded_keys.append(new_keys)
    polygons=expanded_polygons;vertex_keys=expanded_keys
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
    bed_mid=(levels[:-1]+levels[1:])*.5
    bed_depth=.07*np.sin(bed_mid*.5)+.035*np.sin(bed_mid*1.4)
    def formation(u,z):
        return .22*np.sin(u*.18+z*.045)+.11*np.sin(u*.47-z*.09)+.08*np.sin(z*.32)

    for ci,polygon in enumerate(polygons):
            j=rows[ci];centre=centres[ci]
            a=polygon-centre;b=np.roll(a,-1,axis=0);signed=a[:,0]*b[:,1]-a[:,1]*b[:,0]
            minimum_chart_fan=min(minimum_chart_fan,float(signed.min()))
            assert np.all(signed>1e-9),dict(row=j,cell=ci,minimum=float(signed.min()))
            eps=.08;ss=sample([centre,centre+[eps,0],centre+[-eps,0],centre+[0,eps],centre+[0,-eps]])
            # Build only LOCAL bedding relief here. The common macro surface
            # is composed once at every finished vertex, including shared joints.
            pp=np.array([centre,centre+[eps,0],centre+[-eps,0],centre+[0,eps],centre+[0,-eps]]);ss[:,0]=formation(pp[:,0],pp[:,1])
            yaw=(ss[1,0]-ss[2,0])/(y_at(centre[0]+eps)-y_at(centre[0]-eps))+rng.uniform(-cfg['yaw_variation'],cfg['yaw_variation'])
            lean=(ss[3,0]-ss[4,0])/(2*eps)+rng.uniform(-cfg['lean_variation'],cfg['lean_variation'])
            x=ss[0,0]+bed_depth[j]+rng.uniform(*cfg['cell_depth_range_m'])
            plane=np.array([yaw,lean,x-yaw*y_at(centre[0])-lean*centre[1]])
            indices=[vertex(pt,key) for pt,key in zip(polygon,vertex_keys[ci])]
            angle=rng.uniform(0,2*math.pi);hinge=np.array([math.cos(angle)/cfg['voronoi_scale_m'][0],math.sin(angle),0.])
            hinge[2]=-hinge[0]*y_at(centre[0])-hinge[1]*centre[1]
            distance=np.c_[y_at(polygon[:,0]),polygon[:,1],np.ones(len(polygon))]@hinge
            assert distance.max()>0 and distance.min()<0
            hinge*=rng.uniform(*cfg['front_fracture_depth_m'])/max(abs(distance))
            cell=dict(row=j,ids=indices,centre=centre,plane=plane,hinge=hinge,inset=rng.uniform(*cfg['inset_fraction']))
            index=len(cells);cells.append(cell)
            for k in indices:incident[k].append(index)
    vertices=np.asarray(outer); chart=np.asarray(outer_c)
    for i,owners in enumerate(incident):
        x=[np.dot(cells[k]['plane'],[vertices[i,1],vertices[i,2],1])+max(0,np.dot(cells[k]['hinge'],[vertices[i,1],vertices[i,2],1])) for k in owners]
        # Coherent adjacent faces share a shallow weathered recess. Vertical
        # joints within one bed are much less exposed than bedding contacts.
        # No max-depth envelope around every cell: some contacts blend nearly flat.
        u,z=chart[i];activation=max(0.,math.sin(u*.53+z*.37)*math.sin(u*.21-z*.43))**2
        bedding=len({cells[k]['row'] for k in owners})>1
        depth=(.004+.065*activation)*(1. if bedding else .22)
        vertices[i,0]=float(np.mean(x))+depth
    verts=vertices.tolist();coords=chart.tolist();faces=[];face_cell=[];front=[];face_planes=[]
    def face(tri,owner,is_front,plane=None):faces.append(tri);face_cell.append(owner);front.append(is_front);face_planes.append(np.zeros(3) if plane is None else plane)
    def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
    def triangulate(indices):
        pending=list(indices);out=[]
        while len(pending)>3:
            found=False
            for j in range(len(pending)):
                a,b,c=pending[j-1],pending[j],pending[(j+1)%len(pending)];pa,pb,pc=np.array([coords[k] for k in (a,b,c)])
                # The chart-to-physical-Y map is piecewise linear. A valid ear in
                # chart space alone can fold at a macro breakpoint. Require the
                # SAME diagonal to be internal with positive orientation in both.
                qa,qb,qc=np.array([[-verts[k][1],verts[k][2]] for k in (a,b,c)])
                if cross2(pb-pa,pc-pa)<=1e-12 or cross2(qb-qa,qc-qa)<=1e-12:continue
                occupied=False
                for k in pending:
                    if k in (a,b,c):continue
                    point=np.array(coords[k]);eps=-1e-11
                    if cross2(pb-pa,point-pa)>=eps and cross2(pc-pb,point-pb)>=eps and cross2(pa-pc,point-pc)>=eps:occupied=True;break
                    point=np.array([-verts[k][1],verts[k][2]])
                    if cross2(qb-qa,point-qa)>=eps and cross2(qc-qb,point-qb)>=eps and cross2(qa-qc,point-qc)>=eps:occupied=True;break
                if occupied:continue
                out.append((a,b,c));pending.pop(j);found=True;break
            assert found,dict(untriangulated=len(pending),points=[coords[k] for k in pending])
        out.append(tuple(pending));return out
    for ci,cell in enumerate(cells):
        ids=cell['ids'];polygon=chart[ids];centre=cell['centre'];plane=cell['plane'];hinge=cell['hinge'];inner=polygon*(1-cell['inset'])+centre*cell['inset']
        physical=np.c_[inner[:,0],inner[:,1],y_at(inner[:,0])];value=np.c_[physical[:,2],physical[:,1],np.ones(len(inner))]@hinge
        ring=[];edge_inner=[];ring_sign={}
        for k,point in enumerate(physical):
            index=len(verts);x=np.dot(plane,[point[2],point[1],1])+max(0,value[k]);verts.append([x,point[2],point[1]]);coords.append(point[:2].tolist());ring.append(index);ring_sign[index]=float(value[k])
        for k in range(len(ids)):
            nxt=(k+1)%len(ids);chain=[ring[k]]
            if (value[k]<0)!=(value[nxt]<0):
                ratio=value[k]/(value[k]-value[nxt]);point=physical[k]+ratio*(physical[nxt]-physical[k]);index=len(verts);verts.append([np.dot(plane,[point[2],point[1],1]),point[2],point[1]]);coords.append(point[:2].tolist());ring_sign[index]=0.;chain.append(index)
            chain.append(ring[nxt]);edge_inner.append(chain)
        augmented=[index for chain in edge_inner for index in chain[:-1]]
        assert sum(ring_sign[index]==0 for index in augmented)==2,dict(cell=ci,intersection_count=sum(ring_sign[index]==0 for index in augmented))
        for side in (-1,1):
            part=[index for index in augmented if ring_sign[index]*side>=0];target=plane+(hinge if side==1 else 0)
            for tri in triangulate(part):face(tri,ci,True,target)
        for k in range(len(ids)):
            nxt=(k+1)%len(ids);a=ids[k];b=ids[nxt];chain=edge_inner[k]
            face((a,b,chain[-1]),ci,False)
            for j in range(len(chain)-1,0,-1):face((a,chain[j],chain[j-1]),ci,False)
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
    local_relief=verts[:,0].copy();macro=sample(coords)
    verts[:,0]+=macro[:,0]
    xyz=verts.astype(np.float32).astype(float);cr=np.cross(xyz[faces[:,1]]-xyz[faces[:,0]],xyz[faces[:,2]]-xyz[faces[:,0]]);areas=np.linalg.norm(cr,axis=1)*.5
    assert areas.min()>1e-10
    assert np.all(cr[:,0]<0),dict(inverted_projected_faces=int((cr[:,0]>=0).sum()))
    planes=np.array([c['plane'] for c in cells])
    # Physical front normals now follow the common macro shape. Record exact
    # final triangle planes, not a false claim that a whole cell stays planar.
    normal=np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]])
    face_planes=np.c_[-normal[:,1]/normal[:,0],-normal[:,2]/normal[:,0],np.zeros(len(faces))]
    face_planes[:,2]=verts[faces[:,0],0]-face_planes[:,0]*verts[faces[:,0],1]-face_planes[:,1]*verts[faces[:,0],2]
    p=verts[faces[front]];pp=face_planes[front]
    errors=abs(p[:,:,0]-(p[:,:,1]*pp[:,0,None]+p[:,:,2]*pp[:,1,None]+pp[:,2,None]));assert errors.max()<1e-10
    # Disk Euler characteristic plus oriented paired half-edges, no internal holes.
    assert len(verts)-len(unique)+len(faces)==1
    directed=np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]));assert len(np.unique(directed,axis=0))==len(directed)
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=verts,control_coordinates=coords,control_triangles=faces,front_face=front,face_cell=face_cell,cell_planes=planes,face_planes=face_planes,local_relief_x_m=local_relief,macro_x_m=macro[:,0],z_m=d['z_m'],boundaries_u_m=d['boundaries_u_m'])
    result=dict(result='MACRO_CONFORMING_BEDDING_CONTROL_BUILT',vertices=len(verts),triangles=len(faces),cells=len(cells),beds=nr,front_triangles=int(front.sum()),boundary_edges=len(boundary),internal_edges=int((counts==2).sum()),euler_characteristic=1,oriented_conforming_network=True,maximum_shared_coordinate_error_normalized=maximum_shared_coordinate_error,maximum_weathered_edge_offset_m=maximum_weathered_offset,weathered_edges_bounded_by_kernel=clamped_edges,minimum_chart_fan_area2=minimum_chart_fan,minimum_float32_triangle_area_m2=float(areas.min()),maximum_front_plane_residual_m=float(errors.max()),scope='Macro depth composed at each shared vertex; cell planes describe local relief only, final triangle planes describe physical faces. Open unfitted control disk. Not production terrain, native, roots, routes, closed shell, motion or performance acceptance.',face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest())
    (H/'prototype-build.json').write_text(json.dumps(result,indent=2)+'\n');return result

"""Exact convex partitions of bed-face planes and finite fracture-plane envelopes."""
from pathlib import Path
import numpy as np,json,hashlib,time
H=Path(__file__).parent

def run():
    started=time.monotonic();d=np.load(H/'base-cage.npz');v=d['control_vertices_m'];f=d['control_triangles'];coords=d['control_coordinates'];layout=json.loads((H/'layer-layout.json').read_text());q=json.loads((H/'config.json').read_text())
    levels=np.array(layout['bed_levels_m']);values=np.array(layout['bed_offsets_m']);dip=q['cage']['bed_dip'];yc=layout['reference_y_m'];zones=[]
    for z in layout['fractures']:
        y0=z['y'];z0=z['z'];s=z['side_slope'];sl=z['slant'];w=z['width']*.5;h=z['height']*.5
        zones.append(np.array([[.025,.007,z['peak']-.025*y0-.007*z0],[-s,s*sl,s*(w+y0-sl*z0)],[s,-s*sl,s*(w-y0+sl*z0)],[-.0192,-.24,.24*(h+z0+.08*y0)],[.0192,.24,.24*(h-z0-.08*y0)]]))
    def area(poly):
        a=np.asarray(poly);return .5*abs(np.sum((a[:,0]-a[0,0])*np.roll(a[:,1]-a[0,1],-1)-(a[:,1]-a[0,1])*np.roll(a[:,0]-a[0,0],-1))) if len(a)>2 else 0.
    def clean(poly):
        out=[]
        for p in poly:
            if not out or np.linalg.norm(p[:2]-out[-1][:2])>1e-9:out.append(p)
        if len(out)>1 and np.linalg.norm(out[0][:2]-out[-1][:2])<=1e-9:out.pop()
        return np.asarray(out) if len(out)>2 else np.empty((0,4))
    def clip(poly,line,positive=True):
        if len(poly)<3:return np.empty((0,4))
        sign=1 if positive else -1;dist=sign*(poly[:,2]*line[0]+poly[:,1]*line[1]+line[2]);out=[]
        for i,p in enumerate(poly):
            j=(i+1)%len(poly);a=dist[i];b=dist[j];inside=a>=0;other=b>=0
            if inside:out.append(p)
            if inside!=other:out.append(p+(poly[j]-p)*(a/(a-b)))
        return clean(out)
    def erode(poly,plane,zone):
        differences=zone-plane
        # Any separating half-plane excludes the entire convex piece.
        if any(np.max(poly[:,2]*line[0]+poly[:,1]*line[1]+line[2])<0 for line in differences):return [(poly,plane)]
        remainder=poly;out=[]
        for line in differences:
            if np.linalg.norm(line)<1e-13:continue
            outside=clip(remainder,line,False)
            if area(outside)>1e-12:out.append((outside,plane))
            remainder=clip(remainder,line)
            if area(remainder)<1e-12:return out
        for i,target in enumerate(zone):
            part=remainder
            for j,other in enumerate(zone):
                if i==j:continue
                line=other-target
                if np.linalg.norm(line)<1e-13:
                    if j<i:part=np.empty((0,4));break
                    continue
                part=clip(part,line)
                if area(part)<1e-12:break
            if area(part)>1e-12:out.append((part,target))
        return out
    vertices=[];uv=[];triangles=[];owners=[];cache={};parts_meta=[];partition_errors=[];discarded_area=0.;shared_error=0.
    def vertex(p,plane):
        nonlocal shared_error
        pos=np.array([p[3]+plane[0]*p[2]+plane[1]*p[1]+plane[2],p[2],p[1]])
        key=tuple(np.round(p[:2],9))
        if key in cache:
            index=cache[key];error=float(np.linalg.norm(vertices[index]-pos));shared_error=max(shared_error,error);assert error<1e-6,(key,error)
            return index
        index=len(vertices);cache[key]=index;vertices.append(pos);uv.append(p[:2]);return index
    for parent,tri in enumerate(f):
        # u, Z, Y and original broad-face X remain affine within each parent.
        original=np.c_[coords[tri],v[tri,1],v[tri,0]];eta=original[:,1]-dip*(original[:,2]-yc);initial=[]
        lo=max(0,int(np.searchsorted(levels,eta.min(),side='right'))-1);hi=min(len(levels)-2,int(np.searchsorted(levels,eta.max(),side='left')))
        for j in range(lo,hi+1):
            poly=clip(original,np.array([-dip,1.,dip*yc-levels[j]]));poly=clip(poly,np.array([dip,-1.,levels[j+1]-dip*yc]))
            if area(poly)<1e-12:continue
            slope=(values[j+1]-values[j])/(levels[j+1]-levels[j]);intercept=values[j]-slope*levels[j]
            initial.append((poly,np.array([-slope*dip,slope,intercept+slope*dip*yc])))
        pieces=initial
        for zone in zones:
            pieces=[part for poly,plane in pieces for part in erode(poly,plane,zone)]
        error=abs(sum(area(poly) for poly,_ in pieces)-area(original));partition_errors.append(error);assert error<1e-7,(parent,error)
        for poly,plane in pieces:
            owner=len(parts_meta);indices=[vertex(p,plane) for p in poly];count=0
            for j in range(1,len(indices)-1):
                ids=[indices[0],indices[j],indices[j+1]];p=np.array([uv[k] for k in ids]);signed=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[1,1]-p[0,1])*(p[2,0]-p[0,0])
                if signed<1e-10:discarded_area+=abs(signed)*.5;continue
                assert len(set(ids))==3;triangles.append(ids);owners.append(owner);count+=1
            parts_meta.append(dict(parent_triangle=parent,offset_plane=plane.tolist(),triangles=count))
    vertices=np.asarray(vertices);uv=np.asarray(uv);triangles=np.asarray(triangles,np.int32);owners=np.asarray(owners,np.int32)
    assert len(triangles)>1000
    normal=np.cross(vertices[triangles[:,1]]-vertices[triangles[:,0]],vertices[triangles[:,2]]-vertices[triangles[:,0]]);length=np.linalg.norm(normal,axis=1);assert np.all(length>1e-12);normal/=length[:,None]
    # Coplanarity is measured within each intended geological face, not across its edges.
    plane_errors=[]
    for owner in np.unique(owners):
        ids=np.flatnonzero(owners==owner);points=vertices[np.unique(triangles[ids])];n=normal[ids[np.argmax(length[ids])]];plane_errors.append(float(np.max(abs((points-points[0])@n))))
    assert max(plane_errors)<1e-6
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=vertices,control_coordinates=uv,control_triangles=triangles,geological_face_id=owners,z_m=d['z_m'],boundaries_u_m=d['boundaries_u_m'])
    report=dict(result='EXACT_GEOLOGICAL_FACE_CAGE_BUILT',model='coplanar_broad_panels_with_connected_variable_beds_and_fracture_plane_intersections',vertices=len(vertices),triangles=len(triangles),geological_faces=len(parts_meta),maximum_partition_area_error_m2=max(partition_errors),discarded_submicroscopic_chart_area_m2=discarded_area,maximum_shared_position_error_m=shared_error,maximum_intended_face_plane_error_m=max(plane_errors),elapsed_seconds=time.monotonic()-started,base_cage_sha256=hashlib.sha256((H/'base-cage.npz').read_bytes()).hexdigest(),layer_layout_sha256=hashlib.sha256((H/'layer-layout.json').read_bytes()).hexdigest(),face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),scope='Control-surface partition and intended physical face planarity. Not a closed wall, source/collision test, visual acceptance or final art approval.')
    (H/'cage-build.json').write_text(json.dumps(report,indent=2)+'\n');(H/'fragment-layout.json').write_text(json.dumps(dict(report,parts=parts_meta),indent=2)+'\n');return report

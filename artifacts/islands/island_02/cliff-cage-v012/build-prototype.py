"""Explicit connected plane intersections for finite cross-bed fracture cuts."""
from pathlib import Path
import numpy as np,json,hashlib,runpy,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def build():
    started=time.monotonic();parent=H.with_name('cliff-cage-v009')/'face-cage.npz';d=np.load(parent);v=d['control_vertices_m'];f=d['control_triangles'];coords=d['control_coordinates'];tri=v[f];c=coords[f];h=runpy.run_path(str(H.with_name('cliff-cage-v008')/'build-prototype.py'))['h']
    matrices=np.stack((c[:,1]-c[:,0],c[:,2]-c[:,0]),axis=2);inv=np.linalg.inv(matrices)
    planes=np.linalg.solve(np.concatenate((tri[:,:,1:],np.ones((len(f),3,1))),axis=2),tri[:,:,0,None])[:,:,0]
    def site(u,z):
        b=np.einsum('ijk,ik->ij',inv,np.array([u,z])-c[:,0]);ids=np.flatnonzero((b[:,0]>=-1e-9)&(b[:,1]>=-1e-9)&(b.sum(1)<=1+1e-9));assert len(ids)
        k=int(ids[0]);w=b[k];return (1-w.sum())*tri[k,0]+w[0]*tri[k,1]+w[1]*tri[k,2],planes[k]
    q=json.loads((H/'config.json').read_text());p=q['fracture_study'];zones=[];meta=[];key=0
    for family in p['families']:
        for item in range(family['count']):
            key+=1;u=float(p['u_range_m'][0]+np.ptp(p['u_range_m'])*h(key,31));z=float(p['z_range_m'][0]+np.ptp(p['z_range_m'])*h(key,32));point,plane=site(u,z);y=point[1]
            width=float(family['width_m'][0]+np.ptp(family['width_m'])*h(key,5));height=float(family['height_m'][0]+np.ptp(family['height_m'])*h(key,6));peak=float(family['depth_m'][0]+np.ptp(family['depth_m'])*h(key,7));angle=float(family['rotation_radians']*(2*h(key,8)-1));ct=np.cos(angle);st=np.sin(angle)
            base=np.array([np.clip(plane[0],-.9,.9),np.clip(plane[1],-.3,.3),0.]);base[2]=point[0]-base[0]*y-base[1]*z
            sides=[];count=family['sides'];phase=float(h(key,9)*2*np.pi)
            for k in range(count):
                theta=phase+2*np.pi*k/count;ny=np.cos(theta)/(width*.5);nz=np.sin(theta)/(height*.5);ny,nz=ct*ny-st*nz,st*ny+ct*nz
                span=float(.84+.30*h(key,k+45));scale=peak*p['support_slope_factor'];sides.append([-scale*ny,-scale*nz,scale*(span+ny*y+nz*z)])
            direction=np.array([ct,st])*peak/width*family['core_lean_factor'];core=[]
            for sign in ((1.,-.7) if family['dihedral'] else (1.,)):
                slope=direction*sign;core.append(base+np.r_[slope,peak-slope[0]*y-slope[1]*z])
            zone=dict(core=np.asarray(core),relative=np.vstack(([0.,0.,peak],sides)))
            zones.append(zone);meta.append(dict(family=family['name'],u_m=u,z_m=z,width_m=width,height_m=height,erosion_peak_m=peak,core_planes=zone['core'].tolist(),relative_envelope=zone['relative'].tolist()))
    candidates=[[] for _ in f]
    yz1=np.concatenate((tri[:,:,1:],np.ones((len(f),3,1))),axis=2)
    for zi,zone in enumerate(zones):
        core=np.einsum('nkj,pj->nkp',yz1,zone['core'])-tri[:,:,0,None]
        relative=np.einsum('nkj,pj->nkp',yz1,zone['relative'])
        difference=np.concatenate((core,relative),axis=2)
        active=np.flatnonzero(np.min(np.max(difference,axis=1),axis=1)>-1e-10)
        for i in active:candidates[int(i)].append(zi)
    def area(p):
        if len(p)<3:return 0.
        x=p[:,0]-p[0,0];y=p[:,1]-p[0,1];return .5*abs(np.sum(x*np.roll(y,-1)-y*np.roll(x,-1)))
    def clip(p,line,positive=True):
        if len(p)<3:return np.empty((0,3))
        dist=(1 if positive else -1)*(p[:,2]*line[0]+p[:,1]*line[1]+line[2]);out=[]
        for i,x in enumerate(p):
            j=(i+1)%len(p);a=dist[i];b=dist[j]
            if a>=0:out.append(x)
            if (a>=0)!=(b>=0):out.append(x+(p[j]-x)*(a/(a-b)))
        clean=[]
        for x in out:
            if not clean or np.linalg.norm(x[:2]-clean[-1][:2])>1e-10:clean.append(x)
        if len(clean)>1 and np.linalg.norm(clean[0][:2]-clean[-1][:2])<1e-10:clean.pop()
        return np.array(clean) if len(clean)>2 else np.empty((0,3))
    def erode(poly,plane,zone):
        differences=zone-plane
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
                    if j<i:part=np.empty((0,3));break
                    continue
                part=clip(part,line)
                if area(part)<1e-12:break
            if area(part)>1e-12:out.append((part,target))
        return out
    verts=[];uv=[];faces=[];cache={};max_error=0.;max_shared=0.;discarded=0.;changed=0;maximum_erosion=0.;outside_erosion=0.
    for i,ids in enumerate(f):
        original=np.c_[coords[ids],v[ids,1]];pieces=[(original,planes[i])]
        for k in candidates[i]:
            zone=np.vstack((zones[k]['core'],zones[k]['relative']+planes[i]))
            pieces=[item for poly,plane in pieces for item in erode(poly,plane,zone)]
        if len(pieces)>1:changed+=1
        error=abs(sum(area(p) for p,_ in pieces)-area(original));max_error=max(max_error,error);assert error<1e-7,(i,error)
        for poly,plane in pieces:
            indices=[]
            for p in poly:
                pos=np.array([plane[0]*p[2]+plane[1]*p[1]+plane[2],p[2],p[1]]);key=tuple(np.round(p[:2],9))
                original_x=float(planes[i]@np.array([p[2],p[1],1.]));delta=float(pos[0]-original_x);maximum_erosion=max(maximum_erosion,delta)
                assert delta>=-1e-8 and delta<=max(m['erosion_peak_m'] for m in meta)+1e-8,(i,delta)
                supported=any(np.min(zones[k]['relative']@np.array([p[2],p[1],1.]))>=-1e-8 for k in candidates[i])
                if not supported:outside_erosion=max(outside_erosion,abs(delta));assert abs(delta)<1e-8
                if key in cache:
                    index=cache[key];e=float(np.linalg.norm(verts[index]-pos));max_shared=max(max_shared,e);assert e<1e-6,(key,e)
                else:index=len(verts);cache[key]=index;verts.append(pos);uv.append(p[:2])
                indices.append(index)
            for j in range(1,len(indices)-1):
                face=[indices[0],indices[j],indices[j+1]];xy=np.array([uv[k] for k in face]);signed=float(np.cross(xy[1]-xy[0],xy[2]-xy[0]))
                if signed<=1e-12:discarded+=abs(signed)*.5;continue
                faces.append(face)
    verts=np.asarray(verts);faces=np.asarray(faces,np.int32);uv=np.asarray(uv)
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=verts,control_coordinates=uv,control_triangles=faces,z_m=d['z_m'],boundaries_u_m=d['boundaries_u_m'])
    result=dict(result='BOUNDED_FRACTURE_CONTROL',vertices=len(verts),triangles=len(faces),fracture_zones=len(zones),subdivided_parent_triangles=changed,maximum_partition_area_error_m2=max_error,maximum_shared_position_error_m=max_shared,maximum_erosion_m=maximum_erosion,maximum_outside_support_erosion_m=outside_erosion,discarded_submicroscopic_chart_area_m2=discarded,elapsed_seconds=time.monotonic()-started,parent_sha256=hashlib.sha256(parent.read_bytes()).hexdigest(),face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),scope='Open source control prototype. Exact planar cut partitions are not proof of full closed source, fitted borders or native acceptance.')
    (H/'prototype-build.json').write_text(json.dumps(result,indent=2)+'\n');(H/'fractures.json').write_text(json.dumps(meta,indent=2)+'\n');return result

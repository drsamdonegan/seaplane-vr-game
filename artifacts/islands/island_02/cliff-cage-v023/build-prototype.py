"""Exact common partition of local relief triangles and broad macro triangles."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def cross(a,b):return a[0]*b[1]-a[1]*b[0]

def build():
    q=json.loads((H/'config.json').read_text());lp=R/q['local_control'];mp=R/q['base_cage']
    assert hashlib.sha256(lp.read_bytes()).hexdigest()==q['local_control_sha256']
    assert hashlib.sha256(mp.read_bytes()).hexdigest()==q['base_cage_sha256']
    low=dict(np.load(lp));macro=dict(np.load(mp));lc=low['control_coordinates'];lf=low['control_triangles'];lv=low['local_relief_x_m'];mc=macro['control_coordinates'];mf=macro['control_triangles'];mv=macro['control_vertices_m']
    ml=mc[mf].min(1);mh=mc[mf].max(1);mi=np.linalg.inv(np.stack((mc[mf[:,1]]-mc[mf[:,0]],mc[mf[:,2]]-mc[mf[:,0]]),axis=2))
    li=np.linalg.inv(np.stack((lc[lf[:,1]]-lc[lf[:,0]],lc[lf[:,2]]-lc[lf[:,0]]),axis=2))
    yu=np.unique(mc[:,0]);yv=[]
    for u in yu:
        found=False
        for k in range(len(mf)):
            b=mi[k]@(np.array([u,25.])-mc[mf[k,0]])
            if min(b)>=-1e-8 and b.sum()<=1+1e-8:
                yv.append((1-b.sum())*mv[mf[k,0],1]+b@mv[mf[k,1:],1]);found=True;break
        assert found
    coords=[];verts=[];registry={};faces=[];parent=[];macro_parent=[];front=[];max_mismatch=0.
    def position(p,a,b):
        w=li[a]@(p-lc[lf[a,0]]);local=(1-w.sum())*lv[lf[a,0]]+w@lv[lf[a,1:]]
        w=mi[b]@(p-mc[mf[b,0]]);depth=(1-w.sum())*mv[mf[b,0],0]+w@mv[mf[b,1:],0]
        return np.array([local+depth,np.interp(p[0],yu,yv),p[1]])
    def keypoint(p,a,b):
        # Stable feature identities canonicalize the same edge intersection from
        # either adjacent triangle, avoiding independent rounded vertex welding.
        for idx in lf[a]:
            if np.linalg.norm(p-lc[idx])<1e-8:return ('l',int(idx)),lc[idx]
        for idx in mf[b]:
            if np.linalg.norm(p-mc[idx])<1e-8:return ('m',int(idx)),mc[idx]
        le=[];me=[]
        for arr,tri,out in ((lc,lf[a],le),(mc,mf[b],me)):
            for j in range(3):
                x,y=int(tri[j]),int(tri[(j+1)%3]);d=arr[y]-arr[x]
                if abs(cross(d,p-arr[x]))/np.linalg.norm(d)<1e-8:out.append(tuple(sorted((x,y))))
        assert le and me,dict(point=p.tolist(),local=a,macro=b)
        le=min(le);me=min(me);x,y=lc[list(le)];s,t=mc[list(me)];d=y-x;e=t-s
        den=cross(d,e);assert abs(den)>1e-15
        p=x+d*(cross(s-x,e)/den)
        return ('e',le,me),p
    def register(p,a,b,key=None):
        nonlocal max_mismatch
        if key is None:key,p=keypoint(p,a,b)
        value=position(p,a,b)
        if key not in registry:
            registry[key]=len(coords);coords.append(p);verts.append(value)
        else:
            err=float(np.linalg.norm(value-verts[registry[key]]));max_mismatch=max(max_mismatch,err);assert err<1e-7
        return registry[key]
    def triangulate(ids):
        pending=list(ids);out=[]
        while len(pending)>3:
            choices=[]
            for j in range(len(pending)):
                tri=(pending[j-1],pending[j],pending[(j+1)%len(pending)])
                cc=np.array([coords[i] for i in tri]);vv=np.array([verts[i] for i in tri],np.float32).astype(float);pp=vv[:,1:]*[-1,1]
                if cross(cc[1]-cc[0],cc[2]-cc[0])<=0 or cross(pp[1]-pp[0],pp[2]-pp[0])<=0:continue
                occupied=False
                for k in pending:
                    if k in tri:continue
                    for polygon,p in ((cc,np.array(coords[k])),(pp,np.array(verts[k],np.float32).astype(float)[1:]*[-1,1])):
                        if all(cross(polygon[(e+1)%3]-polygon[e],p-polygon[e])>=-1e-13 for e in range(3)):occupied=True;break
                    if occupied:break
                if occupied:continue
                score=cross(pp[1]-pp[0],pp[2]-pp[0])/max(np.sum((pp-np.roll(pp,-1,axis=0))**2,axis=1));choices.append((score,j,tri))
            assert choices,dict(untriangulated=pending,coords=[coords[k].tolist() for k in pending])
            _,j,tri=max(choices);out.append(tri);pending.pop(j)
        out.append(tuple(pending));return out
    for a,tri in enumerate(lf):
        poly=lc[tri];lo=poly.min(0);hi=poly.max(0);candidates=np.flatnonzero(np.all(mh>=lo-1e-10,axis=1)&np.all(ml<=hi+1e-10,axis=1))
        for b in candidates:
            part=poly.copy();mask=mc[mf[b]];orientation=np.sign(cross(mask[1]-mask[0],mask[2]-mask[0]))
            for j in range(3):
                start=mask[j];direction=mask[(j+1)%3]-start;distance=orientation*(direction[0]*(part[:,1]-start[1])-direction[1]*(part[:,0]-start[0]));out=[]
                for k in range(len(part)):
                    n=(k+1)%len(part);da=distance[k];db=distance[n]
                    if da>=0:out.append(part[k])
                    if (da>=0)!=(db>=0):out.append(part[k]+(part[n]-part[k])*(da/(da-db)))
                if len(out)<3:part=np.empty((0,2));break
                part=np.array(out)
            if len(part)<3:continue
            area=sum(cross(part[k],part[(k+1)%len(part)]) for k in range(len(part)))*.5
            if area<=1e-13:continue
            ids=[]
            for p in part:
                idx=register(p,a,int(b))
                if not ids or ids[-1]!=idx:ids.append(idx)
            if len(ids)>1 and ids[0]==ids[-1]:ids.pop()
            if len(ids)<3:continue
            pieces=triangulate(ids)
            faces.extend(pieces);parent.extend([a]*len(pieces));macro_parent.extend([b]*len(pieces));front.extend([low['front_face'][a]]*len(pieces))
    v=np.array(verts);c=np.array(coords);f=np.array(faces,np.int32);parent=np.array(parent,np.int32);mp=np.array(macro_parent,np.int32)
    xyz=v.astype(np.float32).astype(float);cr=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);area=np.linalg.norm(cr,axis=1)*.5
    edges=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);unique,counts=np.unique(edges,axis=0,return_counts=True)
    directed=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));boundary=unique[counts==1];mid=c[boundary].mean(1);lo=lc.min(0);hi=lc.max(0);external=np.any(np.isclose(mid,lo,atol=1e-8,rtol=0)|np.isclose(mid,hi,atol=1e-8,rtol=0),axis=1)
    diagnostic=dict(vertices=len(v),triangles=len(f),maximum_incident_position_error_m=max_mismatch,minimum_area_m2=float(area.min()),inverted_float32_faces=np.flatnonzero(cr[:,0]>=0).tolist(),bad_face_details=[dict(face=int(i),local_parent=int(parent[i]),macro_parent=int(mp[i]),indices=f[i].tolist(),positions=v[f[i]].tolist()) for i in np.flatnonzero(cr[:,0]>=0)],tiny_faces=np.flatnonzero(area<=1e-10).tolist(),maximum_edge_valence=int(counts.max()),euler_characteristic=int(len(v)-len(unique)+len(f)),unexpected_boundary_edges=boundary[~external].tolist(),duplicate_directed_edges=int(len(directed)-len(np.unique(directed,axis=0))))
    (H/'composition-diagnosis.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    assert np.all(cr[:,0]<0) and area.min()>1e-10,diagnostic
    assert counts.max()==2 and len(v)-len(unique)+len(f)==1 and external.all() and not diagnostic['duplicate_directed_edges'],diagnostic
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);planes=np.c_[-n[:,1]/n[:,0],-n[:,2]/n[:,0],np.zeros(len(f))];planes[:,2]=v[f[:,0],0]-planes[:,0]*v[f[:,0],1]-planes[:,1]*v[f[:,0],2]
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=v,control_coordinates=c,control_triangles=f,front_face=np.array(front,bool),face_cell=low['face_cell'][parent],face_planes=planes,cell_planes=low['cell_planes'],local_parent=parent,macro_parent=mp,z_m=macro['z_m'],boundaries_u_m=macro['boundaries_u_m'])
    result=dict(result='EXACT_MACRO_LOCAL_CONTROL_PARTITION_BUILT',**diagnostic,face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),scope='Common partition of two connected control fields; open unfitted disk only. No full source or native acceptance.')
    (H/'prototype-build.json').write_text(json.dumps(result,indent=2)+'\n');return result

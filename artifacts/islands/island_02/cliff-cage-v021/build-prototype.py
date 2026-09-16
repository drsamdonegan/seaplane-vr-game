"""Conforming anisotropic refinement and shared stratified erosion on Cage20.

This is a continuous spatial field over the connected disk, never independent
per-vertex random offsets. Y/Z and every shared vertex identity stay coherent.
"""
from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')

def noise(x,y,seed):
    ix=np.floor(x);iy=np.floor(y);fx=x-ix;fy=y-iy
    sx=fx*fx*(3-2*fx);sy=fy*fy*(3-2*fy)
    def value(a,b):
        h=np.sin(a*127.1+b*311.7+seed*71.3)*43758.5453
        return (h-np.floor(h))*2-1
    return ((1-sx)*value(ix,iy)+sx*value(ix+1,iy))*(1-sy)+((1-sx)*value(ix,iy+1)+sx*value(ix+1,iy+1))*sy

def build():
    q=json.loads((H/'config.json').read_text());path=R/q['base_control']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==q['base_control_sha256']
    original=dict(np.load(path));v=original['control_vertices_m'].copy();c=original['control_coordinates'].copy();f=original['control_triangles'].copy();parent=np.arange(len(f));stages=[]
    spacing=np.array(q['erosion']['projected_edge_spacing_m'])
    for stage in range(18):
        edges=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1)
        unique,inverse=np.unique(edges,axis=0,return_inverse=True)
        delta=(v[unique[:,1],1:]-v[unique[:,0],1:])/spacing
        long=np.linalg.norm(delta,axis=1)>1.
        # The saved target is float32. Do not recursively bisect a feature whose
        # projected thickness is already near its coordinate precision. Protect
        # all its edges globally, so adjoining faces remain conforming.
        projected=v[f,1:];e1=projected[:,1]-projected[:,0];e2=projected[:,2]-projected[:,0]
        twice_area=abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])
        longest=np.maximum.reduce([np.linalg.norm(e1,axis=1),np.linalg.norm(e2,axis=1),np.linalg.norm(e2-e1,axis=1)])
        ulp=np.max(np.spacing(abs(projected).astype(np.float32)),axis=(1,2)).astype(float)
        sensitive=twice_area/longest < q['erosion']['precision_guard_ulps']*ulp
        local_edge_ids=inverse.reshape(3,len(f)).T
        protected=np.unique(local_edge_ids[sensitive]);held=int(long[protected].sum());long[protected]=False;count=int(long.sum())
        stages.append(dict(stage=stage,vertices=len(v),triangles=len(f),split_edges=count,precision_sensitive_faces=int(sensitive.sum()),precision_held_long_edges=held))
        if not count:break
        assert len(f)<1800000,'Control refinement budget exceeded'
        mids=np.full(len(unique),-1,np.int32);mids[long]=np.arange(len(v),len(v)+count)
        v=np.vstack((v,v[unique[long]].mean(1)));c=np.vstack((c,c[unique[long]].mean(1)))
        local=mids[inverse].reshape(3,len(f)).T;ff=[];pp=[]
        for tri,mm,p in zip(f,local,parent):
            a,b,d=map(int,tri);ab,bd,da=map(int,mm);n=int((mm>=0).sum())
            if n==0:part=[(a,b,d)]
            elif n==3:part=[(a,ab,da),(ab,b,bd),(da,bd,d),(ab,bd,da)]
            elif n==1:
                if ab>=0:part=[(a,ab,d),(ab,b,d)]
                elif bd>=0:part=[(b,bd,a),(bd,d,a)]
                else:part=[(d,da,b),(da,a,b)]
            else:
                # Generic two-edge case using the unique corner with both splits.
                ids=list(map(int,tri));mid=list(map(int,mm));j=next(k for k in range(3) if mid[k]>=0 and mid[(k+1)%3]>=0)
                a,b,d=ids[j],ids[(j+1)%3],ids[(j+2)%3];ab,bd=mid[j],mid[(j+1)%3]
                # Choose the shorter projected diagonal in the residual quad.
                ad=np.linalg.norm((v[a,1:]-v[bd,1:])/spacing);dd=np.linalg.norm((v[ab,1:]-v[d,1:])/spacing)
                part=[(ab,b,bd),(a,ab,bd),(a,bd,d)] if ad<=dd else [(ab,b,bd),(a,ab,d),(ab,bd,d)]
            ff.extend(part);pp.extend([p]*len(part))
        f=np.array(ff,np.int32);parent=np.array(pp,np.int32)
    else:raise AssertionError('Refinement did not converge')
    base=v.copy();u,z=c.T;cfg=q['erosion'];warp=.11*noise(u/2.7,z/3.1,41)
    strata=noise(u/2.5,(z+warp)/.34,73)
    chips=noise(u/.78,z/.67,89)
    fine=noise(u/.28,z/.22,97)
    exposure=.5+.5*(noise(u/6.1,z/5.3,103)+1)*.5
    offset=exposure*(cfg['strata_depth_m']*strata+cfg['chip_depth_m']*chips+cfg['fine_depth_m']*fine)
    # Preserve the open control boundary exactly; later fitting is a separate job.
    lo=original['control_coordinates'].min(0);hi=original['control_coordinates'].max(0)
    distance=np.min(np.c_[c-lo,hi-c],axis=1);t=np.clip(distance/.75,0,1);offset*=t*t*(3-2*t)
    v[:,0]+=offset
    assert np.array_equal(v[:,1:],base[:,1:])
    xyz=v.astype(np.float32).astype(float);cross=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);area=np.linalg.norm(cross,axis=1)*.5
    dc=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    bad=np.flatnonzero((cross[:,0]>=0)|(area<=1e-10))
    diagnostic=dict(stages=stages,triangles=len(f),vertices=len(v),double_inversions=int((dc[:,0]>=0).sum()),float_inversions=int((cross[:,0]>=0).sum()),small_area=int((area<=1e-10).sum()),minimum_area=float(area.min()),bad_faces=[dict(face=int(k),parent=int(parent[k]),indices=f[k].tolist(),coordinates=v[f[k]].tolist(),float32=xyz[f[k]].tolist(),cross=cross[k].tolist(),double_cross=dc[k].tolist()) for k in bad[:100]])
    (H/'refinement-diagnosis.json').write_text(json.dumps(diagnostic,indent=2)+chr(10))
    assert np.all(cross[:,0]<0) and area.min()>1e-10
    edges=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);unique,counts=np.unique(edges,axis=0,return_counts=True)
    assert counts.max()==2 and len(v)-len(unique)+len(f)==1
    directed=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));assert len(np.unique(directed,axis=0))==len(directed)
    boundary=unique[counts==1];assert np.array_equal(v[np.unique(boundary)],base[np.unique(boundary)])
    cr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    planes=np.c_[-cr[:,1]/cr[:,0],-cr[:,2]/cr[:,0],np.zeros(len(f))]
    planes[:,2]=v[f[:,0],0]-planes[:,0]*v[f[:,0],1]-planes[:,1]*v[f[:,0],2]
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=v,control_coordinates=c,control_triangles=f,front_face=original['front_face'][parent],face_cell=original['face_cell'][parent],cell_planes=original['cell_planes'],face_planes=planes,z_m=original['z_m'],boundaries_u_m=original['boundaries_u_m'],parent_control_face=parent,pre_erosion_vertices_m=base)
    result=dict(result='CONNECTED_STRATIFIED_EROSION_CONTROL_BUILT',vertices=len(v),triangles=len(f),boundary_edges=len(boundary),refinement_stages=stages,projected_edge_spacing_m=spacing.tolist(),maximum_erosion_m=float(abs(offset).max()),erosion_percentiles_m=np.percentile(offset,[0,5,50,95,100]).tolist(),minimum_float32_triangle_area_m2=float(area.min()),all_yz_exact=True,open_boundary_exact=True,oriented_disk_topology=True,all_projected_faces_negative_x=True,face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),scope='Shared continuous erosion field on an OPEN unfitted control disk. No closed source, route, native, motion or performance acceptance.')
    (H/'prototype-build.json').write_text(json.dumps(result,indent=2)+'\n');return result

"""Conforming local Loop refinement; no edges on the patch boundary are split."""
import numpy as np
from mathutils.kdtree import KDTree

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def prepare(v,f,roles,uv,normals,selected,q):
    nv=len(v);ids=np.flatnonzero(selected);sf=f[ids];assert np.all(roles[ids]==0)
    edges=np.sort(np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]),axis=1)
    keys=edges[:,0].astype(np.int64)*nv+edges[:,1]
    uniq,inv,counts=np.unique(keys,return_inverse=True,return_counts=True);assert counts.max()==2
    ep=np.stack([uniq//nv,uniq%nv],axis=1);order=np.argsort(inv,kind='stable');starts=np.r_[0,np.cumsum(counts)[:-1]];two=np.flatnonzero(counts==2)
    local_counts=np.bincount(sf.ravel(),minlength=nv);full_counts=np.bincount(f.ravel(),minlength=nv);interior=(local_counts>0)&(local_counts==full_counts)
    boundary=np.flatnonzero((local_counts>0)&~interior);tree=KDTree(len(boundary))
    for i,j in enumerate(boundary):tree.insert(v[j],i)
    tree.balance()
    oldt=v[sf].astype(float);oldcross=np.cross(oldt[:,1]-oldt[:,0],oldt[:,2]-oldt[:,0]);oldlength=np.linalg.norm(oldcross,axis=1);oldn=oldcross/oldlength[:,None]
    faceids=np.tile(np.arange(len(sf)),3);left=faceids[order[starts[two]]];right=faceids[order[starts[two]+1]]
    dihedral=np.degrees(np.arccos(np.clip((oldn[left]*oldn[right]).sum(1),-1,1)))
    crease=np.zeros(len(ep),bool);crease[two]=dihedral>q['feature_angle_degrees'];crease[counts==1]=True
    valence=np.bincount(ep.ravel(),minlength=nv);sums=np.zeros((nv,3),float);np.add.at(sums,ep[:,0],v[ep[:,1]]);np.add.at(sums,ep[:,1],v[ep[:,0]])
    idx=np.flatnonzero(interior);n=valence[idx];beta=(.625-(.375+.25*np.cos(2*np.pi/n))**2)/n
    target=v.astype(float);target[idx]=(1-n*beta)[:,None]*v[idx]+beta[:,None]*sums[idx]
    ce=ep[crease];cc=np.bincount(ce.ravel(),minlength=nv);cs=np.zeros((nv,3),float);np.add.at(cs,ce[:,0],v[ce[:,1]]);np.add.at(cs,ce[:,1],v[ce[:,0]])
    ci=idx[cc[idx]==2];target[ci]=.75*v[ci]+.125*cs[ci];hold=idx[(cc[idx]!=0)&(cc[idx]!=2)];target[hold]=v[hold]
    weight=np.zeros(nv);weight[idx]=smooth(0,q['boundary_fade_m'],np.array([tree.find(v[i])[2] for i in idx]))*q['fairing_strength']
    shift=(target-v)*weight[:,None];length=np.linalg.norm(shift,axis=1);shift*=np.minimum(1,q['maximum_fairing_m']/np.maximum(length,1e-15))[:,None];even=(v+shift).astype(np.float32)
    midpoint=(v[ep[two,0]].astype(float)+v[ep[two,1]])*.5
    opposite=np.concatenate([sf[:,2],sf[:,0],sf[:,1]])
    op0=opposite[order[starts[two]]];op1=opposite[order[starts[two]+1]]
    target_mid=.75*midpoint+.125*(v[op0].astype(float)+v[op1]);target_mid[crease[two]]=midpoint[crease[two]]
    mw=smooth(0,q['boundary_fade_m'],np.array([tree.find(p)[2] for p in midpoint]))*q['fairing_strength']
    ms=(target_mid-midpoint)*mw[:,None];ml=np.linalg.norm(ms,axis=1);ms*=np.minimum(1,q['maximum_fairing_m']/np.maximum(ml,1e-15))[:,None]
    new=np.concatenate([even,(midpoint+ms).astype(np.float32)])
    midindex=np.full(len(ep),-1,np.int32);midindex[two]=np.arange(nv,nv+len(two),dtype=np.int32);splits=midindex[inv].reshape(3,-1).T
    child=[];parents=[];weights=[];eye=np.eye(3);bary=np.array([eye[0],eye[1],eye[2],(eye[0]+eye[1])*.5,(eye[1]+eye[2])*.5,(eye[2]+eye[0])*.5])
    for i,(face,mids) in enumerate(zip(sf,splits)):
        allv=[*face,*mids];on=np.flatnonzero(mids>=0)
        if len(on)==3:patterns=[(0,3,5),(3,1,4),(5,4,2),(3,4,5)]
        elif len(on)==0:patterns=[(0,1,2)]
        elif len(on)==1:
            k=int(on[0]);a=k;b=(k+1)%3;c=(k+2)%3;m=3+k;patterns=[(a,m,c),(m,b,c)]
        else:
            # Two split edges meet at b; rotate the source winding to a,b,c.
            k=next(j for j in range(3) if mids[j]>=0 and mids[(j+1)%3]>=0);a=k;b=(k+1)%3;c=(k+2)%3;ab=3+k;bc=3+(k+1)%3
            patterns=[(b,bc,ab),(a,ab,c),(ab,bc,c)]
        for pat in patterns:child.append([allv[j] for j in pat]);parents.append(ids[i]);weights.append(bary[list(pat)])
    child=np.asarray(child,np.int32);parents=np.asarray(parents,np.int32);weights=np.asarray(weights,float);untouched=np.flatnonzero(~selected)
    ff=np.concatenate([f[untouched],child]);parent=np.r_[untouched,parents];rr=roles[parent]
    newuv=np.concatenate([uv[untouched],np.einsum('nck,nkd->ncd',weights,uv[parents]).astype(np.float32)])
    affected=np.r_[np.zeros(len(untouched),bool),np.ones(len(child),bool)]
    assert np.array_equal(new[:nv][~interior],v[~interior]) and np.all(new[:nv][np.unique(f[~selected])]==v[np.unique(f[~selected])])
    t=new[child].astype(float);cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(cross,axis=1);assert (area>1e-12).all()
    childn=cross/area[:,None];old_face_index=np.searchsorted(ids,parents);cos=(childn*oldn[old_face_index]).sum(1)
    assert (cos>0).all(),f'{int((cos<=0).sum())} child triangles reversed against original parent'
    # Derive lighting from the finer actual surface. Unselected face corners stay exact.
    nsum=np.zeros((len(new),3),float)
    for off in range(0,len(ff),160000):
        ix=ff[off:off+160000];tri=new[ix].astype(float);fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]
        for k in range(3):
            a=tri[:,(k+1)%3]-tri[:,k];b=tri[:,(k+2)%3]-tri[:,k];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),(a*b).sum(1));np.add.at(nsum,ix[:,k],fn*angle[:,None])
    nsum/=np.maximum(np.linalg.norm(nsum,axis=1)[:,None],1e-15);cn=nsum[child];dot=(cn*childn[:,None]).sum(2);rad=np.radians(q['normal_clamp_degrees']);tangent=cn-dot[:,:,None]*childn[:,None];tl=np.linalg.norm(tangent,axis=2);bounded=childn[:,None]*np.cos(rad)+tangent/np.maximum(tl[:,:,None],1e-15)*np.sin(rad);bounded=np.where((tl<1e-10)[:,:,None],childn[:,None],bounded);clamp=dot<np.cos(rad);cn=np.where(clamp[:,:,None],bounded,cn);nn=np.concatenate([normals[untouched],cn.astype(np.float32)])
    assert np.array_equal(ff[~affected],f[untouched]) and np.array_equal(newuv[~affected],uv[untouched]) and np.array_equal(nn[~affected],normals[untouched])
    moved=np.any(new[:nv]!=v,axis=1);foot=new[np.r_[np.flatnonzero(moved),np.arange(nv,len(new))]]*[1,-1,1];axis=abs(foot[:,0]);turn=np.max(abs(foot[:,:2]-q['turn_center_native_m']),axis=1);assert axis.min()>q['axis_guard_m'] and turn.min()>q['turn_square_guard_m']
    info=dict(selected_parent_faces=len(ids),new_vertices=len(two),new_triangles=len(ff)-len(f),child_triangles=len(child),moved_original_vertices=int(moved.sum()),maximum_old_vertex_shift_m=float(np.linalg.norm(new[:nv]-v,axis=1).max()),maximum_edge_shift_m=float(np.linalg.norm(ms,axis=1).max()),boundary_vertices=len(boundary),preserved_crease_edges=int(crease[two].sum()),minimum_child_area_m2=float(area.min()/2),maximum_child_normal_rotation_deg=float(np.degrees(np.arccos(np.clip(cos,-1,1))).max()),clamped_corners=int(clamp.sum()),minimum_axis_m=float(axis.min()),minimum_turn_square_guard_m=float(turn.min()),unselected_faces_vertices_uv_normals_exact=True)
    return dict(vertices=new,triangles=ff,material_indices=rr,corner_uv=newuv,normals=nn,affected_faces=affected,parent_faces=parent,split_edges=ep[two],new_edge_vertices=midindex[two],info=info)

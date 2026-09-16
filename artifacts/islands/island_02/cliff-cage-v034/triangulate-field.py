"""Constrained planar retriangulation inside complete canonical parent-face patches.

All existing vertices and every parent patch boundary edge stay fixed. Only diagonals
inside eligible patches change. CDT coordinates are discarded: output ancestry maps
back to exact source vertices. Constraints may not merge or insert points.
"""
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

def boundary(f):
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
    unique,count=np.unique(edges,axis=0,return_counts=True)
    assert count.max()<=2
    ring=unique[count==1];adj={}
    for a,b in ring:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
    assert all(len(x)==2 for x in adj.values())
    start=min(adj);loop=[start];prev=None;here=start
    while True:
        nxt=next(x for x in adj[here] if x!=prev)
        if nxt==start:break
        assert nxt not in loop;loop.append(nxt);prev,here=here,nxt
    assert len(loop)==len(ring)
    return loop,{tuple(e) for e in ring.tolist()}

def retessellate(d,positions,weight):
    f=d['triangles'];uv=d['uv'];parent=d['parent_faces'];nf=f.copy();nuv=uv.copy();coords=np.c_[-positions[:,1],positions[:,2]].astype(float)
    count=int(d['common_cap_face_count']);eligible=np.all(weight[f]>.001,axis=1);eligible[-count:]=False
    candidates=np.unique(parent[eligible]);records=[];skipped=[];changed_faces=[]
    for pid in candidates:
        ids=np.flatnonzero(parent==pid)
        if len(ids)<3 or not np.all(eligible[ids]):continue
        faces=f[ids];verts=np.unique(faces);xy=coords[verts];origin=xy.mean(0);xy=xy-origin
        signed=np.cross(coords[faces[:,1]]-coords[faces[:,0]],coords[faces[:,2]]-coords[faces[:,0]])
        if np.any(signed<=1e-12):skipped.append(dict(parent=int(pid),reason='Nonpositive or very small projected child area',minimum=float(signed.min())));continue
        loop,old_boundary=boundary(faces);lookup={int(v):i for i,v in enumerate(verts)};local_loop=[lookup[x] for x in loop]
        points=xy[local_loop];winding=np.sum(points[:,0]*np.roll(points[:,1],-1)-points[:,1]*np.roll(points[:,0],-1))
        if winding<0:local_loop.reverse()
        out=delaunay_2d_cdt([Vector(p) for p in xy],[],[local_loop],1,1e-10,True)
        ov,oe,of,ancestry,_,_=out
        if len(ov)!=len(verts) or any(len(x)!=1 for x in ancestry) or sorted(x[0] for x in ancestry)!=list(range(len(verts))):
            skipped.append(dict(parent=int(pid),reason='CDT would merge or introduce a vertex',input_vertices=len(verts),output_vertices=len(ov)));continue
        mapped=np.array([verts[x[0]] for x in ancestry]);newfaces=mapped[np.array(of)]
        if newfaces.shape!=faces.shape or len(np.unique(newfaces))!=len(verts):
            skipped.append(dict(parent=int(pid),reason='CDT changes face count or omits a source vertex',before=len(faces),after=len(newfaces)));continue
        _,new_boundary=boundary(newfaces);assert new_boundary==old_boundary,(pid,'Boundary changed')
        s=np.cross(coords[newfaces[:,1]]-coords[newfaces[:,0]],coords[newfaces[:,2]]-coords[newfaces[:,0]])
        assert np.all(s>0) and abs(s.sum()-signed.sum())<1e-9,(pid,'Coverage')
        tri=positions[newfaces].astype(float);area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
        cm=(positions[newfaces]*np.array([100,-100,100],np.float32)).astype(float);native_area=np.linalg.norm(np.cross(cm[:,1]-cm[:,0],cm[:,2]-cm[:,0]),axis=1)*.5
        if area.min()<=1e-10 or native_area.min()<=0:
            skipped.append(dict(parent=int(pid),reason='Proposed source/native area guard fails',source_area=float(area.min()),native_area=float(native_area.min())));continue
        assert len(np.unique(d['roles'][ids]))==1
        # Retain exact original face/corner order for surviving triangles.
        old_by_key={tuple(sorted(map(int,face))):int(i) for i,face in zip(ids,faces)}
        new_by_key={tuple(sorted(map(int,face))):face for face in newfaces};assert len(new_by_key)==len(newfaces)
        retained=set(old_by_key)&set(new_by_key);replace=sorted(old_by_key[k] for k in old_by_key.keys()-retained)
        incoming=[new_by_key[k] for k in sorted(new_by_key.keys()-retained)];assert len(replace)==len(incoming)
        vertex_uv={};spread=0
        for index,face in zip(ids,faces):
            for j,vid in enumerate(face):
                value=uv[index,j]
                if int(vid) in vertex_uv:spread=max(spread,float(abs(vertex_uv[int(vid)]-value).max()))
                else:vertex_uv[int(vid)]=value
        # All vertices share a canonical parent triangle. UV discontinuities may
        # not be smoothed across; tiny existing interpolation roundoff is logged.
        if spread>2e-6:skipped.append(dict(parent=int(pid),reason='Within-parent UV discontinuity',maximum_uv_spread=spread));continue
        for index,newface in zip(replace,incoming):
            # Stable first corner; future normal checks still inspect actual mesh.
            face=np.roll(newface,-int(np.argmin(newface)));nf[index]=face
            for j,vid in enumerate(face):
                existing=np.flatnonzero(f[index]==vid)
                nuv[index,j]=uv[index,existing[0]] if len(existing) else vertex_uv[int(vid)]
        changed_faces.extend(replace)
        records.append(dict(parent=int(pid),faces=len(ids),changed_faces=len(replace),boundary_edges=len(old_boundary),vertices=len(verts),maximum_uv_spread=spread))
    return nf,nuv,dict(method='Constrained Delaunay per complete canonical parent patch; exact input vertices and boundary edges, no added or removed vertices',eligible_parent_candidates=len(candidates),changed_faces=len(changed_faces),retriangulated_parent_patches=sum(x['changed_faces']>0 for x in records),records=records,skipped=skipped,changed_face_ids=sorted(changed_faces))

"""Rebuild eligible parent interiors and adaptively sample the unchanged33 field.

Canonical parent boundaries constrain triangulation. Internal cut intersections may
become unused; no original vertex is deleted or moved relative to33. New shared edge
samples retain canonical-reference and UV interpolation. Protected outer boundaries
and caps are excluded from refinement.
"""
from pathlib import Path
import numpy as np,json,runpy,hashlib,bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
H=Path(__file__).parent;S=H.with_name('cliff-cage-v033');P=H.with_name('cliff-cage-v029')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def cross2(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def run():
    q=json.loads((H/'config.json').read_text());source=P/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256']
    assert not (H/'adaptive-cache.npz').exists() and sha(H/'surface-field.py')==sha(S/'surface-field.py')
    with np.load(P/'SM_Island02_Sector_04.npz') as p:d={k:p[k] for k in p.files}
    with np.load(S/'SM_Island02_Sector_04.npz') as p:v=p['blender_vertices_m'].copy()
    oldv=d['blender_vertices_m'];oldf=d['triangles'];orig_count=len(oldv);changed=np.any(v!=oldv,axis=1);field=runpy.run_path(str(H/'surface-field.py'));boundary=runpy.run_path(str(H/'triangulate-field.py'))['boundary']
    mesh=bpy.data.objects['SM_Island02_Sector_04'].data;smooth=np.array([p.use_smooth for p in mesh.polygons]);parent=d['parent_faces'];oldxy=np.c_[-oldv[:,1],oldv[:,2]].astype(float)
    capcount=int(d['common_cap_face_count']);eligible=np.all(changed[oldf],axis=1);eligible[-capcount:]=False
    used=np.bincount(oldf.ravel(),minlength=len(v));candidate=np.unique(parent[eligible]);replacement={};suppressed=set();groups=[];skipped=[];changed_parents=[]
    for pid in candidate:
        ids=np.flatnonzero(parent==pid)
        if len(ids)<3 or not np.all(eligible[ids]):continue
        faces=oldf[ids];loop,oldboundary=boundary(faces);allverts=np.unique(faces);projection=oldxy[faces]
        projected=cross2(projection[:,1]-projection[:,0],projection[:,2]-projection[:,0])
        if np.any(projected<=1e-12):skipped.append(dict(parent=int(pid),reason='Nonpositive projected child area'));continue
        counts=np.bincount(faces.ravel(),minlength=len(v));interior=np.setdiff1d(allverts,loop)
        removable=interior[(interior>=int(d['original_vertex_count']))&(counts[interior]==used[interior])]
        verts=np.setdiff1d(allverts,removable);lookup={int(x):i for i,x in enumerate(verts)};local_loop=[lookup[x] for x in loop];xy=oldxy[verts];xy-=xy.mean(0)
        points=xy[local_loop]
        if np.sum(cross2(points,np.roll(points,-1,axis=0)))<0:local_loop.reverse()
        uvmap={};spread=0
        for index,face in zip(ids,faces):
            for j,vid in enumerate(face):
                val=d['uv'][index,j]
                if int(vid) in uvmap:spread=max(spread,float(abs(uvmap[int(vid)]-val).max()))
                else:uvmap[int(vid)]=val
        if spread>2e-6:skipped.append(dict(parent=int(pid),reason='UV discontinuity',spread=spread));continue
        out=delaunay_2d_cdt([Vector(x) for x in xy],[],[local_loop],1,1e-10,True);ov,_,of,ancestry,_,_=out
        if len(ov)!=len(verts) or any(len(x)!=1 for x in ancestry) or sorted(x[0] for x in ancestry)!=list(range(len(verts))):skipped.append(dict(parent=int(pid),reason='CDT ancestry changes'));continue
        mapped=np.array([verts[x[0]] for x in ancestry]);nf=mapped[np.asarray(of,dtype=np.int32)]
        if len(nf)!=len(faces)-2*len(removable):skipped.append(dict(parent=int(pid),reason='Unexpected count'));continue
        _,newboundary=boundary(nf);assert oldboundary==newboundary
        signed=cross2(oldxy[nf[:,1]]-oldxy[nf[:,0]],oldxy[nf[:,2]]-oldxy[nf[:,0]])
        if np.any(signed<=1e-12):skipped.append(dict(parent=int(pid),reason='Proposed projected area too small'));continue
        # Corner UVs carry exact existing parent provenance.
        nuv=np.array([[uvmap[int(x)] for x in face] for face in nf],np.float32)
        xyz=v[nf].astype(float);a=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
        if a.min()<=1e-10:skipped.append(dict(parent=int(pid),reason='Proposed source area guard'));continue
        if len(np.unique(smooth[ids]))!=1 or len(np.unique(d['roles'][ids]))!=1:
            skipped.append(dict(parent=int(pid),reason='Preserve mixed smoothing/material boundary'));continue
        replacement[int(ids.min())]=(nf,nuv,np.full(len(nf),pid,np.int32),np.full(len(nf),d['roles'][ids[0]],np.int32),np.full(len(nf),smooth[ids[0]],bool));suppressed.update(map(int,ids));changed_parents.append(int(pid))
        groups.append(dict(parent=int(pid),before_faces=len(faces),after_faces=len(nf),unused_interior_vertices=len(removable),boundary_edges=len(oldboundary)))
    pieces=[]
    for i in range(len(oldf)):
        if i in replacement:pieces.append(replacement[i])
        elif i not in suppressed:pieces.append((oldf[i:i+1],d['uv'][i:i+1],parent[i:i+1],d['roles'][i:i+1],smooth[i:i+1]))
    f,uv,p,roles,sm=[np.concatenate([x[k] for x in pieces]) for k in range(5)];del pieces
    ref=d['before_vertices'].copy();chart=d['stable_chart'].copy();top=d['top_values'].copy();backing=oldv.astype(float).copy();rounds=[];clamps=[];budget_stopped=False
    # Original29 piecewise surface supplies old X only in the feather band.
    def old_surface(points,pids):
        values=np.empty(len(points))
        for pid in np.unique(pids):
            query=np.flatnonzero(pids==pid);faces=oldf[parent==pid];tr=oldxy[faces];a=tr[:,0];e=tr[:,1]-a;g=tr[:,2]-a;det=cross2(e,g)
            for index in query:
                delta=points[index]-a;w1=cross2(delta,g)/det;w2=cross2(e,delta)/det;bary=np.c_[1-w1-w2,w1,w2]
                inside=np.flatnonzero((bary>=-4e-4).all(1)&(bary<=1.0004).all(1))
                if len(inside):
                    j=inside[np.argmax(bary[inside].min(1))];values[index]=bary[j]@oldv[faces[j],0]
                else:
                    # Quantizing a shared midpoint to Blender float32 may put it
                    # micrometres outside a very thin projected child triangle.
                    # Resolve old X at the closest existing segment only within
                    # the established20um physical tolerance; final field still
                    # uses the actual saved midpoint Y/Z.
                    ends=np.roll(tr,-1,axis=1);edge=ends-tr;t=np.clip(np.einsum('ijk,ijk->ij',points[index]-tr,edge)/np.einsum('ijk,ijk->ij',edge,edge),0,1)
                    nearest=tr+t[:,:,None]*edge;distance=np.linalg.norm(nearest-points[index],axis=2);j,k=np.unravel_index(np.argmin(distance),distance.shape);error=float(distance[j,k]);assert error<=2e-5,(int(pid),error)
                    aidx=faces[j,k];bidx=faces[j,(k+1)%3];values[index]=(1-t[j,k])*oldv[aidx,0]+t[j,k]*oldv[bidx,0]
                    clamps.append(dict(parent=int(pid),distance_m=error,point=points[index].tolist()))
        return values
    for iteration in range(7):
        tri=v[f].astype(float);coords=np.c_[-v[:,1],v[:,2]].astype(float);mid=tri.mean(1);target,weight=field['field'](q,np.c_[-mid[:,1],mid[:,2]])
        active=np.isin(p,changed_parents);active[-capcount:]=False
        # Shared parent-border edges may refine only when both adjoining patches
        # participate; the outside boundary stays exact.
        directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);edges,inverse=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True);edge_ids=inverse.reshape(3,-1).T
        faceids=np.tile(np.arange(len(f)),3);allowed=np.ones(len(edges),bool);np.logical_and.at(allowed,inverse,active[faceids])
        lengths=np.linalg.norm(coords[edges[:,1]]-coords[edges[:,0]],axis=1);allowed&=lengths>.012
        area2=abs(cross2(coords[f[:,1]]-coords[f[:,0]],coords[f[:,2]]-coords[f[:,0]]));face_long=np.linalg.norm(coords[f]-np.roll(coords[f],1,axis=1),axis=2).max(1)
        stable=area2/np.maximum(face_long,1e-20)>1e-4;np.logical_and.at(allowed,inverse,stable[faceids])
        potential=np.flatnonzero(allowed);selected=np.zeros(len(edges),bool)
        for fraction in (.25,.5,.75):
            e=edges[potential];sample=coords[e[:,0]]*(1-fraction)+coords[e[:,1]]*fraction;x,w=field['field'](q,sample)
            old=backing[e[:,0],0]*(1-fraction)+backing[e[:,1],0]*fraction;expected=old+w*(x-old);linear=v[e[:,0],0]*(1-fraction)+v[e[:,1],0]*fraction
            selected[potential]|=abs(expected-linear)>.0025
        # Core curvature normals catch triangular slope errors even when a
        # centroid happens to fall near the linear interpolation.
        cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm=cross/np.linalg.norm(cross,axis=1)[:,None]
        core=np.flatnonzero(active&(weight>.999999));pos=np.c_[-mid[core,1],mid[core,2]];eps=1e-4
        dy=(field['field'](q,pos+[eps,0])[0]-field['field'](q,pos-[eps,0])[0])/(2*eps);dz=(field['field'](q,pos+[0,eps])[0]-field['field'](q,pos-[0,eps])[0])/(2*eps)
        ideal=np.c_[-np.ones(len(core)),-dy,dz];ideal/=np.linalg.norm(ideal,axis=1)[:,None];angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',ideal,norm[core]),-1,1)))
        bad=core[angle>8];longest=edge_ids[bad,np.argmax(lengths[edge_ids[bad]],axis=1)];selected[longest[allowed[longest]]]=True
        picked=np.flatnonzero(selected)
        rounds.append(dict(round=iteration,marked_edges=len(picked),vertices=len(v),triangles=len(f),core_bad_angle_faces=len(bad)))
        write(H/'adaptive-progress.json',dict(stage='refining',rounds=rounds,rebuilt_groups=len(groups),skipped_groups=len(skipped)))
        if len(v)-orig_count+len(picked)>30000:
            budget_stopped=True;break
        if not len(picked):break
        e=edges[picked];new_ids=np.arange(len(v),len(v)+len(e));lookup=np.full(len(edges),-1,np.int32);lookup[picked]=new_ids;mids=lookup[edge_ids]
        nv=((v[e[:,0]].astype(float)+v[e[:,1]])*.5).astype(np.float32);newxy=np.c_[-nv[:,1],nv[:,2]].astype(float)
        first_face=np.full(len(edges),len(f),np.int32);np.minimum.at(first_face,inverse,faceids);oldx=old_surface(newxy,p[first_face[picked]])
        nv[:,0]=field['evaluate'](q,newxy,oldx,np.ones(len(e)))
        v=np.vstack([v,nv]);ref=np.vstack([ref,(ref[e[:,0]]+ref[e[:,1]])*.5]);chart=np.vstack([chart,(chart[e[:,0]]+chart[e[:,1]])*.5]);top=np.r_[top,(top[e[:,0]]+top[e[:,1]])*.5];backing=np.vstack([backing,np.c_[oldx,nv[:,1],nv[:,2]]])
        nextf=[];nextuv=[];nextp=[];nextr=[];nexts=[]
        for i,face in enumerate(f):
            m=mids[i];number=int(np.sum(m>=0));corners=uv[i]
            if number==0:faces=[face];uvs=[corners]
            else:
                rotation=int(np.flatnonzero(m>=0)[0]) if number==1 else int((np.flatnonzero(m<0)[0]+1)%3) if number==2 else 0
                a,b,c=np.roll(face,-rotation);ab,bc,ca=np.roll(m,-rotation);au,bu,cu=np.roll(corners,-rotation,axis=0);abu=(au+bu)*.5;bcu=(bu+cu)*.5;cau=(cu+au)*.5
                if number==1:faces=[[a,ab,c],[ab,b,c]];uvs=[[au,abu,cu],[abu,bu,cu]]
                elif number==3:faces=[[a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]];uvs=[[au,abu,cau],[abu,bu,bcu],[cau,bcu,cu],[abu,bcu,cau]]
                else:
                    # Split the residual quadrilateral along its shorter diagonal.
                    if np.linalg.norm(v[a,1:]-v[bc,1:])<=np.linalg.norm(v[ab,1:]-v[c,1:]):faces=[[ab,b,bc],[a,ab,bc],[a,bc,c]];uvs=[[abu,bu,bcu],[au,abu,bcu],[au,bcu,cu]]
                    else:faces=[[ab,b,bc],[a,ab,c],[ab,bc,c]];uvs=[[abu,bu,bcu],[au,abu,cu],[abu,bcu,cu]]
            nextf.extend(faces);nextuv.extend(uvs);nextp.extend([p[i]]*len(faces));nextr.extend([roles[i]]*len(faces));nexts.extend([sm[i]]*len(faces))
        f=np.asarray(nextf,np.int32);uv=np.asarray(nextuv,np.float32);p=np.asarray(nextp,np.int32);roles=np.asarray(nextr,np.int32);sm=np.asarray(nexts,bool)
    assert np.array_equal(v[:orig_count],np.load(S/'SM_Island02_Sector_04.npz')['blender_vertices_m'])
    assert np.array_equal(f[-capcount:],oldf[-capcount:]) and np.array_equal(v[d['common_cap_vertex_ids']],oldv[d['common_cap_vertex_ids']])
    data=dict(d,blender_vertices_m=v,triangles=f,uv=uv,parent_faces=p,roles=roles,before_vertices=ref,stable_chart=chart,top_values=top,parent29_surface_vertices=backing)
    out=H/'adaptive-cache.npz';np.savez_compressed(out,**data,construction_smooth=sm)
    r=dict(result='ADAPTIVE_TRIANGULATION_CACHED_READ_ONLY',source_sha256=sha(source),field_sha256=sha(H/'surface-field.py'),script_sha256=sha(Path(__file__)),vertices=len(v),triangles=len(f),added_vertices=len(v)-orig_count,added_triangles=len(f)-len(oldf),all_original_positions_exact33=True,groups=groups,skipped=skipped,rounds=rounds,budget_stopped=budget_stopped,refinement_converged=not budget_stopped and not len(picked),backing_projection_clamps=clamps,unused_vertices=int(len(v)-len(np.unique(f))),cache_sha256=sha(out),source_unchanged=not bpy.data.is_dirty)
    write(H/'adaptive-report.json',r);return {k:x for k,x in r.items() if k not in ('groups','skipped','backing_projection_clamps')}|dict(groups=len(groups),skipped=len(skipped),clamps=len(clamps),maximum_clamp_m=max([x['distance_m'] for x in clamps],default=0))

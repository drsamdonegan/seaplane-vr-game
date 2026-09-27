"""Blender MCP: refine and fair the connecting band while locking real seams."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent

def subdivide(v,f,active,locked_edges):
    directed=np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1)
    edges,inv,counts=np.unique(np.sort(directed.reshape(-1,2),axis=1),axis=0,return_inverse=True,return_counts=True)
    faceedges=inv.reshape(-1,3);near=np.zeros(len(edges),bool);near[faceedges[active].ravel()]=True
    # Keep the exact outer boundary and every edge shared with the reviewed core.
    fixed=np.zeros(len(edges),bool)
    for k,e in enumerate(edges):fixed[k]=tuple(e) in locked_edges
    take=near&~fixed&(np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)>.55)
    mids=np.full(len(edges),-1,int);mids[take]=np.arange(take.sum())+len(v)
    v=np.vstack([v,v[edges[take]].mean(1)]);out=[];flags=[]
    for face,mid,flag in zip(f,mids[faceedges],active):
        a,b,c=face;u,w,t=mid;code=(u>=0)+2*int(w>=0)+4*int(t>=0)
        if code==0:row=[(a,b,c)]
        elif code==1:row=[(a,u,c),(u,b,c)]
        elif code==2:row=[(a,b,w),(a,w,c)]
        elif code==4:row=[(a,b,t),(b,c,t)]
        elif code==3:row=[(u,b,w),(a,u,c),(u,w,c)]
        elif code==5:row=[(a,u,t),(u,b,c),(u,c,t)]
        elif code==6:row=[(t,w,c),(a,b,t),(b,w,t)]
        else:row=[(a,u,t),(u,b,w),(t,w,c),(u,w,t)]
        out.extend(row);flags.extend([flag]*len(row))
    return v,np.array(out,int),np.array(flags,bool),int(take.sum())

def main():
    assert not bpy.data.is_dirty
    source=H/'retained-collar/HomeEastGeology.blend';bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    d=np.load(H/'retained-collar/joined-geometry.npz');v=d['vertices'];f=d['triangles'];proof=json.loads((H/'retained-collar/joined-candidate.json').read_text());r=proof['retained_original_collar_triangles'];c=proof['core_triangles']
    active=np.arange(len(f))<r;active[r+c:]=True
    core=f[~active];ce=np.sort(np.concatenate([core[:,[0,1]],core[:,[1,2]],core[:,[2,0]]]),axis=1);ce,ct=np.unique(ce,axis=0,return_counts=True)
    boundary=d['perimeter'];lockedges=np.vstack([boundary,ce[ct==1]]);locked_edges=set(map(tuple,np.sort(lockedges,axis=1)));lock=np.unique(lockedges);original=v[lock].copy();core_original=v[np.unique(core)].copy();steps=[]
    for _ in range(4):
        v,f,active,n=subdivide(v,f,active,locked_edges);steps.append(n)
        if not n:break
    # Positive-weight surface relaxation removes the triangular pinches without
    # moving the shoreline, crest or already reviewed detailed core.
    band=f[active];e=np.unique(np.sort(np.concatenate([band[:,[0,1]],band[:,[1,2]],band[:,[2,0]]]),axis=1),axis=0);ii=np.r_[e[:,0],e[:,1]];jj=np.r_[e[:,1],e[:,0]]
    free=np.setdiff1d(np.unique(band),lock);degree=np.bincount(ii,minlength=len(v));before=v.copy()
    initial_area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5
    assert initial_area.min()>1e-9,float(initial_area.min())
    limited=0
    for _ in range(36):
        avg=np.column_stack([np.bincount(ii,weights=v[jj,k],minlength=len(v)) for k in range(3)])/np.maximum(degree,1)[:,None]
        proposed=v.copy();proposed[free]=.38*v[free]+.62*avg[free]
        normal=np.cross(v[band[:,1]]-v[band[:,0]],v[band[:,2]]-v[band[:,0]])
        for backtrack in range(100):
            pn=np.cross(proposed[band[:,1]]-proposed[band[:,0]],proposed[band[:,2]]-proposed[band[:,0]])
            bad=(np.linalg.norm(pn,axis=1)<np.maximum(2.01e-9,.1*np.linalg.norm(normal,axis=1)))|((pn*normal).sum(1)<0)
            if not bad.any():break
            ids=np.unique(band[bad]);proposed[ids]=v[ids];limited+=len(ids)
        assert not bad.any(),int(bad.sum())
        v=proposed
    assert np.array_equal(v[lock],original) and np.array_equal(v[np.unique(core)],core_original)
    normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(normals,axis=1)*.5;assert area.min()>1e-9
    edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);edges,ct=np.unique(edges,axis=0,return_counts=True);assert ct.max()==2
    assert set(map(tuple,edges[ct==1]))==set(map(tuple,boundary))
    directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);assert len(np.unique(directed,axis=0))==len(directed)
    mesh=bpy.data.meshes.new('HomeCoastFaired03');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();bpy.data.objects['SM_HomeEastGeology01'].data=mesh
    for p in mesh.polygons:p.use_smooth=True
    uv=mesh.uv_layers.new(name='UV0WorldPlanar');profile=np.load(H.with_name('home-geology-v002')/'refined-geometry.npz');dist=np.interp(np.arctan2(v[:,1]-105,v[:,0]),profile['angles'],profile['distances'])
    for l in mesh.loops:uv.data[l.index].uv=(dist[l.vertex_index]/8,v[l.vertex_index,2]/8)
    proof.update(result='FAIRED_SEAM_SOURCE_REVIEW_PENDING',vertices=len(v),triangles=len(f),band_triangles=int(active.sum()),subdivision_new_vertices=steps,relax_iterations=36,limited_vertex_steps=limited,max_band_movement_m=float(np.linalg.norm(v-before,axis=1).max()),minimum_area_m2=float(area.min()),perimeter_edges=len(boundary),original_outer_positions_exact=True,original_outer_edges_exact=True,core_exact=True,retained_collar_positions_exact=False)
    (H/'faired-candidate.json').write_text(json.dumps(proof,indent=2));np.savez_compressed(H/'faired-geometry.npz',vertices=v,triangles=f,band=active,perimeter=boundary)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastGeology.blend'),compress=True);return proof

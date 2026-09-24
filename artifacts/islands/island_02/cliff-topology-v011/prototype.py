"""Refine the smooth soil-assigned shoulder in its existing 3D topology, then expose rock."""
from pathlib import Path
import bpy,numpy as np,json,runpy,importlib.util,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and not (H/'candidate.npz').exists();started=time.monotonic()
    old=np.load(H.with_name('cliff-topology-v010')/'attempt1-rock-only/candidate.npz');v=old['vertices'];f=old['triangles'];roles=old['material_indices'];parentfaces=old['parent_face_ids'];support=np.load(H/'root-support-faces.npz')['protected_vertices'];protected=np.flatnonzero(np.isin(old['parent_vertex_ids'],support));t=v[f].astype(float);mid=t.mean(1);xy=mid[:,:2]*[1,-1]-q['center_native_m'];a=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360;r=np.linalg.norm(xy,axis=1);normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);normal/=np.linalg.norm(normal,axis=1)[:,None]
    selected=(roles==2)&(a>194)&(a<218)&(mid[:,2]>38)&(r<88)&(normal[:,2]<.92)&~np.isin(f,protected).any(1);assert selected.sum()>1000
    face_uv=old['corner_uv'][selected].astype(float);sf=f[selected];ids=np.unique(sf);inverse=np.full(len(v),-1,np.int32);inverse[ids]=np.arange(len(ids));tri=inverse[sf];base=v[ids].astype(float);globalids=ids.copy();original_count=len(ids)
    ed=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);edges,count=np.unique(np.sort(ed,1),axis=0,return_counts=True);boundary=edges[count==1];seam=np.unique(boundary);aa=base[boundary[:,0]];ab=base[boundary[:,1]]-aa
    def distance(p):
        out=[]
        for off in range(0,len(p),256):
            pp=p[off:off+256];t=np.clip(((pp[:,None]-aa)*ab).sum(2)/np.maximum((ab*ab).sum(1),1e-20),0,1);out.extend(np.linalg.norm(pp[:,None]-(aa+ab*t[:,:,None]),axis=2).min(1))
        return np.array(out)
    field=runpy.run_path(str(H.with_name('cliff-panel-v005')/'fracture-field.py'));ramp=field['ramp'];spec=importlib.util.spec_from_file_location('_shoulder_scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':q['scan']});tex=scan.FIELD
    def evaluate(p):
        xy=p[:,:2]*[1,-1]-q['center_native_m'];theta=np.arctan2(xy[:,1],xy[:,0])%(2*np.pi);u=theta*66;z=p[:,2];angle=np.degrees(theta);su=u+.65*np.sin(u*.06)+.4*np.sin(z*.17);sz=z+.5*np.sin(u*.047+.8);sector=ramp((angle-90)/18);su+=sector*(5.7+.012*(u-125)*(z-25)/20+.8*np.sin(u*.071+z*.09));sz+=sector*(3.9+1.4*np.sin(u*.052+.7)+.06*(u-135));flank=ramp((angle-172)/28);su+=flank*(4.1+.06*(z-25)+.7*np.sin(u*.041));sz+=flank*(-2.6+.045*(u-220)+1.1*np.sin(u*.057+.4))
        tx=(su/18.3%1)*tex.shape[1];tz=(sz/18.3%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0];relief=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*4;weights=ramp(distance(p)/.8);rr=np.linalg.norm(xy,axis=1)-np.clip(relief,-1.1,1.1)*weights
        return np.c_[rr*np.cos(theta),-rr*np.sin(theta)-161.16,z]
    rounds=[]
    # Conforming refinement is confined to the inspected smooth shoulder, never
    # the old folded cliff field. The source plane supplies each new base point.
    for iteration in range(4):
        ee=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);edges,inv,count=np.unique(np.sort(ee,1),axis=0,return_inverse=True,return_counts=True);faceedges=inv.reshape(3,-1).T;length=np.linalg.norm(base[edges[:,0]]-base[edges[:,1]],axis=1);chosen=np.flatnonzero((count==2)&(length>.16));newids=np.arange(len(base),len(base)+len(chosen),dtype=np.int32);split=np.full(len(edges),-1,np.int32);split[chosen]=newids;base=np.r_[base,base[edges[chosen]].mean(1)];smap=split[faceedges];out=[];out_uv=[]
        for t,s,tu in zip(tri,smap,face_uv):
            n=int((s>=0).sum())
            if n==0:out.append(t.tolist());out_uv.append(tu);continue
            if n==1:
                k=int(np.flatnonzero(s>=0)[0]);a,b,c=np.roll(t,-k);abid=s[k];parts=[[a,abid,c],[abid,b,c]]
            elif n==2:
                k=int(np.flatnonzero(s<0)[0]);a,b,c=np.roll(t,-k);bc=s[(k+1)%3];ca=s[(k+2)%3];parts=[[c,ca,bc],[a,b,bc],[a,bc,ca]]
            else:
                a,b,c=t;abid,bc,ca=s;parts=[[a,abid,ca],[abid,b,bc],[ca,bc,c],[abid,bc,ca]]
            lookup={int(t[k]):tu[k] for k in range(3)}
            for k in range(3):
                if s[k]>=0:lookup[int(s[k])]=(tu[k]+tu[(k+1)%3])/2
            out.extend(parts);out_uv.extend([[lookup[int(x)] for x in part] for part in parts])
        tri=np.array(out,np.int32);face_uv=np.array(out_uv,float);rounds.append(dict(round=iteration+1,split_edges=len(chosen),faces=len(tri)))
        if not len(chosen):break
    xyz=evaluate(base);xyz[seam]=base[seam];vv=np.r_[v,xyz[original_count:].astype(np.float32)];vv[globalids]=xyz[:original_count].astype(np.float32);mapping=np.r_[globalids,np.arange(len(v),len(vv),dtype=np.int32)];pf=mapping[tri];retained=~selected;ff=np.r_[f[retained],pf];affected=np.r_[old['affected_faces'][retained],np.ones(len(pf),bool)];pids=np.r_[parentfaces[retained],np.full(len(pf),-1,np.int32)]
    xy=base[:,:2]*[1,-1]-q['center_native_m'];uv=np.c_[np.arctan2(xy[:,1],xy[:,0])%(2*np.pi)*66,base[:,2]]/4
    assert np.array_equal(vv[f[retained]],v[f[retained]]),'Original outside geometry must stay exact'
    np.savez_compressed(H/'candidate.npz',vertices=vv,triangles=ff,material_indices=np.r_[roles[retained],np.full(len(pf),2,np.int32)],corner_uv=np.r_[old['corner_uv'][retained],face_uv.astype(np.float32)],normals=np.r_[old['normals'][retained],np.zeros((len(pf),3,3),np.float32)],affected_faces=affected,parent_face_ids=pids,parent_vertex_ids=np.r_[old['parent_vertex_ids'],np.full(len(vv)-len(v),-1,np.int32)],seam_parent_vertex_ids=np.union1d(old['seam_parent_vertex_ids'],old['parent_vertex_ids'][globalids[seam]]))
    out=dict(result='CREST_AND_SHOULDER_CANDIDATE',source_saved=False,native_accepted=False,vertices=len(vv),triangles=len(ff),ground_parent_faces_replaced=int(selected.sum()),new_shoulder_faces=len(pf),exposed_shoulder_preserves_ground_role=True,shoulder_seam_vertices_exact=len(seam),unchanged_parent_faces=int((~affected).sum()),maximum_shoulder_radial_shift_m=float(np.linalg.norm(xyz-base,axis=1).max()),rounds=rounds,scope='Attempt1 connected upper rock plus conformingly refined originally smooth ground shoulder. Lower detailed wall, actual support fans, all plants and all outside faces exact. Original 3D base preserved under measured relief; no smoothing or normal relaxation.',elapsed=time.monotonic()-started);(H/'geometry-review.json').write_text(json.dumps(out,indent=2)+'\n');check=np.load(H/'candidate.npz');prior=np.load(H.with_name('cliff-topology-v010')/'candidate.npz');exact_keys=['vertices','triangles','normals','affected_faces','parent_face_ids','parent_vertex_ids','seam_parent_vertex_ids'];assert all(np.array_equal(check[k],prior[k]) for k in exact_keys);proof=dict(result='SOURCE11_GEOMETRY_IDENTICAL_TO10',exact_arrays=exact_keys,source10_candidate_sha256=__import__('hashlib').sha256((H.with_name('cliff-topology-v010')/'candidate.npz').read_bytes()).hexdigest(),only_material_roles_and_uvs_changed=True);(H/'attribute-correction-proof.json').write_text(json.dumps(proof,indent=2)+'\n');return out

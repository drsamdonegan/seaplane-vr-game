"""Read-only source triangle ray checks for the newly changed rock planes."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('massing-v035')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    out=H/'focus-contact-proof.json';assert not out.exists()
    q=json.loads((H/'config.json').read_text());export=json.loads((H/'export-manifest.json').read_text());r=json.loads((H/'source-contact-rays.json').read_text());assert sha(H/'DriftwoodCove_CliffCage.blend')==r['source_sha256']==export['source_sha256']
    meshes=[]
    for p in sorted(S.glob('SM_Island02_*.npz')):
        use=H/p.name if (H/p.name).exists() else p
        with np.load(use) as d:v=d['blender_vertices_m'].astype(float);f=d['triangles'];tri=v[f]
        meshes.append((p.stem,tri,tri.min(1),tri.max(1)))
    assert len(meshes)==18
    def first(a,b):
        direction=b-a;best=None
        for name,tri,lo,hi in meshes:
            ids=np.flatnonzero(np.all(hi>=np.minimum(a,b)-1e-9,axis=1)&np.all(lo<=np.maximum(a,b)+1e-9,axis=1))
            if not len(ids):continue
            x=tri[ids];e1=x[:,1]-x[:,0];e2=x[:,2]-x[:,0];p=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,p);valid=abs(det)>1e-14
            inv=np.zeros(len(det));inv[valid]=1/det[valid];tvec=a-x[:,0];u=np.einsum('ij,ij->i',tvec,p)*inv;cross=np.cross(tvec,e1);v=np.einsum('j,ij->i',direction,cross)*inv;t=np.einsum('ij,ij->i',e2,cross)*inv
            valid&=(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(t>=0)&(t<=1)
            hit=np.flatnonzero(valid)
            if len(hit):
                i=hit[np.argmin(t[hit])];item=(float(t[i]),name,int(ids[i]),a+t[i]*direction)
                if best is None or item[0]<best[0]:best=item
        return best
    with np.load(H/'SM_Island02_Sector_04.npz') as d:
        v=d['blender_vertices_m'].astype(float);f=d['triangles'];chart=d['stable_chart'];roles=d['roles']
    tri=v[f];centres=tri.mean(1);n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(n,axis=1)/2;n/=np.linalg.norm(n,axis=1)[:,None]
    controls=json.loads((H/'surface-controls.json').read_text())
    cv=np.array(controls['control_vertices']);cf=np.array(controls['triangles']);targets=cv[cf].mean(1)
    wanted=[];uc=-centres[:,1]
    for i,(y,z,x) in enumerate(targets):
        if 169.9<y<178.1 and 14.5<z<20.3:
            wanted.append(('plane-'+str(i),float(y),float(z),'bedding'))
    assert len(wanted)>=24
    added=[];used=set();obstructions=[]
    for label,at_u,at_z,side in wanted:
        mask=(abs(uc-at_u)<1.25)&(abs(centres[:,2]-at_z)<.85)&(area>1e-5)&(n[:,0]<-.1)
        mask&=(abs(uc-at_u)<.6)&(abs(centres[:,2]-at_z)<.3)
        ids=np.array([i for i in np.flatnonzero(mask) if int(i) not in used]);assert len(ids),label
        face=int(ids[np.argmin((uc[ids]-at_u)**2+(centres[ids,2]-at_z)**2*4)]);used.add(face)
        point=centres[face];segments=[]
        # A long normal segment inside a concave recess may cross the opposite
        # face before the selected surface. Use the longest locally unobstructed
        # contact segment, retaining every attempted length in the proof.
        for half_length in (.4,.1,.025,.00625):
            a=point+n[face]*half_length;b=point-n[face]*half_length;hit=first(a,b)
            good=bool(hit and hit[1]=='SM_Island02_Sector_04' and np.linalg.norm(hit[3]-point)<.002)
            segments.append(dict(half_length_m=half_length,selected_surface_first=good,first_triangle=hit[2] if hit else None))
            if good:break
        direction='geometric_normal'
        if not good:
            # Keep the obstructing first hit as an additional native query,
            # then approach the selected height-field face along lagoon X.
            assert hit and hit[1]=='SM_Island02_Sector_04',(label,hit)
            obstruction=dict(label='stepped35-obstruction-'+label,mesh=hit[1],material_slot=int(roles[hit[2]]),start_m=(a*[1,-1,1]).tolist(),end_m=(b*[1,-1,1]).tolist(),hit_m=(hit[3]*[1,-1,1]).tolist(),source_triangle=hit[2],selected_triangle=face,selected_point_m=(point*[1,-1,1]).tolist(),occlusion_distance_m=float(np.linalg.norm(hit[3]-point)),method='Retained obstructing normal-segment first hit against all18 source meshes')
            obstructions.append(obstruction)
            direction='lagoon_x';a=point+np.array([-.4,0,0]);b=point+np.array([.4,0,0]);hit=first(a,b)
        assert hit and hit[1]=='SM_Island02_Sector_04' and np.linalg.norm(hit[3]-point)<.002,(label,face,point.tolist(),hit,direction)
        record=dict(label='stepped35-'+label,mesh=hit[1],material_slot=int(roles[face]),start_m=(a*[1,-1,1]).tolist(),end_m=(b*[1,-1,1]).tolist(),hit_m=(hit[3]*[1,-1,1]).tolist(),source_triangle=hit[2],method='Moller-Trumbore first-hit segment against all18 current source meshes', surface_normal_blender=n[face].tolist(), target_local_yz=[at_u,at_z], actual_local_yz=[float(uc[face]),float(point[2])],direction=direction)
        record.update(normal_segment_attempts=segments,normal_ray_half_length_m=half_length)
        added.append(record)
    assert len({x['source_triangle'] for x in added})==len(added)
    proof=dict(source_sha256=r['source_sha256'],distributed_rays=len(r['rays']),focused_rays=added,obstructing_first_hit_queries=obstructions,all_source_meshes=18,limitation='Alternate X direction verifies the selected source face, while obstructing normal-segment first hits are tested separately. No global nonintersection claim.')
    out.write_text(json.dumps(proof,indent=2)+'\n')
    r['rays']+=added+obstructions;r['coverage'][0]['rays']+=len(added)+len(obstructions);r['focused_contact_proof_sha256']=sha(out)
    (H/'source-contact-rays.json').write_text(json.dumps(r,indent=2)+'\n');export['contacts_sha256']=sha(H/'source-contact-rays.json');(H/'export-manifest.json').write_text(json.dumps(export,indent=2)+'\n')
    print(json.dumps(dict(result='FOCUSED_SOURCE_CONTACTS_VERIFIED',distributed=proof['distributed_rays'],focused=len(added),obstructions=obstructions,total=len(r['rays']))))
if __name__=='__main__':run()

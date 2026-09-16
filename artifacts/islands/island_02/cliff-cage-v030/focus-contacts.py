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
    xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m'];uc=u[f].mean(1)
    wanted=[]
    for spec in q['fracture_group']:
        if spec['amplitude']<0:continue
        left,right=spec['u'];bottom,top=spec['z'];cu,cz=spec['centre'];bd,td=spec['dip'];ls,rs=spec['end_shear'];br,tr,lr,rr=spec['ramp']
        for label,t,side in [('front-left',.3,'front'),('front-center',.5,'front'),('front-right',.7,'front'),('lower-left',.35,'lower'),('lower-right',.65,'lower'),('upper-left',.35,'upper'),('upper-right',.65,'upper')]:
            at_u=left+t*(right-left);at_z=cz if side=='front' else bottom+bd*(at_u-cu)+br*.35 if side=='lower' else top+td*(at_u-cu)-tr*.35
            wanted.append((spec['name']+'-'+label,at_u,at_z,side))
    recess=q['fracture_group'][-1]
    for i,at_z in enumerate([15.9,16.8,17.7,18.6,19.2]):
        at_u=sum(recess['u'])/2+recess['end_shear'][0]*(at_z-recess['centre'][1]);wanted.append(('oblique-contact-'+str(i),at_u,at_z,'recess'))
    added=[];used=set()
    for label,at_u,at_z,side in wanted:
        mask=(abs(uc-at_u)<1.25)&(abs(centres[:,2]-at_z)<.85)&(area>1e-5)&(n[:,0]<-.1)
        if side=='lower':mask&=n[:,2]<-.12
        elif side=='upper':mask&=n[:,2]>.12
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
        assert hit and hit[1]=='SM_Island02_Sector_04' and np.linalg.norm(hit[3]-point)<.002,(label,hit)
        record=dict(label='fracture30-'+label,mesh=hit[1],material_slot=int(roles[face]),start_m=(a*[1,-1,1]).tolist(),end_m=(b*[1,-1,1]).tolist(),hit_m=(hit[3]*[1,-1,1]).tolist(),source_triangle=hit[2],method='Moller-Trumbore first-hit segment against all18 current source meshes', surface_normal_blender=n[face].tolist(), target_chart_uz=[at_u,at_z], actual_chart_uz=[float(uc[face]),float(point[2])])
        record.update(normal_segment_attempts=segments,normal_ray_half_length_m=half_length)
        added.append(record)
    assert len({x['source_triangle'] for x in added})==len(added)
    proof=dict(source_sha256=r['source_sha256'],distributed_rays=len(r['rays']),focused_rays=added,all_source_meshes=18)
    out.write_text(json.dumps(proof,indent=2)+'\n')
    r['rays']+=added;r['coverage'][0]['rays']+=len(added);r['focused_contact_proof_sha256']=sha(out)
    (H/'source-contact-rays.json').write_text(json.dumps(r,indent=2)+'\n');export['contacts_sha256']=sha(H/'source-contact-rays.json');(H/'export-manifest.json').write_text(json.dumps(export,indent=2)+'\n')
    print(json.dumps(dict(result='FOCUSED_SOURCE_CONTACTS_VERIFIED',distributed=proof['distributed_rays'],focused=len(added),total=len(r['rays']))))
if __name__=='__main__':run()

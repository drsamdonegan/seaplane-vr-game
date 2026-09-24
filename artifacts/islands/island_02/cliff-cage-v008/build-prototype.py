"""Construct connected short ledge polylines; no independent noise on wall vertices."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def h(i,j=0):
    a=np.sin(np.asarray(i)*127.1+np.asarray(j)*311.7+41.3)*43758.5453
    return a-np.floor(a)
def build():
    q=json.loads((H/'config.json').read_text());p=R/q['base_cage']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==q['base_cage_sha256']
    d=np.load(p);bv=d['control_vertices_m'];bf=d['control_triangles'];bc=d['control_coordinates'];us=np.arange(-23,29.001,q['u_step_m']);us=np.r_[us,29.] if us[-1]<29 else us
    # Each interface owns one shared, irregular polyline across the entire patch.
    # Adjacent bed faces reuse it exactly. Coarse geological controls, not existing
    # triangle indices, determine their height and inherited depth.
    levels=[-3.];j=0
    while levels[-1]<52:
        lo,hi=q['bed_height_range_m'];levels.append(levels[-1]+lo+(hi-lo)*float(h(j,8)));j+=1
    levels=np.asarray(levels);spacing=q['edge_control_spacing_m'];knots=np.arange(-28,35,spacing);ii=np.arange(len(knots));rows=[];bed_ids=[]
    zedges=[];depths=[];lips=[]
    for j,z in enumerate(levels):
        long=q['edge_wander_m']*(2*h(ii//2,j//3)-1)
        short=q['edge_wander_m']*.4*(2*h(ii,j)-1)
        local_height=min(levels[j]-levels[j-1] if j else levels[1]-levels[0],levels[j+1]-levels[j] if j+1<len(levels) else levels[-1]-levels[-2])
        shift=np.interp(us,knots,np.clip(long+short,-.32*local_height,.32*local_height))
        zedges.append(z-.022*us+shift)
        inherited=q['inherited_depth_range_m']*(.65*(2*h(ii,j//4)-1)+.35*(2*h(ii,j)-1))
        depths.append(np.interp(us,knots,inherited))
        # Lips end in the surface rather than encircling a rock polygon. A broad
        # fracture corridor cuts across several neighbouring beds.
        exposed=np.maximum(0,(h(ii,j)-.34)/.66)
        corridor=1-np.maximum(0,1-abs(knots-(4+3*np.sin(j*.08)))/3.5)*.85
        lips.append(np.interp(us,knots,q['local_ledge_depth_m']*exposed*corridor))
    zedges=np.asarray(zedges);depths=np.asarray(depths);lips=np.asarray(lips)
    assert np.min(np.diff(zedges,axis=0))>.05,'Crossed bedding interfaces'
    for j in range(len(levels)-1):
        # Shared lower edge, front plane, chipped upper edge and narrow recess.
        # No mandatory return to one global baseline after each bed.
        for t in (0,.70,.91):
            z=zedges[j]*(1-t)+zedges[j+1]*t
            dep=depths[j]*(1-t)+depths[j+1]*t
            if t==.70:dep-=lips[j]
            if t==.91:dep-=lips[j]*.55
            rows.append(np.c_[us,z,dep]);bed_ids.append(j)
    rows.append(np.c_[us,zedges[-1],depths[-1]]);bed_ids.append(len(levels)-2)
    bottom=np.asarray([bc[bc[:,0]==u,1].min() for u in np.unique(bc[:,0])]);top=np.asarray([bc[bc[:,0]==u,1].max() for u in np.unique(bc[:,0])])
    rows.insert(0,np.c_[us,np.interp(us,np.unique(bc[:,0]),bottom),depths[0]])
    rows.append(np.c_[us,np.interp(us,np.unique(bc[:,0]),top),depths[-1]])
    grid=np.asarray(rows);points=grid[:,:,:2].reshape(-1,2);owner=np.full(len(points),-1);target=np.zeros((len(points),3))
    for k,tri in enumerate(bf):
        c=bc[tri];inv=np.linalg.inv(np.stack((c[1]-c[0],c[2]-c[0]),axis=1));b=(points-c[0])@inv.T
        ids=np.flatnonzero((owner<0)&(b[:,0]>=-1e-8)&(b[:,1]>=-1e-8)&(b.sum(1)<=1+1e-8));v=b[ids]
        target[ids]=(1-v.sum(1))[:,None]*bv[tri[0]]+v[:,0,None]*bv[tri[1]]+v[:,1,None]*bv[tri[2]];owner[ids]=k
    assert np.all(owner>=0),dict(missing=int((owner<0).sum()),range=points[owner<0][:8].tolist())
    target[:,0]+=grid[:,:,2].ravel();target[:,2]=points[:,1]
    nr,nc=grid.shape[:2];faces=[]
    for j in range(nr-1):
        for i in range(nc-1):
            a=j*nc+i;b=a+1;c=b+nc;dd=a+nc
            faces.extend(((a,b,c),(a,c,dd)))
    faces=np.asarray(faces,np.int32);assert np.all(np.cross(points[faces[:,1]]-points[faces[:,0]],points[faces[:,2]]-points[faces[:,0]])>0)
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=target,control_coordinates=points,control_triangles=faces,z_m=d['z_m'],boundaries_u_m=d['boundaries_u_m'])
    np.savez_compressed(H/'bed-edges.npz',u_m=us,z_m=zedges,inherited_depth_m=depths,local_lip_m=lips)
    report=dict(result='IRREGULAR_CONNECTED_BED_PROTOTYPE',vertices=len(target),triangles=len(faces),beds=len(levels)-1,minimum_bed_gap_m=float(np.min(np.diff(zedges,axis=0))),source_sha256=q['source_sha256'],base_cage_sha256=q['base_cage_sha256'],face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest(),scope='Supporting source surface only. Existing wall triangle interpolation and fixed fades are provisional; not final topology, perimeter, visual or native acceptance.')
    (H/'prototype-build.json').write_text(json.dumps(report,indent=2)+'\n');return report

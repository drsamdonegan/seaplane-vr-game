"""Planar geological bed fronts with short irregular shared chipped connectors."""
from pathlib import Path
import numpy as np,json,hashlib,runpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def build():
    q=json.loads((H/'config.json').read_text());base=R/q['base_cage'];assert hashlib.sha256(base.read_bytes()).hexdigest()==q['base_cage_sha256']
    d=np.load(base);v=d['control_vertices_m'];f=d['control_triangles'];co=d['control_coordinates'];old=H.with_name('cliff-cage-v008');edges=np.load(old/'bed-edges.npz');u=edges['u_m'];z=edges['z_m'];depth=edges['inherited_depth_m'];lip=edges['local_lip_m'];hash_value=runpy.run_path(str(old/'build-prototype.py'))['h']
    def sample(points):
        owner=np.full(len(points),-1);out=np.zeros((len(points),3))
        for k,tri in enumerate(f):
            c=co[tri];b=(points-c[0])@np.linalg.inv(np.stack((c[1]-c[0],c[2]-c[0]),axis=1)).T
            ids=np.flatnonzero((owner<0)&(b[:,0]>=-1e-8)&(b[:,1]>=-1e-8)&(b.sum(1)<=1+1e-8));bb=b[ids]
            out[ids]=(1-bb.sum(1))[:,None]*v[tri[0]]+bb[:,0,None]*v[tri[1]]+bb[:,1,None]*v[tri[2]];owner[ids]=k
        assert np.all(owner>=0);return out
    # Physical Y is fixed along each structural joint. Within a front quad,
    # X = a*Y + b*Z + c exactly, even where the shared bedding edge wanders.
    yy=sample(np.c_[u,np.full(len(u),25.)])[:,1]
    assert np.all(np.diff(yy)<0)
    x=np.asarray([sample(np.c_[u,row])[:,0] for row in z])+depth
    rows=[];coords=[];body_strips=[];lean=[]
    for j in range(len(z)-1):
        t=.80+.09*float(hash_value(j,45));slope=float(np.median((x[j+1]-x[j])/(z[j+1]-z[j])))+.12*(2*float(hash_value(j,29))-1);lean.append(slope)
        start=np.c_[x[j],yy,z[j]];topz=(1-t)*z[j]+t*z[j+1];topx=x[j]+slope*(topz-z[j])-lip[j]*0
        body_strips.append(len(rows));rows.extend((start,np.c_[topx,yy,topz]));coords.extend((np.c_[u,z[j]],np.c_[u,topz]))
        # The narrow weathered connector may have deliberate triangular facets;
        # those cannot propagate diagonally across the much larger bed front.
        bevelz=.96*z[j+1]+.04*z[j];bevelx=topx*.30+x[j+1]*.70-lip[j]*.12
        rows.append(np.c_[bevelx,yy,bevelz]);coords.append(np.c_[u,bevelz])
    rows.append(np.c_[x[-1],yy,z[-1]]);coords.append(np.c_[u,z[-1]])
    unique=np.unique(co[:,0]);bottom=np.array([co[co[:,0]==a,1].min() for a in unique]);top=np.array([co[co[:,0]==a,1].max() for a in unique])
    for at,bound in ((0,bottom),(-1,top)):
        zz=np.interp(u,unique,bound);xx=sample(np.c_[u,zz])[:,0]+depth[0 if at==0 else -1];r=np.c_[xx,yy,zz];c=np.c_[u,zz]
        if at==0:rows.insert(0,r);coords.insert(0,c);body_strips=[j+1 for j in body_strips]
        else:rows.append(r);coords.append(c)
    grid=np.asarray(rows);coordinates=np.asarray(coords);nr,nc=grid.shape[:2];verts=grid.reshape(-1,3);points=coordinates.reshape(-1,2);faces=[];quads=[];body=[]
    for j in range(nr-1):
        for i in range(nc-1):
            a=j*nc+i;b=a+1;c=b+nc;dd=a+nc
            faces.extend(((a,b,c),(a,c,dd)));quads.append((a,b,c,dd));body.append(j in body_strips)
    faces=np.asarray(faces,np.int32);quads=np.asarray(quads,np.int32);body=np.asarray(body,np.bool_)
    cross=np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]]);area=np.linalg.norm(cross,axis=1);assert np.all(area>1e-10);normal=cross/area[:,None]
    errors=abs(np.einsum('ij,ij->i',verts[quads[:,3]]-verts[quads[:,0]],normal[::2]));angles=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',normal[::2],normal[1::2]),-1,1)))
    assert errors[body].max()<1e-10 and angles[body].max()<.0001
    assert np.all(np.diff(coordinates[:,:,1],axis=0)>0)
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=verts,control_coordinates=points,control_triangles=faces,control_quads=quads,planar_front_quad=body,z_m=d['z_m'],boundaries_u_m=d['boundaries_u_m'])
    result=dict(result='PLANAR_FRONT_IRREGULAR_BED_CONTROL',vertices=len(verts),triangles=len(faces),planar_fronts=int(body.sum()),maximum_front_plane_error_m=float(errors[body].max()),maximum_front_diagonal_degrees=float(angles[body].max()),maximum_connector_diagonal_degrees=float(angles[~body].max()),scope='Open control-surface source prototype only. Deliberate connector facets remain to inspect; full wall integration, perimeter, roots and native checks unrun.',parent_edges_sha256=hashlib.sha256((old/'bed-edges.npz').read_bytes()).hexdigest(),face_cage_sha256=hashlib.sha256((H/'face-cage.npz').read_bytes()).hexdigest())
    (H/'prototype-build.json').write_text(json.dumps(result,indent=2)+'\n');return result

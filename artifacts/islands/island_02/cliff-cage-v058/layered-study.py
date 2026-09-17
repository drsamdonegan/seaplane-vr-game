"""Reference-led broad rock-form study, executed only through Blender MCP.

The saved57 source is never overwritten. The candidate retains its topology and
face provenance; continuity alone is not treated as a nonintersection proof.
"""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=H.with_name('cliff-cage-v057');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def run():
    started=time.monotonic();q=json.loads((H/'layered-config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve() and sha(SOURCE)==q['source_sha256'];assert not (H/'layered-geometry.json').exists()
    points=[];faces=[];counts=[];useds=[];external=[];offset=0;names=['SM_Island02_Sector_04','SM_Island02_Sector_05'];closure=runpy.run_path(str(H.with_name('cliff-cage-v053')/'shared-closure.py'))
    for si,name in enumerate(names):
        d=np.load(S/(name+'.npz'));u,inv=np.unique(d['triangles'],return_inverse=True);points.append(d['blender_vertices_m'][u]);faces.append(inv.reshape(-1,3)+offset);useds.append(u);counts.append(len(d['triangles']));offset+=len(u);ext=closure['masks'](name,d['before_triangles'])[si][d['parent_faces']];external.append(ext)
    ref,inv=np.unique(np.concatenate(points),axis=0,return_inverse=True);f=inv[np.concatenate(faces)].astype(np.int32);v=ref.copy();ext=np.concatenate(external);cap=np.unique(f[ext]);support=q['support'];y=-ref[:,1].astype(float);z=ref[:,2].astype(float);y0,y1=support['y'];z0,z1=support['z'];fade=ramp((y-y0)/support['fade_y'])*ramp((y1-y)/support['fade_y'])*ramp((z-z0)/support['fade_z'])*ramp((z1-z)/support['fade_z']);fade[ref[:,0]>=65]=0
    # Freeze actual plant support neighborhoods and all external cap vertices.
    plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];rd=np.full(len(v),np.inf)
    for row in plants:
        ry=row['location_m'][1];rz=row['ground_z_m']
        if y0-6<=ry<=y1+6 and z0-6<=rz<=z1+6:rd=np.minimum(rd,np.hypot(y-ry,z-rz))
    fade*=ramp((rd-2.5)/3.5)
    capfront=ref[cap][ref[cap,0]<65];ed=np.full(len(v),np.inf)
    for p in np.unique(capfront[:,1:],axis=0):ed=np.minimum(ed,np.hypot(ref[:,1]-p[0],z-p[1]))
    fade*=ramp(ed/3.0);fade[cap]=0;ids=np.flatnonzero(fade>0)
    path=R/q['displacement'];provenance=json.loads((path.parent/'displacement-provenance.json').read_text());assert sha(path)==provenance['sha256']
    try:
        image=bpy.data.images.load(str(path),check_existing=False);image.colorspace_settings.name='Non-Color';pixels=np.empty(len(image.pixels),np.float32);image.pixels.foreach_get(pixels);field=pixels.reshape(image.size[1],image.size[0],4)[:,:,0].astype(float);del pixels
        fy=np.fft.fftfreq(field.shape[0])[:,None];fx=np.fft.rfftfreq(field.shape[1])[None,:];sx=q['filter_m']/q['scan_period_m'][0]*field.shape[1];sz=q['filter_m']/q['scan_period_m'][1]*field.shape[0];field=np.fft.irfft2(np.fft.rfft2(field)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sz)**2)),s=field.shape)
        sy=y[ids]+.6*np.sin(z[ids]*.21);sz=z[ids]+.38*np.sin(y[ids]*.17)+.16*np.sin(y[ids]*.41)
        py=((sy-y0)/q['scan_period_m'][0] % 1)*field.shape[1];pz=((sz-z0)/q['scan_period_m'][1] % 1)*field.shape[0];iy=np.floor(py).astype(int);iz=np.floor(pz).astype(int);a=py-iy;b=pz-iz;jy=(iy+1)%field.shape[1];jz=(iz+1)%field.shape[0];sample=(1-a)*(1-b)*field[iz,iy]+a*(1-b)*field[iz,jy]+(1-a)*b*field[jz,iy]+a*b*field[jz,jy];center=float(np.median(field));relief=-q['relief_scale_m']*(sample-center)
        np.savez_compressed(H/'layered-field.npz',scan=field,capfront=capfront)

        aa=(y[ids]-188)/30;bb=(z[ids]-22)/20;macro=np.c_[np.ones(len(ids)),aa,bb,aa*aa,aa*bb,bb*bb,aa**3,aa*aa*bb,aa*bb*bb,bb**3]@q['macro_coefficients'];target=macro+relief-.1+np.interp(y[ids]+.35*np.sin(z[ids]*.12),q['buttress_y'],q['buttress_depth_m'])
        v[ids,0]=(ref[ids,0]+q['compression']*fade[ids]*(target-ref[ids,0])).astype(np.float32)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256']
    assert np.array_equal(v[:,1:],ref[:,1:]) and np.array_equal(v[z<=0],ref[z<=0]) and np.array_equal(v[cap],ref[cap]);np.savez_compressed(H/'layered-union.npz',vertices=v,reference_vertices=ref,triangles=f,source_faces=np.arange(len(f),dtype=np.int32),source_barycentric=np.broadcast_to(np.eye(3,dtype=np.float32),(len(f),3,3)),fade=fade)
    records=[];start=0;boundaries=[]
    for name,count in zip(names,counts):
        sf=f[start:start+count];u,ii=np.unique(sf,return_inverse=True);sv=v[u];sr=ref[u];sf=ii.reshape(-1,3);ring=closure['ring'](sf);boundaries.append({tuple(sorted((sv[a].tobytes(),sv[b].tobytes()))) for a,b in zip(ring,np.roll(ring,-1))});areas=[]
        for coords in [sv,sv*np.array([100,-100,100],np.float32)]:
            xyz=coords[sf].astype(float);areas.append(np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5)
        np.savez_compressed(H/('layered-'+name+'.npz'),vertices=sv,reference_vertices=sr,triangles=sf,source_faces=np.arange(count,dtype=np.int32),source_barycentric=np.broadcast_to(np.eye(3,dtype=np.float32),(count,3,3)),shared_boundary_vertex_ids=ring)
        records.append(dict(name=name,vertices=len(sv),triangles=count,minimum_area_m2=float(areas[0].min()),minimum_cm_area=float(areas[1].min()),bad_source_faces=np.flatnonzero(areas[0]<=1e-10).tolist(),collapsed_native_faces=np.flatnonzero(areas[1]<=0).tolist(),shared_boundary=len(ring),maximum_displacement_m=float(abs(sv-sr).max())));start+=count
    assert boundaries[0]==boundaries[1];topo=runpy.run_path(str(H.with_name('cliff-cage-v055')/'grid-study-v2.py'))['topology'](f);assert not topo['not_two'] and not topo['bad_winding'];write('layered-progress.json',dict(pid=os.getpid(),stage='intersection-screen',records=records,elapsed=time.monotonic()-started))
    hits,tested=runpy.run_path(str(H.with_name('cliff-cage-v052')/'collision-refine.py'))['screen'](v,f);good=not hits and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in records)
    result=dict(result='LAYERED58_GEOMETRY_PASS' if good else 'LAYERED58_GEOMETRY_REJECTED',source_sha256=q['source_sha256'],records=records,topology=topo,proper_intersections=hits,nonadjacent_pairs_tested=tested,paired_boundary_edges=len(boundaries[0]),external_cap_vertices_unchanged=True,source57_unchanged=True,plants_review_pending=True,source_saved=False,native_accepted=False,maximum_delta_m=float(abs(v-ref).max()),scan_provenance=provenance,elapsed=time.monotonic()-started,scope='Existing57 topology warped without subdivision. Exact parent face/UV mapping, all YZ, underwater and external cap vertices retained. This is a visual study until finite crossing, root and visual gates pass; shared-vertex neighbors and coplanar containment excluded from screen.')
    write('layered-geometry.json',result);return {k:v for k,v in result.items() if k!='proper_intersections'}|dict(proper_intersection_count=len(hits))

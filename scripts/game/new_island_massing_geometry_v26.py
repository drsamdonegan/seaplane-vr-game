"""Broad asymmetric limestone faces, with continuous measured erosion across sectors.

V25 is the immutable source. Only dry inner rock vertices change in XY. The arch,
floor, outside coast, ground/sand boundaries and planted supports remain exact.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('cliff_v26_loader',ROOT/'scripts/game/new_island_massing_geometry_v9.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
FIELD=None
ROOTS=None
RECORDS=[]


def initialize(p):
    global FIELD,ROOTS
    G.initialize(p);q=p['cliff_form_revision']
    scan=ROOT/q['scan_field'];assert hashlib.sha256(scan.read_bytes()).hexdigest()==q['scan_sha256']
    FIELD=np.load(scan)['relief_m'].astype(float)
    FIELD-=FIELD.mean(axis=1,keepdims=True)*q['row_mean_removal']
    # Remove only sub-vertex spikes before resampling the physical rock field.
    for _ in range(q['scan_filter_passes']):
        a=np.pad(FIELD,((1,1),(1,1)),mode='edge')
        FIELD=(4*a[1:-1,1:-1]+a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:])/8
    manifest=ROOT/q['canopy_manifest']
    assert hashlib.sha256(manifest.read_bytes()).hexdigest()==q['canopy_manifest_sha256']
    plants=json.loads(manifest.read_text())['placements'];assert len(plants)==822
    ROOTS=KDTree(len(plants))
    for i,t in enumerate(plants):ROOTS.insert(Vector(t['location_m']),i)
    ROOTS.balance()


def sample(u,v):
    x=np.clip(u,0,1)*(FIELD.shape[1]-1);y=np.clip(v,0,1)*(FIELD.shape[0]-1)
    i=x.astype(int);j=y.astype(int);fx=x-i;fy=y-j
    i1=np.minimum(i+1,FIELD.shape[1]-1);j1=np.minimum(j+1,FIELD.shape[0]-1)
    return ((1-fx)*((1-fy)*FIELD[j,i]+fy*FIELD[j1,i])
            +fx*((1-fy)*FIELD[j,i1]+fy*FIELD[j1,i1]))


def sector(p,index):
    name=f'SM_Island02_Sector_{index:02d}';source,faces,roles=G.CACHE[name]
    q=p['cliff_form_revision'];t=p['terrain'];g=p['geology'];v=source.copy()
    width=4+g['inner_rows']+4+g['outer_rows'];n=t['steps_per_sector']+1
    grid=v[:n*width].reshape(n,width,3);wall=grid[:,4:4+g['inner_rows']]
    original=wall.copy();z=wall[:,:,2];f=np.arange(1,g['inner_rows']+1)[None,:]/g['inner_rows']
    angle=(-90+t['entrance_half_angle_deg']+(360-2*t['entrance_half_angle_deg'])
           *(index+np.arange(n)/t['steps_per_sector'])/t['sectors'])[:,None]
    u=np.radians(angle-q['centre_angle_deg'])*q['arc_radius_m']
    foot=grid[:,3,:2];crown=grid[:,3+g['inner_rows'],:2]
    base=foot[:,None,:]*(1-f[:,:,None])+crown[:,None,:]*f[:,:,None]
    radial=base-np.array(q['centre_xy_m']);radial/=np.linalg.norm(radial,axis=2)[:,:,None]
    weight=(G.smooth(*q['angle_start_deg'],angle)*(1-G.smooth(*q['angle_end_deg'],angle))
            *G.smooth(*q['foot_fade_m'],z)*(1-G.smooth(*q['crown_fade_fraction'],f)))
    # Named unequal planes and recesses define the main rock masses. The longer
    # sloping facets are deliberate; no periodic block/cell generator is used.
    knots=np.asarray(q['faceted_profile_m'])
    warped=u+q['face_lean']*(z-q['pivot_height_m'])+q['face_bend_m']*np.sin(z/q['face_bend_height_m'])
    macro=np.interp(warped,knots[:,0],knots[:,1])
    for centre,width0,amount,low,high,lean in q['finite_faces']:
        across=np.abs(u-centre+lean*(z-q['pivot_height_m']))/width0
        shape=np.maximum(0,1-across)
        macro+=amount*shape*G.smooth(low,low+q['face_vertical_blend_m'],z)*(1-G.smooth(high-q['face_vertical_blend_m'],high,z))
    # One continuous large crop over the entire wall has no stacked strip seam.
    erosion=sample((u-q['scan_u_start_m'])/q['scan_width_m'],
                   (z+q['scan_dip_m']*np.sin(u/q['scan_dip_width_m']))/q['scan_height_m'])*q['scan_strength']
    fine_u=1-np.abs(np.mod((u-q['scan_u_start_m'])/q['fine_width_m'],2)-1)
    fine_v=np.clip((z+q['fine_phase_m']*np.sin(u/q['fine_phase_width_m']))/q['fine_height_m'],0,1)
    erosion+=sample(fine_u,fine_v)*q['fine_strength']
    relief=macro+erosion
    assert relief.min()>-q['maximum_relief_m'] and relief.max()<q['maximum_relief_m']
    # A face sharing any non-rock vertex is a protected shore/ground boundary.
    protected=np.zeros(len(v),dtype=bool)
    for face,role in zip(faces,roles):
        if role!='rock':protected[list(face)]=True
    pinned=protected[:n*width].reshape(n,width)[:,4:4+g['inner_rows']]
    distance=np.array([ROOTS.find(Vector(point))[2] for point in original.reshape(-1,3)]).reshape(n,g['inner_rows'])
    weight*=G.smooth(*q['root_fade_m'],distance);weight[pinned]=0
    replacement=base-radial*relief[:,:,None]
    wall[:,:,:2]=original[:,:,:2]+weight[:,:,None]*(replacement-original[:,:,:2])
    # Exact invariants, not tolerance-based excuses for moving the accepted feet.
    assert np.array_equal(v[:,2],source[:,2]) and np.array_equal(v[protected],source[protected])
    assert np.array_equal(v[source[:,2]<=q['foot_fade_m'][0]],source[source[:,2]<=q['foot_fade_m'][0]])
    delta=np.linalg.norm(v-source,axis=1);moved=delta>0
    RECORDS.append(dict(mesh=name,changed_vertices=int(moved.sum()),maximum_change_m=float(delta.max()),
        mean_changed_m=float(delta[moved].mean()) if moved.any() else 0,
        z_exact=True,nonrock_boundaries_exact=True,shoreline_exact=True,
        max_requested_relief_m=float(np.abs(relief).max())))
    (ROOT/p['source_directory']/'cliff-form-scope.json').write_text(json.dumps(dict(
        result='CLIFF_FORM_SOURCE_SCOPE_PASS',source_sha256=p['cliff_revision']['source_sha256'],
        records=RECORDS,arch_and_floor_exact=True),indent=2)+'\n')
    return v.tolist(),faces,roles


def floor(p):return G.floor(p)


def extra(p):return G.extra(p)

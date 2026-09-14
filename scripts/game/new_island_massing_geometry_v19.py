"""Rebuild the arch from coherent cross-sections before cutting its water passage."""
from pathlib import Path
import importlib.util
import numpy as np
import bmesh

ROOT=Path(__file__).resolve().parents[2]

def module(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/(name+'.py'))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

G=module('new_island_massing_geometry_v9')
B=module('new_island_massing_geometry_v7')
SHORE=module('new_island_massing_geometry_v8')
SCAN=module('new_island_massing_geometry_v11')

def initialize(p):
    G.initialize(p);B.initialize(p);SCAN.field(p)

def sector(p,index):
    v,f,r=G.CACHE[f'SM_Island02_Sector_{index:02d}'];return v.tolist(),f,r

def floor(p):
    v,f,r=G.CACHE['SM_Island02_LagoonFloor'];return v.tolist(),f,r

def reshape(p,vertices):
    q=p['cliff_revision']['arch_profile'];g=p['geology'];n=p['arch']['angular_steps']
    width=4+g['inner_rows']+4+g['outer_rows'];crest=width-1-g['outer_rows']
    v=np.asarray(vertices).copy();grid=v[:(n+1)*width].reshape(n+1,width,3)
    outer=grid[:,crest:];old_crest=grid[:,crest,:].copy();foot=grid[:,-1,:].copy()
    # The same angular envelope shapes the cliff and crown, with exact joined ends.
    u=np.linspace(0,1,n+1);weight=np.sin(np.pi*u)**q['angular_power'];weight[[0,-1]]=0
    new_crest_y=old_crest[:,1]*(1-weight)+(foot[:,1]+q['crest_setback_m'])*weight
    x=outer[:,:,0].copy();z=outer[:,:,2]
    height=np.clip((z-q['foot_fade_m'][0])/(old_crest[:,None,2]-q['foot_fade_m'][0]),0,1)
    baseline=foot[:,None,1]+(foot[:,None,1]+q['crest_setback_m']-foot[:,None,1])*height
    knots=np.asarray(q['buttress_profile_m']);along=x+q['buttress_lean']*(z-q['lean_pivot_m'])
    macro=np.interp(along,knots[:,0],knots[:,1])
    joints=np.zeros_like(z)
    for location,width0,depth,lean,low,high in q['finite_joints']:
        distance=np.abs(x-location+lean*(z-q['lean_pivot_m']))
        joints+=depth*(1-G.smooth(0,width0,distance))*G.smooth(low,low+2,z)*(1-G.smooth(high-2,high,z))
    vertical=z/q['scan_height_m']+q['phase_amplitude']*np.sin(x/q['phase_width_m'])
    strip=np.floor(vertical/.8);phase=vertical-strip*.8
    def sample(k,h):
        along=(x-q['scan_origin_x_m'])/q['scan_width_m']+.37*k
        along=1-np.abs(np.mod(along,2)-1)
        return SCAN.sample(p,.06+.88*along,h)
    blend=G.smooth(0,.2,phase)
    erosion=(sample(strip-1,phase+.8)*(1-blend)+sample(strip,phase)*blend)*q['scan_strength']
    detail=(-macro+joints-erosion)*(1-G.smooth(*q['crown_detail_fade'],height))
    w=weight[:,None]*G.smooth(*q['foot_fade_m'],z)
    outer[:,:,0]=outer[:,:,0]*(1-w)+(foot[:,None,0]+(old_crest[:,None,0]-foot[:,None,0])*height)*w
    outer[:,:,1]=outer[:,:,1]*(1-w)+(baseline+detail)*w
    assert np.max(np.abs(outer[:,0,1]-new_crest_y))<1e-8
    # Carry the crest displacement through the four top rows. No sparse ray-hit
    # discontinuities or untouched spikes are left between the cliff and crown.
    for column in range(crest-3,crest):
        fraction=(column-(crest-4))/4
        grid[:,column,1]+=(new_crest_y-old_crest[:,1])*fraction
    return v.tolist()

def retained_caps(p,vertices,faces,roles):
    # End-cap triangulation is part of the existing underwater/contact surface.
    # Match its actual V15 triangles before Boolean evaluation, instead of allowing
    # a different diagonal across the nonplanar joined profile.
    transformed=SHORE.reshape(p,vertices).astype(np.float32).astype(float)
    old_v,old_faces,old_roles=G.CACHE[p['arch']['name']]
    result_faces=list(faces[:-2]);result_roles=list(roles[:-2])
    for cap in faces[-2:]:
        points=transformed[np.asarray(cap)];mapping={}
        for i,point in enumerate(old_v):
            distance=np.linalg.norm(points-point,axis=1);near=int(np.argmin(distance))
            if distance[near]<.00004:mapping[i]=cap[near]
        assert len(mapping)>=len(cap),'Original end-cap vertices must match'
        chosen=[]
        for face,role in zip(old_faces,old_roles):
            if all(i in mapping for i in face):
                chosen.append(tuple(mapping[i] for i in face));result_roles.append(role)
        assert len(chosen)==len(cap)-2,('Complete retained cap triangulation required',len(chosen),len(cap))
        result_faces.extend(chosen)
    return result_faces,result_roles

def extra(p):
    original=B.object_mesh
    def intercept(name,vertices,faces,roles,keys):
        if name=='ARCH_BOOLEAN_BODY':
            vertices=reshape(p,vertices)
            faces,roles=retained_caps(p,vertices,faces,roles)
        obj=original(name,vertices,faces,roles,keys)
        if name=='ARCH_BOOLEAN_CUTTER':
            # Upper barrel-vault strips are nonplanar quads. Triangulate these
            # before Boolean evaluation; keep the planar lower wall unchanged.
            bm=bmesh.new();bm.from_mesh(obj.data)
            selected=[f for f in bm.faces if len(f.verts)==4 and min(v.co.z for v in f.verts)>=4]
            bmesh.ops.triangulate(bm,faces=selected,quad_method='FIXED',ngon_method='EAR_CLIP')
            assert all(e.is_manifold for e in bm.edges)
            bm.to_mesh(obj.data);bm.free();obj.data.update()
        return obj
    B.object_mesh=intercept
    try:result=B.extra(p)
    finally:B.object_mesh=original
    return [(name,(SHORE.reshape(p,values).tolist(),faces,roles)) for name,(values,faces,roles) in result]

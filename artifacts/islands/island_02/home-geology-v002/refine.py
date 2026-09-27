"""Blender MCP: continuous fractured beds over a softened coastal base.

The first chart candidate's abrupt layer offsets and inherited vertical creases
were rejected in neutral clay. This version has continuous height transitions.
"""
from pathlib import Path
import bpy,numpy as np,math,json,runpy,importlib.util
H=Path(__file__).parent;OLD=H.with_name('home-geology-v001')
def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def filt(x,n):
    k=np.arange(-n,n+1);g=np.exp(-.5*(k/(n*.4))**2);g/=g.sum()
    return np.convolve(np.pad(x,n,mode='edge'),g,mode='valid')
def sample(field,x,y):
    x=np.clip(x,0,field.shape[0]-1.00001);y=np.clip(y,0,field.shape[1]-1.00001)
    a=np.floor(x).astype(int);b=np.floor(y).astype(int);u=x-a;v=y-b
    return (1-u)*((1-v)*field[a,b]+v*field[a,b+1])+u*((1-v)*field[a+1,b]+v*field[a+1,b+1])
def main():
    assert not bpy.data.is_dirty
    d=np.load(H/'profile-input.npz');a=np.linspace(d['angles'][0],d['angles'][-1],2251);p=np.stack([np.interp(a,d['angles'],d['profiles'][:,j]) for j in range(4)],1);levels=np.arange(p[:,1].min(),p[:,3].max()+.17,.17);nv=len(levels)
    # Smooth only the wall interior; shoreline and crest coordinates remain fixed.
    rb=filt(p[:,0],43);rt=filt(p[:,2],43)
    s=np.r_[0,np.cumsum(np.sqrt(np.diff(rb)**2+((rb[:-1]+rb[1:])*.5*np.diff(a))**2))]
    # World-height rows keep every stratum aligned across uneven crest heights.
    # Collapsed rows beyond each local crest are welded/removed below.
    z=np.clip(np.broadcast_to(levels,(len(a),nv)),p[:,1,None],p[:,3,None])
    t=(z-p[:,1,None])/(p[:,3]-p[:,1])[:,None];ss=np.broadcast_to(s[:,None],z.shape)
    base=p[:,0,None]*(1-t)+p[:,2,None]*t;calm=rb[:,None]*(1-t)+rt[:,None]*t
    edge=smooth((ss-s[0])/6)*smooth((s[-1]-ss)/6)
    weight=smooth((z-p[:,1,None])/2.0)*smooth((p[:,3,None]-z)/2.5)*edge
    q=json.loads((H.with_name('cliff-topology-v011')/'config.json').read_text())['scan']
    spec=importlib.util.spec_from_file_location('home_limestone_scan',H.parents[3]/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan)
    # Same archived, measured limestone relief as the accepted smaller island.
    scan.initialize({'geology':q});detail=scan.scan(ss,z,q)*q['scan_relief_m']
    surface=.38*np.sin(ss/18.7)+.18*np.sin(ss/6.6+.018*z)
    # Separate irregular courses: tapered joints vary with height and do not
    # carve repeated full-height grooves or add discontinuous plate offsets.
    beds=[-.6,.85,2.7,4.0,5.6,7.65,9.0,11.3,13.05,14.25,16.65,18.2,20.4,21.8,24.1,25.65,27.6,29.75,31.1,33.6]
    for j,(lo,hi) in enumerate(zip(beds,beds[1:])):
        wave=.11*np.sin(ss/14.2+j*.71)+.075*np.sin(ss/4.9+j*1.31)
        zz=z+wave;active=smooth((zz-lo)/.32)*smooth((hi-zz)/.32)
        spacing=3.6+2.7*(.5+.5*math.sin(j*1.719));phase=ss/spacing+.16*np.sin(ss/23+j)+j*.618
        block=np.floor(phase);fraction=phase-block
        h=np.sin(block*12.9898+j*78.233)*43758.5453;h=h-np.floor(h)
        h2=np.sin(block*31.177+j*29.7)*17313.113;h2=h2-np.floor(h2)
        join=np.exp(-(np.minimum(fraction,1-fraction)/.12)**2)
        inside=smooth(fraction/.18)*smooth((1-fraction)/.18)
        # Beveled, shallow facets with per-block rake rather than round pillows.
        facet=(h-.5)*.68+(h2-.5)*.22*(zz-(lo+hi)/2)
        surface+=.3*active*(facet*inside-(.18+.18*h)*join)
        exposure=.42+.58*(.5+.5*np.sin(ss/7.7+j*2.41))
        surface-=.04*exposure*np.exp(-((zz-lo)/.26)**2)
    radius=base+weight*(np.clip(calm-base,-3,3)+surface+detail)
    vertices=np.stack((radius*np.cos(a[:,None]),105+radius*np.sin(a[:,None]),z),axis=-1).reshape(-1,3)
    i=np.arange(len(a)-1)[:,None]*nv+np.arange(nv-1)[None,:];faces=np.stack((np.stack((i,i+nv,i+1),-1),np.stack((i+1,i+nv,i+nv+1),-1)),-2).reshape(-1,3)
    _,ids,inverse=np.unique(np.round(vertices,7),axis=0,return_index=True,return_inverse=True)
    distances=np.broadcast_to(s[:,None],z.shape).ravel()[ids];vertices=vertices[ids];faces=inverse[faces]
    n=np.cross(vertices[faces[:,1]]-vertices[faces[:,0]],vertices[faces[:,2]]-vertices[faces[:,0]])
    valid=np.linalg.norm(n,axis=1)>1e-8;faces=faces[valid];n=n[valid]
    m=vertices[faces].mean(1);assert np.all(n[:,0]*m[:,0]+n[:,1]*(m[:,1]-105)>0)
    ob=bpy.data.objects['SM_HomeEastGeology01'];mesh=bpy.data.meshes.new('HomeCoastFractured02');mesh.from_pydata(vertices.tolist(),[],faces.tolist());mesh.update();ob.data=mesh
    for f in mesh.polygons:f.use_smooth=True
    uv=mesh.uv_layers.new(name='UV0WorldPlanar')
    for l in mesh.loops:
        uv.data[l.index].uv=(distances[l.vertex_index]/8,vertices[l.vertex_index,2]/8)
    proof=dict(result='FRACTURED_SOURCE_REVIEW_PENDING',small_island_scan=q,vertices=len(vertices),triangles=len(faces),minimum_area_m2=float(np.linalg.norm(n,axis=1).min()*.5),source_study_only=True,native_changed=False,boundary_integration=False,collision_ready=False,shoreline_arclength_m=float(s[-1]),delta_from_previous_range_m=[float((radius-base).min()),float((radius-base).max())])
    np.savez_compressed(H/'refined-geometry.npz',vertices=vertices,triangles=faces,angles=a,profiles=p,distances=s)
    (H/'refined-candidate.json').write_text(json.dumps(proof,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastGeology.blend'),compress=True)
    return proof
def render():
    f=runpy.run_path(str(OLD/'author.py'))['render'];f.__globals__['H']=H;return f()

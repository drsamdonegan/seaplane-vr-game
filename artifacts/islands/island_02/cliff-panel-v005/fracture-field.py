"""One reference-led inner panel: asymmetric planar faces and terminating joints."""
import numpy as np

def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

def h(a,b):return np.mod(np.sin(a*127.1+b*311.7+29.3)*43758.5453,1)

def sample(field,angles,heights,a,z):
    x=np.clip((a-angles[0])/(angles[1]-angles[0]),0,len(angles)-1);i=np.minimum(x.astype(int),len(angles)-2);u=x-i
    y=np.clip((z-heights[0])/(heights[1]-heights[0]),0,len(heights)-1);j=np.minimum(y.astype(int),len(heights)-2);t=y-j
    return (1-u)*((1-t)*field[i,j]+t*field[i,j+1])+u*((1-t)*field[i+1,j]+t*field[i+1,j+1])

def blur(field,sigma,axis):
    n=int(np.ceil(sigma*3));w=np.exp(-.5*(np.arange(-n,n+1)/sigma)**2);w/=w.sum()
    pad=[(0,0),(0,0)];pad[axis]=(n,n)
    return np.apply_along_axis(lambda x:np.convolve(x,w,mode='valid'),axis,np.pad(field,pad,mode='edge'))

def faces(s,z):
    # Unequal bedding heights, staggered joints and tilted faces. Deterministic seeds
    # define geological variation, not independent scattered rock objects.
    beds=np.array([-3,-1.4,0,1.1,2.9,4.1,6.2,7.4,9.1,11.5,12.8,14.2,16.6,18.1,19.2,21.6,23.4,24.6,27.1,28.7,30.2,32.6,34,36.4,38.1,40.3,42.1,44.7,47,50])
    seeds=[]
    for row,cz in enumerate(beds):
        x=-22+5*h(row,19);col=0
        while x<110:
            seeds.append([x,cz+.35*(h(row,col+17)-.5),row,col])
            x+=3.3+3.7*h(row+8,col+23);col+=1
    seeds=np.array(seeds);out=np.empty(len(s));metric=np.array([1/2.6,1.0])
    for off in range(0,len(s),4096):
        ss=s[off:off+4096];zz=z[off:off+4096];p=np.stack([ss,zz],axis=1)
        d=((p[:,None]-seeds[None,:,:2])*metric)**2;d=d.sum(2);ids=np.argpartition(d,1,axis=1)[:,:2];dd=np.take_along_axis(d,ids,axis=1);swap=dd[:,0]>dd[:,1];ids[swap]=ids[swap,::-1];dd[swap]=dd[swap,::-1]
        a=seeds[ids[:,0]];b=seeds[ids[:,1]];distance=(dd[:,1]-dd[:,0])/(2*np.maximum(np.linalg.norm((a[:,:2]-b[:,:2])*metric,axis=1),1e-8))
        def plane(c):
            row,col=c[:,2],c[:,3]
            return 1.25*(h(row+3,col+8)-.5)+(ss-c[:,0])*.12*(h(row+61,col)-.5)+(zz-c[:,1])*.22*(h(row+31,col+44)-.5)
        joint=.3*np.clip(1-distance/.24,0,1)
        # All seed planes participate continuously. A nearest-two blend jumps where
        # second/third neighbours exchange at triple junctions and can fold triangles.
        weights=np.exp(-np.minimum((d-d.min(1)[:,None])/.65,80));weights/=weights.sum(1)[:,None]
        row,col=seeds[:,2],seeds[:,3]
        planes=1.25*(h(row+3,col+8)-.5)+(ss[:,None]-seeds[:,0])*.12*(h(row+61,col)-.5)+(zz[:,None]-seeds[:,1])*.22*(h(row+31,col+44)-.5)
        out[off:off+len(ss)]=(weights*planes).sum(1)+joint
    # A few non-periodic fractures cross several beds and terminate within the panel.
    for center,tilt,z0,z1,depth,width in [(18,.12,7,22,.7,.8),(39,-.18,14,33,.8,.65),(55,.09,4,16,.55,.7)]:
        dist=abs(s-(center+tilt*(z-(z0+z1)/2)))
        out+=depth*np.clip(1-dist/width,0,1)*ramp((z-z0)/2)*ramp((z1-z)/2)
    return out

def prepare(v,f,roles,normals,envelope,roots,q):
    angles=envelope['angles'];heights=envelope['heights'];raw=envelope['raw'];filled=raw.copy()
    # Extrapolation is for filtering only; missing/crest samples receive zero support.
    for i in range(len(raw)):
        good=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[good],raw[i,good])
    base=blur(blur(filled,3.3/(heights[1]-heights[0]),1),2.2/(np.radians(angles[1]-angles[0])*66),0)
    xy=v[:,:2].astype(float)*[1,-1]-q['center_native_m'];radius=np.linalg.norm(xy,axis=1);angle=np.degrees(np.arctan2(xy[:,1],xy[:,0]));z=v[:,2].astype(float)
    lo,a,b,hi=q['angle_limits_degrees'];zl,za,zb,zh=q['height_limits_m']
    support=ramp((angle-lo)/(a-lo))*ramp((hi-angle)/(hi-b))*ramp((z-zl)/(za-zl))*ramp((zh-z)/(zh-zb))
    inner=sample(filled,angles,heights,angle,z)
    nonrock=np.zeros(len(v),bool);nonrock[np.unique(f[roles!=0])]=True;support[nonrock]=0
    measured=sample(np.isfinite(raw).astype(float),angles,heights,angle,z);support[measured<.999999]=0
    active=np.flatnonzero(support>0);rootguard=0
    for px,py,pz in roots:
        rx=px-q['center_native_m'][0];ry=-py-q['center_native_m'][1];ra=np.degrees(np.arctan2(ry,rx));rr=np.hypot(rx,ry)
        if ra<lo-10 or ra>hi+10 or pz<zl-6 or pz>zh+6:continue
        da=np.radians(angle[active]-ra)*rr;dz=z[active]-pz;dist=np.hypot(da,dz);g0,g1=q['root_guard_m'];support[active]*=ramp((dist-g0)/(g1-g0));rootguard+=1
    low,high=q['radial_fade_m'];support*=ramp((inner+high-radius)/(high-low))
    ids=np.flatnonzero(support>0);s=np.radians(angle[ids])*66
    target=sample(base,angles,heights,angle[ids],z[ids])+faces(s,z[ids])
    shift=np.clip(target-inner[ids],-q['maximum_translation_m'],q['maximum_translation_m'])*support[ids]
    new=v.copy();new[ids,:2]=((xy[ids]*((radius[ids]+shift)/radius[ids])[:,None]+q['center_native_m'])*[1,-1]).astype(np.float32)
    moved=np.any(new!=v,axis=1);affected=np.any(moved[f],axis=1)
    assert np.all(roles[affected]==0) and np.array_equal(new[:,2],v[:,2]) and np.array_equal(new[z<=zl],v[z<=zl])
    tri=new[f[affected]].astype(float);old=v[f[affected]].astype(float);cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);oldcross=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);area=np.linalg.norm(cross,axis=1);oldarea=np.linalg.norm(oldcross,axis=1);cos=(cross*oldcross).sum(1)/(area*oldarea)
    # A large local rotation is evidence to inspect, not something hidden by smoothing.
    report=dict(moved_vertices=int(moved.sum()),affected_faces=int(affected.sum()),maximum_shift_m=float(np.linalg.norm(new-v,axis=1).max()),minimum_area_m2=float(area.min()/2),minimum_area_ratio=float((area/oldarea).min()),rotations_over90=int((cos<=0).sum()),max_normal_rotation_deg=float(np.degrees(np.arccos(np.clip(cos,-1,1))).max()),root_slices_guarded=rootguard,z_exact=True,below3m_exact=True,roles_exact=True,topology_exact=True,radial_derivative_bound=1-q['maximum_translation_m']*1.5/(high-low))
    return new,affected,report

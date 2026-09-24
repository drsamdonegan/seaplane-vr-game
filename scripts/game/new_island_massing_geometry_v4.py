"""Island 02 geology: measured sedimentary relief on continuous solid cliff bodies.

Source generation runs in Blender MCP. The original four shore rows and lagoon floor
remain exact. Undersides use boundary strips, allowing real overhangs without folded
projected bottom grids. The scan is a verified, already-archived CC0 source.
"""
from pathlib import Path
import hashlib
import importlib.util
import math

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_island02_massing_base', ROOT/'scripts/game/new_island_massing_geometry.py')
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
FIELD = None


def initialize(p):
    global FIELD
    import bpy
    import numpy as np
    path = ROOT/p['geology']['displacement_file']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == p['geology']['displacement_sha256']
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = 'Non-Color'
    pixels = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(pixels)
    # Area-average to 1024: remove unsupported sub-grid noise, retain measured beds.
    a = pixels.reshape(im.size[1], im.size[0], 4)[:, :, 0]
    FIELD = a.reshape(1024, 4, 1024, 4).mean(axis=(1, 3)) - .5771484375
    fx=np.fft.rfftfreq(1024)[None,:];fy=np.fft.fftfreq(1024)[:,None]
    sx=p['geology']['displacement_filter_m']/p['geology']['scan_width_m']*1024
    sy=p['geology']['displacement_filter_m']/p['geology']['scan_height_m']*1024
    FIELD=np.fft.irfft2(np.fft.rfft2(FIELD)*np.exp(-2*math.pi**2*((fx*sx)**2+(fy*sy)**2)),s=FIELD.shape)
    bpy.data.images.remove(im)


def h(x, y, seed):
    import numpy as np
    a = np.sin(x*127.1+y*311.7+seed*73.23)*43758.5453123
    return a-np.floor(a)


def scan(u, z, settings):
    import numpy as np
    if FIELD is None: raise RuntimeError('Initialize verified displacement in Blender first')
    x = u/settings['scan_width_m']; y = z/settings['scan_height_m']
    ix = np.floor(x); iy = np.floor(y); total = np.zeros_like(x); weight = np.zeros_like(x)
    for dx in (0, 1):
        for dy in (0, 1):
            px = ix+dx; py = iy+dy
            wx = np.clip(1-np.abs(x-px), 0, 1); wy = np.clip(1-np.abs(y-py), 0, 1)
            w = wx*wx*(3-2*wx)*wy*wy*(3-2*wy)
            sx = ((x-px+h(px, py, 1)) % 1)*1023
            sy = ((y-py+h(px, py, 2)) % 1)*1023
            ax = sx.astype(int); ay = sy.astype(int); fx = sx-ax; fy = sy-ay
            sample = ((1-fx)*((1-fy)*FIELD[ay, ax]+fy*FIELD[np.minimum(ay+1,1023), ax])
                      +fx*((1-fy)*FIELD[ay,np.minimum(ax+1,1023)]+fy*FIELD[np.minimum(ay+1,1023),np.minimum(ax+1,1023)]))
            total += w*sample; weight += w
    return total/np.maximum(weight, 1e-9)


def sector(p, index):
    import numpy as np
    g = p['geology']; m = p['massing']; t = p['terrain']; n = t['steps_per_sector']
    start = math.radians(-90+t['entrance_half_angle_deg'])
    span = math.radians(360-2*t['entrance_half_angle_deg'])
    angles = np.array([start+span*(index+i/n)/t['sectors'] for i in range(n+1)])
    base = np.array([B.profile(p, float(a)) for a in angles])
    foot = np.linalg.norm(base[:, 3, :2], axis=1)
    height = base[:, 15, 2].copy()
    # Unequal crown erosion varies along the continuous island, not per sector.
    def noise1(x,seed):
        i=np.floor(x);f=x-i;f=f*f*(3-2*f)
        return h(i,0,seed)*(1-f)+h(i+1,0,seed)*f
    crown = 3*(noise1(angles*37,18)-.5)+1.1*(noise1(angles*93,27)-.5)
    height += crown
    inner_top = np.linalg.norm(base[:, 15, :2], axis=1)
    outer_top = np.linalg.norm(base[:, 19, :2], axis=1)
    outer = np.linalg.norm(base[:, -1, :2], axis=1)-24
    outside = outer+24
    def polar(r, z):
        deg = np.degrees(angles)[:, None]
        edge = np.minimum(deg-m['height_knots_deg_m'][0][0],m['height_knots_deg_m'][-1][0]-deg)
        fade = np.maximum(0,1-edge/m['end_transition_deg'])
        side = np.where(deg < 90,-1,1)
        across = (r-foot[:,None])/(outside-foot)[:,None]
        a = angles[:,None]+side*math.radians(m['end_bulge_deg'])*fade*np.sin(math.pi*across)
        return np.stack((r*np.cos(a),r*np.sin(a),z),axis=-1)
    f = np.arange(1,g['inner_rows']+1,dtype=float)[None,:]/g['inner_rows']
    z = 2.4+(height[:,None]-2.4)*f
    r = foot[:,None]+(inner_top-foot)[:,None]*f
    u = np.broadcast_to((angles*215)[:,None], z.shape)
    fade = np.minimum(1,f*10)*np.minimum(1,(1-f)*10)
    residual = scan(u,z,g)*g['scan_relief_m']
    # Broad weathering gives buttresses different shapes at different elevations.
    residual += 1.7*np.sin(u*.115+z*.027)*np.sin(z*.105+u*.016)
    r -= np.clip(residual,-g['maximum_relief_m'],g['maximum_relief_m'])*fade
    inner = polar(r,z)
    ridge = base[:,16:20,:].copy()
    ridge[:,:,2] += crown[:,None]*np.array([.12,0,0,0])[None,:]
    ridge = polar(np.linalg.norm(ridge[:,:,:2],axis=2),ridge[:,:,2])
    f = np.arange(1,g['outer_rows']+1,dtype=float)[None,:]/g['outer_rows']
    top_z = ridge[:,-1,2][:,None]
    z = top_z+(-25-top_z)*f
    r = np.where(z>6,outer[:,None]-16*(z-6)/(top_z-6),outer[:,None]+24*(6-z)/31)
    u = np.broadcast_to((angles*390)[:,None],z.shape)
    fade = np.minimum(1,f*10)*np.minimum(1,(1-f)*10)
    residual = scan(u+97,z,g)*g['scan_relief_m']+1.3*np.sin(u*.075+z*.033)*np.sin(z*.1)
    r += np.clip(residual,-g['maximum_relief_m'],g['maximum_relief_m'])*fade
    outer_wall = polar(r,z)
    grid = np.concatenate((base[:,:4,:],inner,ridge,outer_wall),axis=1)
    width = grid.shape[1]; vertices = grid.reshape(-1,3).tolist(); faces=[]; roles=[]
    intervals = ['seabed','sand','sand']+['rock']*g['inner_rows']+['ground']*4+['rock']*g['outer_rows']
    assert len(intervals)==width-1
    for i in range(n):
        for j in range(width-1):
            a=i*width+j; b=a+1; c=a+width; d=c+1
            # Alternating diagonals avoid directional grid shading on displaced rock.
            faces.extend([(a,b,c),(b,d,c)] if (i+j)%2 else [(a,b,d),(a,d,c)])
            roles.extend([intervals[j]]*2)
    lower=[]
    for i in range(n+1):
        pair=[]
        for j in (0,width-1):
            x,y,_=grid[i,j];pair.append(len(vertices));vertices.append((x,y,t['bottom_z_m']))
        lower.append(pair)
    for i in range(n):
        for j,k in ((0,0),(width-1,1)):
            a=i*width+j;b=(i+1)*width+j;c=lower[i][k];d=lower[i+1][k]
            faces.extend([(a,b,d),(a,d,c)]);roles.extend(['rock']*2)
        a,b=lower[i];c,d=lower[i+1]
        faces.extend([(a,c,d),(a,d,b)]);roles.extend(['rock']*2)
    # Cross-section end caps triangulated in authoring after material assignment.
    for i in (0,n):
        ring=[i*width+j for j in range(width)]+[lower[i][1],lower[i][0]]
        if (index==0 and i==0) or (index==t['sectors']-1 and i==n):
            # Only the two exposed headland cheeks need physical detail. Other
            # sector caps are buried internal closures and retain compact topology.
            from mathutils import Vector,geometry
            boundary=np.array([(math.hypot(*vertices[k][:2]),vertices[k][2]) for k in ring])
            a=boundary;b=np.roll(a,-1,axis=0);ab=b-a
            points=[Vector(q) for q in boundary];nb=len(points);step=g['endcap_grid_m']
            for zc in np.arange(3,float(a[:,1].max()),step):
                for rc in np.arange(float(a[:,0].min())+step,float(a[:,0].max()),step):
                    crossing=((a[:,1]>zc)!=(b[:,1]>zc)) & (rc<ab[:,0]*(zc-a[:,1])/np.where(ab[:,1]!=0,ab[:,1],1)+a[:,0])
                    if not np.count_nonzero(crossing)%2:continue
                    q=np.array([rc,zc]);v=np.clip(np.sum((q-a)*ab,axis=1)/np.maximum(np.sum(ab*ab,axis=1),1e-20),0,1)
                    if np.min(np.linalg.norm(q-(a+ab*v[:,None]),axis=1))<.2:continue
                    points.append(Vector((rc,zc)))
            coords,_,tris,orig,_,_=geometry.delaunay_2d_cdt(points,[],[list(range(nb))],1,1e-7,True)
            mapping={};fresh=[]
            for k,ids in enumerate(orig):
                match=[v for v in ids if v<nb]
                if match:mapping[k]=ring[match[0]]
                else:fresh.append(k)
            if fresh:
                rz=np.array([coords[k][:] for k in fresh]);rr=rz[:,0];zz=rz[:,1]
                u=(rr-foot[i])/(outside[i]-foot[i]);side=-1 if index==0 else 1
                fade=np.minimum(1,np.maximum(0,(zz-2.4)/8))*np.sin(np.pi*np.clip(u,0,1))
                depth=(4+scan(rr,zz,g)*g['scan_relief_m'])*fade
                angle=angles[i]+side*(math.radians(m['end_bulge_deg'])*np.sin(math.pi*u)+depth/rr)
                for k,r,ang,z0 in zip(fresh,rr,angle,zz):
                    mapping[k]=len(vertices);vertices.append((float(r*np.cos(ang)),float(r*np.sin(ang)),float(z0)))
            for tri in tris:
                faces.append(tuple(mapping[k] for k in tri));roles.append('rock')
        else:
            faces.append(tuple(ring));roles.append('rock')
    return vertices,faces,roles


def floor(p):
    return B.floor(p)

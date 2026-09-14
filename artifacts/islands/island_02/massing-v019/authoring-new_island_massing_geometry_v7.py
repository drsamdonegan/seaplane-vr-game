"""Compact V5 terrain with a fractured asymmetric rock arch; V6 retained as shape probe."""
from pathlib import Path
import hashlib
import math
import bpy
import bmesh
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
CACHE={}

def initialize(p):
    source=ROOT/p['compact']['source_blend']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==p['compact']['source_sha256']
    with bpy.data.libraries.load(str(source),link=False) as (available,loaded):
        loaded.objects=[n for n in available.objects if n.startswith('SM_Island02_')]
    assert len(loaded.objects)==17
    mats=set()
    for o in loaded.objects:
        assert o.type=='MESH' and all(abs(o.matrix_world[i][j]-(1 if i==j else 0))<1e-7 for i in range(4) for j in range(4))
        mesh=o.data;mats.update(mesh.materials)
        vertices=np.array([(v.co.x,-v.co.y,v.co.z) for v in mesh.vertices],dtype=float)
        faces=[tuple(reversed(f.vertices[:])) for f in mesh.polygons]
        roles=[mesh.materials[f.material_index].name.removeprefix('Island02_') for f in mesh.polygons]
        assert set(roles)<={'rock','ground','sand','seabed'}
        CACHE[o.name]=(vertices,faces,roles)
        bpy.data.objects.remove(o,do_unlink=True)
        if mesh.users==0:bpy.data.meshes.remove(mesh)
    for m in mats:
        if m.users==0:bpy.data.materials.remove(m)

def compact(p,values):
    a=np.array(values,dtype=float).copy();c=p['compact']
    a[:,0]*=c['xy_scale'];a[:,1]=c['pivot_y_m']+(a[:,1]-c['pivot_y_m'])*c['xy_scale']
    z=c['retained_shore_z_m'];a[:,2]=np.where(a[:,2]>z,z+(a[:,2]-z)*c['height_scale'],a[:,2])
    return a

def sector(p,index):
    v,f,r=CACHE[f'SM_Island02_Sector_{index:02d}'];return compact(p,v).tolist(),f,r
def floor(p):
    v,f,r=CACHE['SM_Island02_LagoonFloor'];return compact(p,v).tolist(),f,r

def object_mesh(name,vertices,faces,roles,keys):
    m=bpy.data.meshes.new(name);m.from_pydata([(x,-y,z) for x,y,z in vertices],[],[tuple(reversed(f)) for f in faces]);m.update()
    for key in keys:m.materials.append(bpy.data.materials.get('Island02_'+key) or bpy.data.materials.new('Island02_'+key))
    for f,r in zip(m.polygons,roles):f.material_index=keys.index(r)
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o

def extra(p):
    t=p['terrain'];g=p['geology'];s=p['arch'];n=s['angular_steps'];width=4+g['inner_rows']+4+g['outer_rows']
    left=CACHE[f"SM_Island02_Sector_{t['sectors']-1:02d}"][0][t['steps_per_sector']*width:(t['steps_per_sector']+1)*width]
    right=CACHE['SM_Island02_Sector_00'][0][:width]
    assert len(left)==len(right)==width
    rl=np.linalg.norm(left[:,:2],axis=1);rr=np.linalg.norm(right[:,:2],axis=1)
    al=np.mod(np.arctan2(left[:,1],left[:,0]),2*math.pi);ar=np.mod(np.arctan2(right[:,1],right[:,0]),2*math.pi)
    assert np.all(ar>al)
    grid=[]
    for i in range(n+1):
        u=i/n;wave=math.sin(math.pi*u);r=rl*(1-u)+rr*u;angle=al*(1-u)+ar*u;z=left[:,2]*(1-u)+right[:,2]*u
        r+=wave*1.4*np.sin(u*13+z*.11)*np.minimum(1,np.maximum(0,z/12))
        values=compact(p,np.stack([r*np.cos(angle),r*np.sin(angle),z],axis=1))
        values[:,2]+=s['crown_lift_m']*wave**2*np.minimum(1,np.maximum(0,(z-2.4)/18))
        # Continue actual relief across the added neck. The endpoint profiles stay
        # exact; metre-scale bedding ledges and fractures break the smooth loft.
        height=values[:,2];x=values[:,0];y=values[:,1]
        bedding=.35*np.sin(height*2.6+.3*np.sin(x*.3))+.22*np.sin(height*5.2+x*.08)
        fractures=.48*np.sin(x*.53+y*.27+height*.71)*np.sin(height*1.4-y*.3)
        macro=.7*np.sin(x*.16-height*.24)*np.sin(y*.29+height*.18)
        envelope=wave**2*np.clip((height-1)/3,0,1)
        # Opposite cliff faces receive opposite radial relief, leaving shoulders
        # substantial and the joined seam unchanged.
        radial=np.stack([np.cos(angle),np.sin(angle)],axis=1)
        side=np.where(np.arange(width)<4+g['inner_rows'],-1.,1.)
        values[:,:2]+=radial*((bedding+fractures+macro)*envelope*side)[:,None]
        grid.append(values)
    grid=np.array(grid);v=grid.reshape(-1,3).tolist();f=[];roles=[]
    intervals=['seabed','sand','sand']+['rock']*g['inner_rows']+['ground']*4+['rock']*g['outer_rows']
    for i in range(n):
        for j in range(width-1):
            a=i*width+j;b=a+1;c=a+width;d=c+1
            f.extend([(a,b,d),(a,d,c)]);roles.extend([intervals[j]]*2)
    lower=[]
    for i in range(n+1):
        pair=[]
        for j in (0,width-1):
            x,y,_=grid[i,j];pair.append(len(v));v.append((x,y,t['bottom_z_m']))
        lower.append(pair)
    for i in range(n):
        for j,k in ((0,0),(width-1,1)):
            a=i*width+j;b=(i+1)*width+j;c=lower[i][k];d=lower[i+1][k]
            f.extend([(a,b,d),(a,d,c)]);roles.extend(['rock']*2)
        a,b=lower[i];c,d=lower[i+1];f.extend([(a,c,d),(a,d,b)]);roles.extend(['rock']*2)
    for i in (0,n):f.append(tuple([i*width+j for j in range(width)]+[lower[i][1],lower[i][0]]));roles.append('rock')
    keys=list(p['materials']);body=object_mesh('ARCH_BOOLEAN_BODY',v,f,roles,keys)
    # A lobed, irregular barrel-vault cutter goes below the bed and fully through the
    # neck. It creates a navigable opening and physical roof in the actual rock solid.
    lo=min(q[1] for q in v)-s['aperture_end_margin_m'];hi=max(q[1] for q in v)+s['aperture_end_margin_m']
    cut=[];count=s['aperture_curve_steps']+3
    for i in range(s['longitudinal_steps']+1):
        y=lo+(hi-lo)*i/s['longitudinal_steps'];offset=.25*math.sin(y*.12)
        half=s['aperture_half_width_m']+.3*math.sin(y*.21)
        ring=[(-half+offset,y,s['aperture_bottom_m']),(half+offset,y,s['aperture_bottom_m'])]
        for j in range(s['aperture_curve_steps']+1):
            phi=math.pi*j/s['aperture_curve_steps'];rough=s['aperture_roughness_m']*math.sin(phi*7+y*.27)*math.sin(phi)
            # Uneven jointed roof: a high off-centre crown and sloping broken
            # shoulders. This profile is deliberately not a semicircular tunnel.
            q=j/s['aperture_curve_steps']
            profile_x=np.interp(q,[0,.17,.36,.49,.65,.83,1],[1,.91,.6,.13,-.4,-.8,-1])
            profile_z=np.interp(q,[0,.17,.36,.49,.65,.83,1],[0,.42,.84,1,.89,.49,0])
            recess=.3*math.sin(y*.65+phi*5)+.22*math.sin(y*1.65+phi*13)
            ring.append((offset+(half+rough)*profile_x+recess*math.sin(phi),y,s['aperture_side_height_m']+(s['aperture_roof_add_m']+rough)*profile_z+recess*math.sin(phi)))
        assert len(ring)==count;cut.extend(ring)
    cf=[]
    for i in range(s['longitudinal_steps']):
        for j in range(count):
            a=i*count+j;b=i*count+(j+1)%count;c=a+count;d=b+count;cf.append((a,b,d,c))
    cf.extend([tuple(range(count)),tuple(s['longitudinal_steps']*count+j for j in reversed(range(count)))])
    cutter=object_mesh('ARCH_BOOLEAN_CUTTER',cut,cf,['rock']*len(cf),keys)
    bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
    modifier=body.modifiers.new('Natural water passage','BOOLEAN');modifier.operation='DIFFERENCE';modifier.solver='EXACT';modifier.object=cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    m=body.data;bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),'Natural arch Boolean is not closed manifold'
    assert bm.calc_volume(signed=True)>0,'Natural arch volume is not positive'
    bm.to_mesh(m);bm.free();m.update()
    result=([(q.co.x,-q.co.y,q.co.z) for q in m.vertices],[tuple(reversed(q.vertices[:])) for q in m.polygons],[keys[q.material_index] for q in m.polygons])
    for o in (body,cutter):
        mesh=o.data;bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(mesh)
    return [(s['name'],result)]

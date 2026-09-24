"""Approved structural revision four: close-view fractured limestone heightfield."""
from pathlib import Path
import bpy, math, json, hashlib, collections, importlib.util
import numpy as np
from mathutils import Vector, geometry, kdtree, noise
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-structure-v4'
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'

def h(i,j,k=0):
    v=math.sin(i*127.1+j*311.7+k*73.23)*43758.5453123
    return v-math.floor(v)

def prepare(cycle=4):
    global OUT
    OUT=ROOT/('artifacts/environment/cliff-structure-v'+str(cycle))
    assert not OUT.exists(),'Retain prior candidates'
    profile=json.loads((ROOT/'scripts/game/cliff_structure.json').read_text())['revision'+str(cycle)+'_profile']
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_A'];mesh=o.data
    oldverts=[v.co.copy() for v in mesh.vertices];oldfaces=[list(p.vertices) for p in mesh.polygons]
    oldnormals=[n.vector.copy() for n in mesh.corner_normals]
    amin,amax,zmin,zmax,rmax,xmax=profile['domain']
    selected={p.index for p in mesh.polygons if amin<math.degrees(math.atan2(p.center.y-100,p.center.x))<amax
              and zmin<p.center.z<zmax and 75<math.hypot(p.center.x,p.center.y-100)<rmax and p.center.x<xmax}
    ef=collections.defaultdict(list)
    for p in mesh.polygons:
        for edge in p.edge_keys:ef[edge].append(p.index)
    border=[e for e,fs in ef.items() if sum(f in selected for f in fs)==1]
    adj=collections.defaultdict(list)
    for a,b in border:adj[a].append(b);adj[b].append(a)
    assert all(len(v)==2 for v in adj.values())
    ring=[min(adj)];previous=None;current=ring[0]
    while True:
        nxt=next(i for i in adj[current] if i!=previous)
        if nxt==ring[0]:break
        assert nxt not in ring
        ring.append(nxt);previous,current=current,nxt
    assert len(ring)==len(adj),'One connected boundary required'
    params=[Vector((math.atan2(oldverts[i].y-100,oldverts[i].x)*100,oldverts[i].z)) for i in ring]
    if sum(a.x*b.y-b.x*a.y for a,b in zip(params,params[1:]+params[:1]))<0:ring.reverse();params.reverse()
    nbound=len(params);a=np.array(params);b=np.roll(a,-1,axis=0);ab=b-a
    def inside(q):
        x,y=q
        crossing=((a[:,1]>y)!=(b[:,1]>y)) & (x < ab[:,0]*(y-a[:,1])/np.where(ab[:,1]!=0,ab[:,1],1)+a[:,0])
        return bool(np.count_nonzero(crossing)%2)
    def distance(q):
        q=np.asarray(q,dtype=float);t=np.clip(np.sum((q-a)*ab,axis=1)/np.maximum(np.sum(ab*ab,axis=1),1e-20),0,1)
        return float(np.min(np.linalg.norm(q-(a+ab*t[:,None]),axis=1)))
    # Fit the underlying wall inclination, removing repeated shelf modulation.
    angles=np.arange(a[:,0].min(),a[:,0].max()+.51,.5);fits=[];angular=[]
    for u in angles:
        direction=Vector((math.cos(u/100),math.sin(u/100),0));values=[]
        for z in np.arange(1,41,1):
            hit,loc,_,_=o.ray_cast(Vector((0,100,float(z))),direction,distance=300)
            if hit:values.append((z,math.hypot(loc.x,loc.y-100)))
        if len(values)<2:continue
        coef=np.polyfit(np.array(values)[:,0],np.array(values)[:,1],1);fits.append(coef);angular.append(u)
    assert len(angular)>20,'Measured wall profile support required'
    fits=np.array(fits)
    # An irregular anisotropic fracture network. Each cell has a planar face;
    # its joint retreats into the wall. No albedo/shadow painting is involved.
    seeds=[];attributes=[]
    sx,szscale=profile.get('fracture_spacing_m',[2,.8])
    if cycle==4:
        for j in range(-2,55):
            for i in range(math.floor(a[:,0].min()/2)-2,math.ceil(a[:,0].max()/2)+3):
                u=(i+.8*(h(i,j)-.5))*2
                z=(j+.85*(h(i,j,1)-.5))*.8+.075*math.sin(u*.18)+u*.008
                seeds.append((u/sx,z/szscale,0));attributes.append((u,z,.18+.43*h(i,j,2),.11*(h(i,j,3)-.5),.18*(h(i,j,4)-.5)))
    else:
        z=-2.;j=0
        while z<float(a[:,1].max())+3:
            u=float(a[:,0].min())-5;i=0
            while u<float(a[:,0].max())+5:
                zz=z+.15*noise.noise(Vector((u*.6,j*.3,11)))+.02*u
                lo,hi=profile['face_relief_m'];relief=lo+(hi-lo)*h(i,j,2)
                seeds.append((u/sx,zz/szscale,0));attributes.append((u,zz,relief,.2*(h(i,j,3)-.5),.4*(h(i,j,4)-.5)))
                lo,hi=profile['column_width_m'];u+=lo+(hi-lo)*h(i,j,8)**2;i+=1
            lo,hi=profile['row_height_m'];z+=lo+(hi-lo)*h(j,13,9)**2;j+=1
    tree=kdtree.KDTree(len(seeds))
    for i,co in enumerate(seeds):tree.insert(co,i)
    tree.balance()
    coords=list(params)
    step=profile['grid_step_m']
    for iz,z in enumerate(np.arange(float(a[:,1].min())+step*2/3,float(a[:,1].max()),step)):
        for u in np.arange(float(a[:,0].min())+step*2/3+(iz%2)*step/2,float(a[:,0].max()),step):
            q=Vector((u,z))
            if inside(q) and distance(q)>.07:coords.append(q)
    points,_,triangles,orig,_,_=geometry.delaunay_2d_cdt(coords,[],[list(range(nbound))],1,1e-7,True)
    boundary={}
    for i,ids in enumerate(orig):
        found=[v for v in ids if v<nbound];assert len(found)<=1
        if found:boundary[i]=ring[found[0]]
    assert len(boundary)==nbound
    projected=[Vector((math.atan2(v.y-100,v.x)*100,v.z,0)) for v in oldverts]
    chart_faces=[oldfaces[i] for i in sorted(selected) if (projected[oldfaces[i][1]]-projected[oldfaces[i][0]]).cross(projected[oldfaces[i][2]]-projected[oldfaces[i][0]]).length>1e-9]
    chart=BVHTree.FromPolygons(projected,chart_faces,all_triangles=True)
    vertices=[v.copy() for v in oldverts];mapping={};max_delta=0;missing=0;max_chart_distance=0
    for i,q in enumerate(points):
        if i in boundary:mapping[i]=boundary[i];continue
        u,z=q;direction=Vector((math.cos(u/100),math.sin(u/100),0))
        hit,loc,_,_=o.ray_cast(Vector((0,100,z)),direction,distance=300)
        if not hit:
            point,_,face_id,dist=chart.find_nearest(Vector((u,z,0)))
            assert point is not None and dist<.002,'Interior point must belong to the original projected triangle domain'
            face=chart_faces[face_id]
            loc=geometry.barycentric_transform(point,*[projected[k] for k in face],*[oldverts[k] for k in face])
            missing+=1;max_chart_distance=max(max_chart_distance,dist)
        original_r=math.hypot(loc.x,loc.y-100)
        slope=np.interp(u,angular,fits[:,0]);intercept=np.interp(u,angular,fits[:,1]);base=slope*z+intercept
        (p1,k1,d1),(p2,k2,d2)=tree.find_n(Vector((u/sx,z/szscale,0)),2)
        gap=(d2*d2-d1*d1)/(2*max((p2-p1).length,1e-8))
        su,sz,relief,tiltu,tiltz=attributes[k1]
        face=base-relief+tiltu*(u-su)+tiltz*(z-sz)
        # Linear cut bevels retain a fractured rather than melted profile.
        joint=profile.get('joint_depth_m',.20);width=profile.get('bevel_width',.16)
        radius=(base+joint)+(face-base-joint)*min(1,max(0,gap/width))
        if cycle>4:
            radius+=profile['macro_variation_m']*noise.noise(Vector((u*.23,z*.31,7)))
            radius+=profile['erosion_m']*(noise.noise(Vector((u*3.4,z*4.1,19)))+.35*noise.noise(Vector((u*8.2,z*9.1,23))))
        t=min(1,distance(q)/profile['seam_blend_m']);blend=t*t*(3-2*t)
        radius=original_r+(radius-original_r)*blend
        max_delta=max(max_delta,abs(radius-original_r));mapping[i]=len(vertices)
        vertices.append(Vector((radius*direction.x,100+radius*direction.y,z)))
    kept=[i for i in range(len(oldfaces)) if i not in selected];faces=[oldfaces[i] for i in kept]
    for tri in triangles:
        assert len(tri)==3
        f=[mapping[i] for i in tri];v0,v1,v2=[vertices[k] for k in f];n=(v1-v0).cross(v2-v0)
        center=(v0+v1+v2)/3
        if n.dot(Vector((-center.x,100-center.y,0)))<0:f.reverse()
        assert n.length>1e-9
        faces.append(f)
    counts=collections.Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in faces for i in range(len(f)))
    old_open={e for e,fs in ef.items() if len(fs)==1};new_open={e for e,n in counts.items() if n==1}
    if old_open!=new_open:
        diag=dict(old_open=len(old_open),new_open=len(new_open),added=[dict(edge=e,points=[list(vertices[k]) for k in e]) for e in sorted(new_open-old_open)],removed=[dict(edge=e,points=[list(vertices[k]) for k in e]) for e in sorted(old_open-new_open)])
        (ROOT/'gates/cliff-reopen/topology4.json').write_text(json.dumps(diag,indent=2)+'\n')
    assert {e for e,n in counts.items() if n==1}=={e for e,fs in ef.items() if len(fs)==1}
    assert sum(n>2 for n in counts.values())==sum(len(fs)>2 for fs in ef.values())
    assert all(counts[tuple(sorted(e))]==len(ef[e]) for e in border)
    rebuilt=bpy.data.meshes.new('CliffFractured_02_A');rebuilt.from_pydata(vertices,[],faces);rebuilt.update()
    for mat in mesh.materials:rebuilt.materials.append(mat)
    for i,old in enumerate(kept):rebuilt.polygons[i].material_index=mesh.polygons[old].material_index;rebuilt.polygons[i].use_smooth=mesh.polygons[old].use_smooth
    for p in list(rebuilt.polygons)[len(kept):]:p.use_smooth=cycle>4
    if cycle>4:rebuilt.set_sharp_from_angle(angle=math.radians(profile['sharp_angle_degrees']))
    # Rebuilding topology must not smooth the untouched cliff into the new patch.
    normals=[n.vector.copy() for n in rebuilt.corner_normals]
    for i,old in enumerate(kept):
        for dest,src in zip(rebuilt.polygons[i].loop_indices,mesh.polygons[old].loop_indices):normals[dest]=oldnormals[src]
    rebuilt.normals_split_custom_set(normals)
    for layer in mesh.uv_layers:
        uv=rebuilt.uv_layers.new(name=layer.name)
        for i,old in enumerate(kept):
            for dest,src in zip(rebuilt.polygons[i].loop_indices,mesh.polygons[old].loop_indices):uv.data[dest].uv=layer.data[src].uv
        for p in list(rebuilt.polygons)[len(kept):]:
            for loop in p.loop_indices:
                v=rebuilt.vertices[rebuilt.loops[loop].vertex_index].co;uv.data[loop].uv=(math.atan2(v.y-100,v.x)*100/3,v.z/3)
    o.data=rebuilt
    OUT.mkdir();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffStructure.blend'))
    result=dict(source_cycle=cycle,source_cap=6,native_cycles=0,profile=profile,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                candidate_sha256=hashlib.sha256((OUT/'CliffStructure.blend').read_bytes()).hexdigest(),removed_faces=len(selected),
                new_faces=len(triangles),original_seam_vertices=nbound,original_open_edges_preserved=True,new_nonmanifold_edges=0,
                unchanged_faces=len(kept),max_profile_change_m=max_delta,verdict='PENDING_SOURCE_VISUAL_REVIEW',
                radial_miss_chart_fallbacks=missing,max_projected_fallback_distance_m=max_chart_distance,
                lower_lods_current=False,lightmap_uv_qualified=False,runtime_collision_accepted=False,
                note='All other source objects, original boundary positions and outside triangles preserved. This revision covers the actual beach-spawn wall. Material UVs on changed faces are provisional; no native import yet.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

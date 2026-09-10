"""Blender MCP: broad sedimentary wall replacement on the compact lagoon.

Removes connected base-wall faces; preserves the original seam and all outside faces.
The capped full-scan overlay and procedural fracture campaigns are not restarted.
"""
from pathlib import Path
import bpy, math, json, hashlib, collections, importlib.util
import numpy as np
from mathutils import Vector, geometry, kdtree, noise
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-bedding-v1'
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'

def h(i,j,k=0):
    v=math.sin(i*127.1+j*311.7+k*73.23)*43758.5453123
    return v-math.floor(v)


def prepare(revision=1):
    global OUT
    assert revision in [1,2,3]
    OUT=ROOT/('artifacts/environment/cliff-bedding-v'+str(revision))
    cycle=9; suffix=''
    assert not OUT.exists(), 'Preserve previous source review'
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve(), 'Inspect the accepted source before authoring'
    profile=dict(domain=[-5,42,2,26,190,300],grid_step_m=.18,seam_blend_m=3.0,
                 sharp_angle_degrees=38,scan_relief_scale=2.0,max_relief_m=.9)
    if revision==2:profile.update(scan_relief_scale=.4,max_relief_m=.25,sharp_angle_degrees=70,displacement_filter_m=.05)
    if revision==3:profile.update(scan_relief_scale=1.2,max_relief_m=.55,sharp_angle_degrees=70,displacement_filter_m=.04,height_direction=-1)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_B'];mesh=o.data
    oldverts=[v.co.copy() for v in mesh.vertices];oldfaces=[list(p.vertices) for p in mesh.polygons]
    oldnormals=[n.vector.copy() for n in mesh.corner_normals]
    amin,amax,zmin,zmax,rmax,xmax=profile['domain']
    selected={p.index for p in mesh.polygons if amin<math.degrees(math.atan2(p.center.y-100,p.center.x))<amax
              and zmin<p.center.z<zmax and 75<math.hypot(p.center.x,p.center.y-100)<rmax and p.center.x<xmax}
    ef=collections.defaultdict(list)
    for p in mesh.polygons:
        for edge in p.edge_keys:ef[edge].append(p.index)
    neighbors=collections.defaultdict(set)
    for fs in ef.values():
        if len(fs)==2 and all(f in selected for f in fs):
            neighbors[fs[0]].add(fs[1]);neighbors[fs[1]].add(fs[0])
    remaining=set(selected);groups=[]
    while remaining:
        group={remaining.pop()};todo=list(group)
        while todo:
            new=neighbors[todo.pop()] & remaining;remaining-=new;group|=new;todo.extend(new)
        groups.append(group)
    selected=max(groups,key=len)
    boundary_expansion_faces=0
    border=[e for e,fs in ef.items() if sum(f in selected for f in fs)==1]
    adj=collections.defaultdict(list)
    for va,vb in border:adj[va].append(vb);adj[vb].append(va)
    assert all(len(v)==2 for v in adj.values())
    ring=[min(adj)];previous=None;current=ring[0]
    while True:
        nxt=next(i for i in adj[current] if i!=previous)
        if nxt==ring[0]:break
        assert nxt not in ring
        ring.append(nxt);previous,current=current,nxt
    assert len(ring)==len(adj)
    params=[Vector((math.atan2(oldverts[i].y-100,oldverts[i].x)*100,oldverts[i].z)) for i in ring]
    if sum(a.x*b.y-b.x*a.y for a,b in zip(params,params[1:]+params[:1]))<0:ring.reverse();params.reverse()
    chart_seam_adjustment=0.0
    nbound=len(params);a=np.array(params);b=np.roll(a,-1,axis=0);ab=b-a
    def inside(q):
        x,y=q
        crossing=((a[:,1]>y)!=(b[:,1]>y)) & (x < ab[:,0]*(y-a[:,1])/np.where(ab[:,1]!=0,ab[:,1],1)+a[:,0])
        return bool(np.count_nonzero(crossing)%2)
    def distance(q):
        q=np.asarray(q,dtype=float);t=np.clip(np.sum((q-a)*ab,axis=1)/np.maximum(np.sum(ab*ab,axis=1),1e-20),0,1)
        return float(np.min(np.linalg.norm(q-(a+ab*t[:,None]),axis=1)))
    def edge_inside(p,q):
        r=np.asarray(q)-np.asarray(p);delta=a-np.asarray(p)
        den=r[0]*ab[:,1]-r[1]*ab[:,0];valid=np.abs(den)>1e-12;safe=np.where(valid,den,1)
        t=(delta[:,0]*ab[:,1]-delta[:,1]*ab[:,0])/safe
        v=(delta[:,0]*r[1]-delta[:,1]*r[0])/safe
        return not np.any(valid & (t>0) & (t<1) & (v>0) & (v<1))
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
    # Source displacement encodes actual sedimentary fractures. The measured
    # field is sampled in metres with offset tiles, retaining bedding direction.
    displacement_file=ROOT/'artifacts/environment/limestone-material-source/cliff_side/cliff_side_disp_4k.exr'
    assert hashlib.sha256(displacement_file.read_bytes()).hexdigest()=='5862340f3ac119c715e857ad858aaf2cdc10b7a8c4573c62ccb127c0e84a10d4'
    image=bpy.data.images.load(str(displacement_file),check_existing=True)
    image.colorspace_settings.name='Non-Color'
    raw=np.empty(len(image.pixels),np.float32);image.pixels.foreach_get(raw)
    field=raw.reshape(image.size[1],image.size[0],4)[:,:,0].astype(float)-.5771484375
    if profile.get('displacement_filter_m'):
        sigma_x=profile['displacement_filter_m']/8*field.shape[1]
        sigma_y=profile['displacement_filter_m']/7*field.shape[0]
        fy=np.fft.fftfreq(field.shape[0])[:,None];fx=np.fft.rfftfreq(field.shape[1])[None,:]
        field=np.fft.irfft2(np.fft.rfft2(field)*np.exp(-2*math.pi**2*((fx*sigma_x)**2+(fy*sigma_y)**2)),s=field.shape)
    def bilinear(u,v):
        x=(u%1)*(field.shape[1]-1);y=(v%1)*(field.shape[0]-1)
        ix=int(x);iy=int(y);fx=x-ix;fy=y-iy
        return (1-fx)*((1-fy)*field[iy,ix]+fy*field[min(iy+1,field.shape[0]-1),ix])+fx*((1-fy)*field[iy,min(ix+1,field.shape[1]-1)]+fy*field[min(iy+1,field.shape[0]-1),min(ix+1,field.shape[1]-1)])
    def sample(u,z):
        # Nine overlapping shifted fields eliminate exact periodic repetition.
        # Horizontal feature scale is corrected for the current .7 XY scene scale.
        x=u*.7/8; y=z/7
        total=weight=0.
        for iy in range(math.floor(y)-1,math.floor(y)+2):
            for ix in range(math.floor(x)-1,math.floor(x)+2):
                dx=x-ix;dy=y-iy;w=max(0,1-abs(dx))*max(0,1-abs(dy))
                w=w*w*(3-2*w)
                if w:
                    total+=w*bilinear(dx+h(ix,iy,1),dy+h(ix,iy,2));weight+=w
        measured=total/max(weight,1e-9)
        macro=.12*noise.noise(Vector((u*.12,z*.17,17)))
        return measured+macro
    coords=list(params)
    step=profile['grid_step_m']
    for iz,z in enumerate(np.arange(float(a[:,1].min())+step*2/3,float(a[:,1].max()),step)):
        for u in np.arange(float(a[:,0].min())+step*2/3+(iz%2)*step/2,float(a[:,0].max()),step):
            q=Vector((u,z))
            if inside(q) and distance(q)>.07:coords.append(q)
    constraints=[]
    points,_,triangles,orig,_,_=geometry.delaunay_2d_cdt(coords,constraints,[list(range(nbound))],1,1e-5 if constraints else 1e-7,True)
    boundary={}
    for i,ids in enumerate(orig):
        found=[v for v in ids if v<nbound];assert len(found)<=1
        if found:boundary[i]=ring[found[0]]
    assert len(boundary)==nbound
    projected=[Vector((math.atan2(v.y-100,v.x)*100,v.z,0)) for v in oldverts]
    chart_faces=[oldfaces[i] for i in sorted(selected) if (projected[oldfaces[i][1]]-projected[oldfaces[i][0]]).cross(projected[oldfaces[i][2]]-projected[oldfaces[i][0]]).length>1e-9]
    chart=BVHTree.FromPolygons(projected,chart_faces,all_triangles=True)
    vertices=[v.copy() for v in oldverts];weights=[0.0]*len(oldverts);mapping={};max_delta=0;missing=0;max_chart_distance=0
    for i,q in enumerate(points):
        if i in boundary:mapping[i]=boundary[i];continue
        u,z=q;direction=Vector((math.cos(u/100),math.sin(u/100),0))
        hit,loc,_,_=o.ray_cast(Vector((0,100,z)),direction,distance=300)
        if not hit:
            point,_,face_id,dist=chart.find_nearest(Vector((u,z,0)))
            assert point is not None and dist<.002,'Interior point must belong to the original chart'
            face=chart_faces[face_id]
            loc=geometry.barycentric_transform(point,*[projected[k] for k in face],*[oldverts[k] for k in face])
            missing+=1;max_chart_distance=max(max_chart_distance,dist)
        original_r=math.hypot(loc.x,loc.y-100)
        slope=np.interp(u,angular,fits[:,0]);intercept=np.interp(u,angular,fits[:,1]);base=slope*z+intercept
        residual=sample(u,z)*profile['scan_relief_scale']
        radius=base+profile.get('height_direction',1)*float(np.clip(residual,-profile['max_relief_m'],profile['max_relief_m']))
        t=min(1,distance(q)/profile['seam_blend_m']);blend=t*t*(3-2*t)
        radius=original_r+(radius-original_r)*blend
        max_delta=max(max_delta,abs(radius-original_r));mapping[i]=len(vertices)
        if 'chart_warp_m' in profile:
            wu,wz=profile['chart_warp_m']
            uu=u+blend*wu*noise.noise(Vector((u*2.1,z*2.7,31)))
            zz=z+blend*wz*noise.noise(Vector((u*3.1,z*2.1,37)))
            direction=Vector((math.cos(uu/100),math.sin(uu/100),0));z=zz
        vertices.append(Vector((radius*direction.x,100+radius*direction.y,z)));weights.append(blend)
    welded=0;collapsed=0
    kept=[i for i in range(len(oldfaces)) if i not in selected];faces=[oldfaces[i] for i in kept]
    seen={tuple(sorted(f)) for f in faces};duplicates=0
    for tri in triangles:
        assert len(tri)==3
        f=[mapping[i] for i in tri]
        if len(set(f))<3:collapsed+=1;continue
        key=tuple(sorted(f))
        if key in seen:duplicates+=1;continue
        seen.add(key)
        v0,v1,v2=[vertices[k] for k in f];n=(v1-v0).cross(v2-v0)
        center=(v0+v1+v2)/3
        if n.dot(Vector((-center.x,100-center.y,0)))<0:f.reverse()
        assert n.length>1e-9,repr(dict(area2=n.length,indices=f,points=[list(vertices[k]) for k in f],chart=[list(points[k]) for k in tri]))
        faces.append(f)
    counts=collections.Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in faces for i in range(len(f)))
    old_open={e for e,fs in ef.items() if len(fs)==1};new_open={e for e,n in counts.items() if n==1}
    if old_open!=new_open:
        diag=dict(old_open=len(old_open),new_open=len(new_open),added=[dict(edge=e,points=[list(vertices[k]) for k in e]) for e in sorted(new_open-old_open)],removed=[dict(edge=e,points=[list(vertices[k]) for k in e]) for e in sorted(old_open-new_open)])
        index=1
        while (ROOT/f'gates/cliff-reopen/topology{cycle}{suffix}-{index}.json').exists():index+=1
        (ROOT/f'gates/cliff-reopen/topology{cycle}{suffix}-{index}.json').write_text(json.dumps(diag,indent=2)+'\n')
    assert {e for e,n in counts.items() if n==1}=={e for e,fs in ef.items() if len(fs)==1}
    assert sum(n>2 for n in counts.values())==sum(len(fs)>2 for fs in ef.values()),repr([(e,n) for e,n in counts.items() if n>2][:12])
    assert all(counts[tuple(sorted(e))]==len(ef[e]) for e in border)
    rebuilt=bpy.data.meshes.new('CliffBedding_02_B');rebuilt.from_pydata(vertices,[],faces);rebuilt.update()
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
    for attr in mesh.color_attributes:
        copied=rebuilt.color_attributes.new(name=attr.name,type=attr.data_type,domain=attr.domain)
        if attr.domain=='CORNER':
            for i,old in enumerate(kept):
                for dest,src in zip(rebuilt.polygons[i].loop_indices,mesh.polygons[old].loop_indices):copied.data[dest].color=attr.data[src].color
        elif attr.domain=='POINT':
            for i in range(len(oldverts)):copied.data[i].color=attr.data[i].color
            if cycle>=8:
                for i in range(len(oldverts),len(vertices)):
                    v=vertices[i];q=Vector((math.atan2(v.y-100,v.x)*100,v.z,0));point,_,face_id,dist=chart.find_nearest(q)
                    assert point is not None and dist<.002
                    face=chart_faces[face_id];colourweights=geometry.barycentric_transform(point,*[projected[j] for j in face],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
                    copied.data[i].color=sum((Vector(attr.data[j].color)*w for j,w in zip(face,colourweights)),Vector((0,0,0,0)))
    blendattr=rebuilt.color_attributes.new(name='CliffBlend',type='FLOAT_COLOR',domain='CORNER')
    scan_uv=rebuilt.uv_layers.new(name='ScanUV')
    for loop in rebuilt.loops:
        v=rebuilt.vertices[loop.vertex_index].co;u=math.atan2(v.y-100,v.x)*100
        scan_uv.data[loop.index].uv=((a[:,0].max()-u)/(a[:,0].max()-a[:,0].min()),(v.z-a[:,1].min())/(a[:,1].max()-a[:,1].min()))
        blendattr.data[loop.index].color=(weights[loop.vertex_index],0,0,1)
    o.data=rebuilt
    # Native review uses the already selected pale limestone material.
    OUT.mkdir();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffBedding.blend'))
    result=dict(source_revision='bedding-v'+str(revision),profile=profile,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                candidate_sha256=hashlib.sha256((OUT/'CliffBedding.blend').read_bytes()).hexdigest(),removed_faces=len(selected),boundary_expansion_faces=boundary_expansion_faces,chart_seam_adjustment_m=chart_seam_adjustment,
                new_faces=len(faces)-len(kept),precision_welded_vertices=welded,collapsed_precision_triangles=collapsed,duplicate_precision_triangles=duplicates,original_seam_vertices=nbound,original_open_edges_preserved=True,new_nonmanifold_edges=0,
                unchanged_faces=len(kept),max_profile_change_m=max_delta,verdict='PENDING_SOURCE_VISUAL_REVIEW',
                radial_miss_chart_fallbacks=missing,max_projected_fallback_distance_m=max_chart_distance,
                lower_lods_current=False,lightmap_uv_qualified=False,runtime_collision_accepted=False,
                note='All other source objects, original boundary positions and outside triangles preserved. This revision covers the broad wall from the beach toward departure. Material UVs on changed faces are provisional; no native import yet.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def review():
    assert Path(bpy.data.filepath).resolve()==(OUT/'CliffBedding.blend').resolve()
    scene=bpy.context.scene
    allowed={'SM_NAV_InteriorCliff_01','SM_NAV_InteriorCliff_02_A','SM_NAV_InteriorCliff_02_B','SM_NAV_InteriorCliff_03','SM_NAV_InteriorCliff_04','SM_NAV_Beach'}
    for o in scene.objects:
        o.hide_render=o.name not in allowed
        if o.name in allowed:o.scale=(.7,.7,1);o.location=(0,57,0)
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20
    scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    mat=bpy.data.materials.get('StructuralNeutralClay');assert mat
    scene.view_layers[0].material_override=mat
    for o in scene.objects:
        if o.type=='LIGHT':o.hide_render=False
    if not scene.camera:
        scene.camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(scene.camera)
    scene.camera.data.lens=24
    destination=OUT/'review';assert not destination.exists();destination.mkdir()
    views=json.loads((ROOT/'scripts/game/lagoon_compact_views.json').read_text())['views']
    for view in views:
        if view['name'] not in ['beach','pier']:continue
        pose=view['arguments']['captureTransform'];p=pose['location'];r=pose['rotation']
        yaw=math.radians(r['yaw']);pitch=math.radians(r['pitch'])
        scene.camera.location=(p['x']/100,-p['y']/100,p['z']/100)
        direction=Vector((math.cos(yaw)*math.cos(pitch),-math.sin(yaw)*math.cos(pitch),math.sin(pitch)))
        scene.camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(destination/(view['name']+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'CliffBedding.blend'),use_scripts=False,load_ui=False)
    return dict(output=str(destination),native_evidence=False,source_clean=not bpy.data.is_dirty)

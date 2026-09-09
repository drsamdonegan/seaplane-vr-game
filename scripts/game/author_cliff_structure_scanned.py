"""Blender MCP: structural revision seven using measured photogrammetric relief.

Removes connected base-wall faces; preserves the original seam and all outside faces.
The capped full-scan overlay and procedural fracture campaigns are not restarted.
"""
from pathlib import Path
import bpy, math, json, hashlib, collections, importlib.util
import numpy as np
from mathutils import Vector, geometry, kdtree, noise
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-structure-v7'
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'

def h(i,j,k=0):
    v=math.sin(i*127.1+j*311.7+k*73.23)*43758.5453123
    return v-math.floor(v)


def attach_material(o,profile,atlas):
    # Match the existing backing approximation throughout the source comparison.
    with bpy.data.libraries.load(str(ROOT/'artifacts/environment/cliff-projection-v1/CliffProjection.blend'),link=False) as (src,dst):
        dst.materials=['MAT_Limestone_Layered.001']
    backing=dst.materials[0]
    for other in bpy.context.scene.objects:
        if other.type=='MESH' and 'InteriorCliff' in other.name:
            for i in range(len(other.data.materials)):other.data.materials[i]=backing
    material=backing.copy();material.name='MeasuredLimestoneSeamBlend'
    graph=material.node_tree;bsdf=next(n for n in graph.nodes if n.type=='BSDF_PRINCIPLED')
    original=bsdf.inputs['Base Color'].links[0].from_socket if bsdf.inputs['Base Color'].links else None
    uv=graph.nodes.new('ShaderNodeUVMap');uv.uv_map='ScanUV'
    tex=graph.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(atlas/'BaseColor.png'),check_existing=True);tex.extension='EXTEND'
    graph.links.new(uv.outputs[0],tex.inputs['Vector'])
    tint=graph.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(*profile['albedo_tint'],1)
    graph.links.new(tex.outputs['Color'],tint.inputs[1])
    attribute=graph.nodes.new('ShaderNodeVertexColor');attribute.layer_name='CliffBlend'
    separate=graph.nodes.new('ShaderNodeSeparateColor');graph.links.new(attribute.outputs['Color'],separate.inputs[0])
    mix=graph.nodes.new('ShaderNodeMixRGB');graph.links.new(separate.outputs['Red'],mix.inputs[0]);graph.links.new(tint.outputs[0],mix.inputs[2])
    if original:graph.links.new(original,mix.inputs[1])
    else:mix.inputs[1].default_value=bsdf.inputs['Base Color'].default_value[:]
    graph.links.new(mix.outputs[0],bsdf.inputs['Base Color'])
    # Geometry supplies the large relief; retain only restrained scan normal response.
    normaltex=graph.nodes.new('ShaderNodeTexImage');normaltex.image=bpy.data.images.load(str(atlas/'NormalLinear.exr'),check_existing=True);normaltex.image.colorspace_settings.name='Non-Color';normaltex.extension='EXTEND'
    graph.links.new(uv.outputs[0],normaltex.inputs['Vector'])
    normal=graph.nodes.new('ShaderNodeNormalMap');normal.uv_map='ScanUV';normal.inputs['Strength'].default_value=profile['normal_strength']
    graph.links.new(normaltex.outputs['Color'],normal.inputs['Color'])
    strength=graph.nodes.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=profile['normal_strength']
    graph.links.new(separate.outputs['Red'],strength.inputs[0]);graph.links.new(strength.outputs[0],normal.inputs['Strength'])
    # At the untouched seam the normal map has zero strength (geometric normal).
    graph.links.new(normal.outputs['Normal'],bsdf.inputs['Normal'])
    o.data.materials.append(material)
    for p in o.data.polygons:
        if any(o.data.color_attributes['CliffBlend'].data[l].color[0]>0 for l in p.loop_indices):p.material_index=len(o.data.materials)-1


def render(subdirectory='review-corrected',cycle=7):
    global OUT
    OUT=ROOT/('artifacts/environment/cliff-structure-v'+str(cycle))
    profile=json.loads((ROOT/'scripts/game/cliff_structure.json').read_text())['revision'+str(cycle)+'_profile']
    review=profile['review'];s=bpy.context.scene
    allowed={'SM_NAV_InteriorCliff_01','SM_NAV_InteriorCliff_02_A','SM_NAV_InteriorCliff_02_B','SM_NAV_InteriorCliff_03','SM_NAV_InteriorCliff_04','SM_NAV_Beach'}
    for o in s.objects:o.hide_render=o.name not in allowed
    destination=OUT/subdirectory;assert not destination.exists();destination.mkdir()
    camera=bpy.data.objects.new('CliffReviewCamera',bpy.data.cameras.new('CliffReviewCamera'));s.collection.objects.link(camera);s.camera=camera
    camera.data.lens=review.get('camera_lens_mm',24)
    sun=bpy.data.objects.new('CliffReviewSun',bpy.data.lights.new('CliffReviewSun','SUN'));s.collection.objects.link(sun)
    sun.data.energy=review['sun_energy'];sun.rotation_euler=tuple(math.radians(v) for v in review['sun_rotation_degrees'])
    s.world=bpy.data.worlds.new('CliffReviewWorld');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=review['world_strength']
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=review['samples'];s.render.threads_mode='FIXED';s.render.threads=8
    s.render.resolution_x,s.render.resolution_y=review['resolution'];s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.film_transparent=False;s.view_settings.view_transform='AgX';s.view_settings.exposure=0
    views={'beach':((79.65,190,2.95),(39,229,16)),
           'close':((48.80409048,184.66070979,2.95),(52.18503658,191.91117208,16)),
           'wide':((0,100,8),(70,213,20))}
    views=review.get('views',views)
    if profile.get('source_review_clay'):
        mat=bpy.data.materials.new('StructuralNeutralClay');mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=review['clay_colour'];bs.inputs['Roughness'].default_value=review['clay_roughness']
        s.view_layers[0].material_override=mat
    for name,(eye,target) in views.items():
        camera.location=eye;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(destination/(name+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffStructure.blend'))
    manifest=json.loads((OUT/'manifest.json').read_text());manifest['candidate_sha256']=hashlib.sha256((OUT/'CliffStructure.blend').read_bytes()).hexdigest()
    manifest['review_views']={name:dict(eye=eye,target=target) for name,(eye,target) in views.items()}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return dict(views=list(views),output=str(OUT),native_evidence=False)

def prepare(cycle=7,suffix=''):
    global OUT
    OUT=ROOT/('artifacts/environment/cliff-structure-v'+str(cycle)+suffix)
    assert not OUT.exists(),'Retain prior candidates'
    config=json.loads((ROOT/'scripts/game/cliff_structure.json').read_text())
    assert cycle in [7,8] and config['stage']=='REOPENED_USER_LIMESTONE_REALISM' and config['source_cycles_used']==cycle-1 and config['source_cycle_cap']==9, 'Use the remaining authorized structural budget'
    profile=config['revision'+str(cycle)+'_profile']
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
    atlas=ROOT/profile['atlas']
    measured=np.load(atlas/'surface.npz');field=measured['y'];valid=measured['valid']
    assert valid.all(), 'The replacement needs a continuous front surface'
    yy,xx=np.indices(field.shape);uu=xx/(field.shape[1]-1);vv=yy/(field.shape[0]-1)
    grid=np.column_stack((uu[::16,::16].ravel(),vv[::16,::16].ravel(),np.ones(uu[::16,::16].size)))
    plane=np.linalg.lstsq(grid,field[::16,::16].ravel(),rcond=None)[0]
    relief=field-(plane[0]*uu+plane[1]*vv+plane[2])
    if profile.get('depth_filter_sigma_world_m'):
        footprint=profile['depth_filter_sigma_world_m']
        for axis,extent in [(1,float(a[:,0].max()-a[:,0].min())),(0,float(a[:,1].max()-a[:,1].min()))]:
            sigma=footprint/extent*(field.shape[axis]-1);radius=math.ceil(sigma*3)
            t=np.arange(-radius,radius+1);kernel=np.exp(-.5*(t/sigma)**2);kernel/=kernel.sum()
            relief=np.apply_along_axis(lambda row:np.convolve(np.pad(row,(radius,radius),mode='edge'),kernel,mode='valid'),axis,relief)

    def sample(u,z):
        su=np.clip((a[:,0].max()-u)/(a[:,0].max()-a[:,0].min()),0,1)
        sv=np.clip((z-a[:,1].min())/(a[:,1].max()-a[:,1].min()),0,1)
        x=su*(field.shape[1]-1);y=sv*(field.shape[0]-1)
        ix=min(int(x),field.shape[1]-2);iy=min(int(y),field.shape[0]-2);fx=x-ix;fy=y-iy
        return float((1-fx)*((1-fy)*relief[iy,ix]+fy*relief[iy+1,ix])+fx*((1-fy)*relief[iy,ix+1]+fy*relief[iy+1,ix+1]))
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
            assert point is not None and dist<.002,'Interior point must belong to the original projected triangle domain'
            face=chart_faces[face_id]
            loc=geometry.barycentric_transform(point,*[projected[k] for k in face],*[oldverts[k] for k in face])
            missing+=1;max_chart_distance=max(max_chart_distance,dist)
        original_r=math.hypot(loc.x,loc.y-100)
        slope=np.interp(u,angular,fits[:,0]);intercept=np.interp(u,angular,fits[:,1]);base=slope*z+intercept
        residual=sample(u,z)*profile['scan_relief_scale']
        radius=base+float(np.clip(residual,-profile['max_relief_m'],profile['max_relief_m']))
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
    attach_material(o,profile,atlas)
    OUT.mkdir();bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffStructure.blend'))
    result=dict(source_cycle=cycle,source_cap=9,native_cycles=config['native_visual_cycles_used'],profile=profile,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                candidate_sha256=hashlib.sha256((OUT/'CliffStructure.blend').read_bytes()).hexdigest(),removed_faces=len(selected),
                new_faces=len(faces)-len(kept),precision_welded_vertices=welded,collapsed_precision_triangles=collapsed,duplicate_precision_triangles=duplicates,original_seam_vertices=nbound,original_open_edges_preserved=True,new_nonmanifold_edges=0,
                unchanged_faces=len(kept),max_profile_change_m=max_delta,verdict='PENDING_SOURCE_VISUAL_REVIEW',
                radial_miss_chart_fallbacks=missing,max_projected_fallback_distance_m=max_chart_distance,
                lower_lods_current=False,lightmap_uv_qualified=False,runtime_collision_accepted=False,
                note='All other source objects, original boundary positions and outside triangles preserved. This revision covers the actual beach-spawn wall. Material UVs on changed faces are provisional; no native import yet.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    config.update(source_cycles_used=cycle,verdict='SOURCE'+str(cycle)+'_PENDING_REVIEW');(ROOT/'scripts/game/cliff_structure.json').write_text(json.dumps(config,indent=2)+'\n')
    return result

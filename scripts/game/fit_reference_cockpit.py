"""Blender MCP: join the exterior skin to the preserved cockpit coaming.

The cockpit, body datum and contacts are fixed. A continuous annular fairing
replaces the obsolete exterior lip ribbons, using spare space in the existing
PBR atlas. No previously used UVs are moved.
"""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib, importlib.util, json, math
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/aircraft/reference-v1'
RUN=ROOT/'gates/reference-cockpit-fit'
SOURCE=OUT/'ReferenceFloatplane-finished.blend'

def write(name,value):
    RUN.mkdir(parents=True,exist_ok=True)
    (RUN/name).write_text(json.dumps(value,indent=2)+'\n')

def part(name):
    return next(o for o in bpy.context.scene.objects if o.get('reference_part')==name)

def components(mesh):
    neighbors=defaultdict(set)
    for edge in mesh.edges:
        a,b=edge.vertices;neighbors[a].add(b);neighbors[b].add(a)
    remaining=set(range(len(mesh.vertices)));result=[]
    while remaining:
        pending=[min(remaining)];group=set(pending);remaining.difference_update(group)
        while pending:
            for i in neighbors[pending.pop()]&remaining:
                group.add(i);remaining.remove(i);pending.append(i)
        result.append(group)
    return result

def inspect():
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    hull=part('Hull');well=bpy.data.objects['Preview_CockpitWell']
    groups=components(hull.data)
    result=dict(source=str(SOURCE),dirty=bpy.data.is_dirty,
                hull_components=[dict(vertices=len(g),first=min(g),last=max(g)) for g in groups],
                well_vertices=len(well.data.vertices),well_location=list(well.location),
                parts={o['reference_part']:len(o.data.vertices) for o in bpy.context.scene.objects if 'reference_part' in o},
                images={i.name:dict(size=list(i.size),packed=bool(i.packed_file)) for i in bpy.data.images if i.name.startswith('T_Reference')})
    write('inspection.json',result)
    return result

def render(stage='after',view='close'):
    scene=bpy.context.scene;cam=scene.camera
    eye,target=(([350,-320,265],[118,0,52]) if view=='close' else ([85,0,108],[220,0,62]))
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.lens=52
    scene.render.resolution_x=1400;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
    scene.render.filepath=str(RUN/(stage+'-'+view+'.png'))
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    return dict(image=str(RUN/(stage+'-'+view+'.png')))

def xyz(obj):
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])

def fingerprint(obj):
    mesh=obj.data
    return hashlib.sha256(xyz(obj).tobytes()+str([tuple(f.vertices) for f in mesh.polygons]).encode()).hexdigest()

def angle(point):
    return math.atan2(0 if abs(point[1])<.0001 else point[1],point[0]-120)%(2*math.pi)

def join_skin(obj,outer_points,inner_points,triangles,uv_for,proxy=False):
    """Reuse the original hull boundary vertices; there is no overlay seam."""
    bm=bmesh.new();bm.from_mesh(obj.data);bm.verts.ensure_lookup_table()
    if proxy:
        leather={i for i,m in enumerate(obj.data.materials) if m.name=='Hull_Leather'}
        doomed={v for f in bm.faces if f.material_index in leather for v in f.verts}
        red=next(i for i,m in enumerate(obj.data.materials) if m.name=='Hull_Red')
    else:
        lips=[g for g in components(obj.data) if len(g)==144]
        assert len(lips)==2
        doomed={bm.verts[i] for g in lips for i in g};red=0
    assert len(doomed)==288
    bmesh.ops.delete(bm,geom=list(doomed),context='VERTS')
    inverse=obj.matrix_world.inverted()
    lookup={tuple(round(x,3) for x in obj.matrix_world@v.co):v for v in bm.verts}
    outer=[lookup[tuple(round(x,3) for x in p)] for p in outer_points]
    inner=[bm.verts.new(inverse@Vector(p)) for p in inner_points]
    verts=outer+inner;layer=bm.loops.layers.uv.active
    for tri in triangles:
        face=bm.faces.new([verts[i] for i in tri]);face.material_index=red;face.smooth=True
        for loop in face.loops:loop[layer].uv=uv_for(obj.matrix_world@loop.vert.co)
    bm.normal_update();bm.to_mesh(obj.data);bm.free();obj.data.update()

def revise():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    assert not bpy.context.scene.get('cockpit_fit_revision'),'Already fitted'
    hull=part('Hull');well=bpy.data.objects['Preview_CockpitWell'];proxy=bpy.data.objects['ReferenceBakeProxy']
    protected={o.name:fingerprint(o) for o in bpy.context.scene.objects if o.get('preview_only') or o.get('reference_part') not in [None,'Hull','Windscreen','WindscreenGlass']}
    # The preserved well has 36 twelve-sided coaming sections, after 146 shell vertices.
    coaming=xyz(well)[146:146+36*12:12];assert len(coaming)==36
    assert 190<coaming[:,0].max()<194 and 53<coaming[:,1].max()<56
    coaming=sorted(coaming.tolist(),key=angle)
    front=[p for p in coaming if abs(p[0]-max(q[0] for q in coaming))<.001]
    assert len(front)==2
    inner=[np.mean(front,axis=0).tolist()]+coaming
    mesh=hull.data;counts=Counter(tuple(sorted(e)) for f in mesh.polygons for e in zip(f.vertices,list(f.vertices)[1:]+[f.vertices[0]]))
    boundary={v for e,n in counts.items() if n==1 for v in e}
    assert len(boundary)==38
    outer=sorted(xyz(hull)[list(boundary)].tolist(),key=angle)
    assert abs(angle(outer[0]))<.00001
    points=outer+inner;na,nb=len(outer),len(inner);a=b=0;triangles=[]
    while a<na or b<nb:
        ta=angle(outer[a+1]) if a+1<na else 2*math.pi
        tb=angle(inner[b+1]) if b+1<nb else 2*math.pi
        if a<na and (b==nb or ta<=tb):
            triangles.append([a%na,(a+1)%na,na+b%nb]);a+=1
        else:
            triangles.append([a%na,na+(b+1)%nb,na+b%nb]);b+=1
    assert len(triangles)==na+nb
    # Reserve an independently measured unused atlas square, with a 16px internal margin.
    rect=json.loads((ROOT/'docs/audits/2026-09-09-cockpit-fit/free-uv-rectangle.json').read_text())
    box=rect.get('rectangle_uv',rect.get('uv',rect.get('rectangle')))
    assert box is not None,rect
    low=np.array(box[:2])+16/4096;high=np.array(box[2:])-16/4096
    # A ring unwrap gives the almost vertical side fairings real texel width;
    # planar XY projection would collapse those surfaces to less than a pixel.
    uv_points={tuple(round(x,3) for x in p):tuple((low+high)/2+(high-low)/2*radius*np.array([math.cos(angle(p)),math.sin(angle(p))]))
               for ring,radius in [(outer,1),(inner,.64)] for p in ring}
    def uv_for(p):return uv_points[tuple(round(x,3) for x in p)]
    join_skin(hull,outer,inner,triangles,uv_for)
    join_skin(proxy,outer,inner,triangles,uv_for,True)
    # Fit both windscreen end feet to the new skin, retaining the window arch height.
    tree=BVHTree.FromPolygons([Vector(p) for p in xyz(hull)],[list(f.vertices) for f in hull.data.polygons])
    old_bottom=[];delta=[]
    for j in range(25):
        t=-math.pi/2+j*math.pi/24;c=math.cos(t)
        p=Vector((192+20*c,53*math.sin(t),58+10*c));old_bottom.append(p)
        hit=tree.ray_cast(Vector((p.x,p.y,180)),Vector((0,0,-1)))[0]
        assert hit is not None,tuple(p)
        delta.append(hit.z+.55-p.z)
    frame=part('Windscreen');glass=part('WindscreenGlass')
    assert len(frame.data.vertices)==416 and len(glass.data.vertices)==48
    moves={}
    for index,v in enumerate(frame.data.vertices):
        j=index//8%25 if index<400 else 12
        key=tuple(round(x,3) for x in frame.matrix_world@v.co)
        moves[key]=delta[j];v.co.z+=delta[j]
    for v in glass.data.vertices:
        p=glass.matrix_world@v.co
        candidates=[(p-q).length for q in old_bottom]
        candidates += [(p-Vector((q.x-12*math.cos(-math.pi/2+j*math.pi/24),q.y,q.z+35*math.cos(-math.pi/2+j*math.pi/24)))).length for j,q in enumerate(old_bottom)]
        j=int(np.argmin(candidates))%25
        assert min(candidates)<.001
        v.co.z+=delta[j]
    wind_indices={v for f in proxy.data.polygons if proxy.data.materials[f.material_index].name.startswith('Windscreen_') for v in f.vertices}
    assert len(wind_indices)==416
    for i in wind_indices:
        v=proxy.data.vertices[i];key=tuple(round(x,3) for x in proxy.matrix_world@v.co)
        v.co.z+=moves[key]
    for obj in [frame,glass,proxy]:obj.data.update()
    # Bake only the added faces, with their actual smoothed hull corner normals.
    mesh=hull.data
    mesh.calc_loop_triangles();n=np.array([tuple(n.vector) for n in mesh.corner_normals])
    # BMesh reuses deleted face slots, so new faces are not necessarily last.
    face_by_points={frozenset(tuple(round(x,3) for x in hull.matrix_world@mesh.vertices[i].co) for i in f.vertices):f for f in mesh.polygons}
    bake_normals=[]
    for tri in triangles:
        keys=[tuple(round(x,3) for x in points[i]) for i in tri]
        f=face_by_points[frozenset(keys)]
        lookup={tuple(round(x,3) for x in hull.matrix_world@mesh.vertices[mesh.loops[i].vertex_index].co):tuple(n[i]) for i in f.loop_indices}
        bake_normals.extend(lookup[k] for k in keys)
    bake_mesh=bpy.data.meshes.new('CockpitFairingBake')
    bake_mesh.from_pydata([list(p) for p in points],[],triangles)
    bake_mesh.uv_layers.new(name='UVMap')
    for f in bake_mesh.polygons:
        f.use_smooth=True
        for loop in f.loop_indices:bake_mesh.uv_layers.active.data[loop].uv=uv_for(points[bake_mesh.loops[loop].vertex_index])
    bake_mesh.normals_split_custom_set(bake_normals)
    obj=bpy.data.objects.new('CockpitFairingBake',bake_mesh);bpy.context.scene.collection.objects.link(obj)
    spec=importlib.util.spec_from_file_location('_fit_finish',ROOT/'scripts/game/finish_reference_aircraft.py');finish=importlib.util.module_from_spec(spec);spec.loader.exec_module(finish)
    mat=bpy.data.materials.new('CockpitFairingPaint');g=finish.graph(mat,'Hull','Red');bake_mesh.materials.append(mat)
    scene=bpy.context.scene;hidden={o.name:o.hide_render for o in scene.objects}
    bpy.ops.object.select_all(action='DESELECT')
    for o in scene.objects:o.hide_render=o!=obj
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=4
    scene.render.threads_mode='FIXED';scene.render.threads=12
    scene.render.bake.margin=12;scene.render.bake.use_clear=False;scene.render.bake.use_selected_to_active=False
    texture_reports=[]
    for kind in ['Base','ORM','Normal']:
        img=bpy.data.images['T_Reference_'+kind]
        before=np.array(img.pixels[:],dtype=np.float32).reshape(4096,4096,4)
        # Existing packed bytes otherwise survive save/reopen despite dirty pixels.
        if img.packed_file:img.unpack(method='REMOVE')
        img.filepath_raw=str(OUT/('T_Reference_'+kind+'.png'))
        img.pixels.foreach_set(before.ravel());img.update()
        g['target'].image=img;mat.node_tree.nodes.active=g['target'];links=mat.node_tree.links
        if kind=='Normal':links.new(g['bs'].outputs[0],g['out'].inputs[0])
        else:
            value=g[kind]
            if isinstance(value,tuple):g['emit'].inputs['Color'].default_value=value
            else:links.new(value,g['emit'].inputs['Color'])
            links.new(g['emit'].outputs[0],g['out'].inputs[0])
        bpy.ops.object.bake(type='NORMAL' if kind=='Normal' else 'EMIT')
        after=np.array(img.pixels[:],dtype=np.float32).reshape(4096,4096,4)
        changed=np.any(before!=after,axis=2);ys,xs=np.where(changed)
        assert len(xs)>0
        assert xs.min()>=round(box[0]*4096) and xs.max()<round(box[2]*4096)
        assert ys.min()>=round(box[1]*4096) and ys.max()<round(box[3]*4096)
        img.filepath_raw=str(OUT/('T_Reference_'+kind+'.png'));img.file_format='PNG';img.save();img.pack();img.filepath='//T_Reference_'+kind+'.png'
        texture_reports.append(dict(kind=kind,changed_pixels=len(xs),bounds_pixels=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],previously_used_pixels_exact=True))
    for name,hide in hidden.items():bpy.data.objects[name].hide_render=hide
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(bake_mesh);bpy.data.materials.remove(mat)
    assert protected=={name:fingerprint(bpy.data.objects[name]) for name in protected}
    bpy.context.scene['cockpit_fit_revision']=1
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
    report=dict(result='SOURCE_FITTED',outer_boundary_vertices=na,coaming_boundary_vertices=nb,added_triangles=len(triangles),removed_lip_vertices=288,
                coaming_ring_body_cm=inner,outer_ring_body_cm=outer,join_triangles=triangles,uv_rectangle=box,textures=texture_reports,
                windscreen_base_adjustments_cm=delta,protected_objects=protected,physics_changed=False)
    write('fit.json',report)
    (OUT/'cockpit-fit.json').write_text(json.dumps(report,indent=2)+'\n')
    return dict(result=report['result'],added_triangles=len(triangles),textures=texture_reports)

def update_contact_source():
    """Carry only the fitted render surfaces into the frozen contact source."""
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    rows={}
    for obj in [part(p) for p in ['Hull','Windscreen','WindscreenGlass']]+[bpy.data.objects['ReferenceBakeProxy']]:
        m=obj.data
        rows[obj.name]=dict(vertices=[tuple(v.co) for v in m.vertices],faces=[tuple(f.vertices) for f in m.polygons],
                            uv=[tuple(u.uv) for u in m.uv_layers.active.data] if m.uv_layers else None,normals=[tuple(n.vector) for n in m.corner_normals],
                            materials=[m.name for m in m.materials],indices=[f.material_index for f in m.polygons],smooth=[f.use_smooth for f in m.polygons])
    contact=OUT/'ReferenceFloatplane-contact.blend'
    bpy.ops.wm.open_mainfile(filepath=str(contact),use_scripts=False,load_ui=False)
    protected={o.name:fingerprint(o) for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in rows}
    for name,row in rows.items():
        obj=bpy.data.objects[name];m=bpy.data.meshes.new(name+'_Fitted');m.from_pydata(row['vertices'],[],row['faces'])
        for mat in row['materials']:m.materials.append(bpy.data.materials[mat])
        if row['uv'] is not None:m.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(row['uv']).ravel())
        for f,index,smooth in zip(m.polygons,row['indices'],row['smooth']):f.material_index=index;f.use_smooth=smooth
        m.normals_split_custom_set(row['normals']);obj.data=m
    for kind in ['Base','ORM','Normal']:
        img=bpy.data.images['T_Reference_'+kind]
        if img.packed_file:img.unpack(method='REMOVE')
        img.filepath=str(OUT/('T_Reference_'+kind+'.png'));img.reload();img.pack();img.filepath='//T_Reference_'+kind+'.png'
    assert protected=={name:fingerprint(bpy.data.objects[name]) for name in protected}
    bpy.context.scene['cockpit_fit_revision']=1
    bpy.ops.wm.save_as_mainfile(filepath=str(contact))
    bpy.ops.wm.open_mainfile(filepath=str(contact),use_scripts=False,load_ui=False)
    assert protected=={name:fingerprint(bpy.data.objects[name]) for name in protected}
    write('contact-preservation.json',dict(result='PASS',protected_objects=protected,changed_visual_objects=list(rows),contacts_rebuilt=False))
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    return dict(result='PASS',protected_objects=len(protected),changed_visual_objects=list(rows),dirty=bpy.data.is_dirty)

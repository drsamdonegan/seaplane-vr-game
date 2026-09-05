"""Bounded visual-only cockpit authoring. All Blender work enters through official MCP."""
from pathlib import Path
import hashlib, importlib.util, json, math
import bpy
import numpy as np
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHANGED = ('Stick', 'Throttle', 'Panel', 'CockpitWell', 'Seat')
HELPER = ROOT/'scripts/aircraft/l1_cockpit.py'
spec = importlib.util.spec_from_file_location('cockpit_primitives', HELPER)
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, value): Path(path).write_text(json.dumps(value, indent=2)+'\n')
def config(): return json.loads((HERE/'visual.json').read_text())
def cycle(c): return HERE/('cycle-'+str(c['cycle']))

def mesh_arrays(obj):
    m=obj.data; m.calc_loop_triangles()
    return {'vertices_cm':np.array([list(v.co) for v in m.vertices],dtype=np.float64),
        'triangles':np.array([list(t.vertices) for t in m.loop_triangles],dtype=np.int32),
        'polygon_vertices':np.array([i for p in m.polygons for i in p.vertices],dtype=np.int32),
        'polygon_sizes':np.array([len(p.vertices) for p in m.polygons],dtype=np.int32),
        'material_indices':np.array([p.material_index for p in m.polygons],dtype=np.int32),
        'smooth':np.array([p.use_smooth for p in m.polygons],dtype=np.uint8),
        'corner_normals':np.array([list(n.vector) for n in m.corner_normals],dtype=np.float64)}

def digest_arrays(arrays):
    return {k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in arrays.items()}

def snapshot():
    result={}
    for obj in bpy.data.objects:
        row={'type':obj.type,'parent':obj.parent.name if obj.parent else None,
            'matrix': [list(r) for r in obj.matrix_world],
            'properties':{k:obj[k] for k in obj.keys() if isinstance(obj[k], (str,int,float,bool))}}
        if obj.type=='MESH':
            row['mesh']=digest_arrays(mesh_arrays(obj)); row['materials']=[m.name if m else None for m in obj.data.materials]
        result[obj.name]=row
    return result

def compare(before, after):
    assert set(before)==set(after), 'Object identity inventory changed'
    changed=[]
    for name,row in before.items():
        current=after[name]
        for key in ('type','parent','matrix','properties'):
            assert current[key]==row[key], (name,key,'changed')
        if name not in CHANGED:
            assert current==row, ('Unselected object changed',name)
        elif current.get('mesh')!=row.get('mesh') or current.get('materials')!=row.get('materials'):
            changed.append(name)
    assert set(changed)==set(CHANGED)
    return {'objects':len(before),'identical_unselected_objects':len(before)-len(CHANGED),
            'changed_render_meshes':sorted(changed),'all_object_transforms_properties_preserved':True}

def materials(c):
    result={}
    for key,p in c['materials'].items():
        m=bpy.data.materials.new('M_Cockpit_'+key);m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*p['color'],1)
        bs.inputs['Roughness'].default_value=p['roughness'];bs.inputs['Metallic'].default_value=p['metallic']
        m.diffuse_color=(*p['color'],1);m.roughness=p['roughness'];m.metallic=p['metallic']
        if p['noise_scale']:
            # Generated coordinates remain stable if the separate CPU review is scaled to metres.
            n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=p['noise_scale'];n.inputs['Detail'].default_value=2
            t=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(t.outputs['Generated'],n.inputs['Vector'])
            bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=p['bump_m']
            m.node_tree.links.new(n.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
            r=m.node_tree.nodes.new('ShaderNodeMapRange');r.inputs['From Min'].default_value=0;r.inputs['From Max'].default_value=1
            r.inputs['To Min'].default_value=p['roughness']-p['rough_variation']/2;r.inputs['To Max'].default_value=p['roughness']+p['rough_variation']/2
            m.node_tree.links.new(n.outputs['Fac'],r.inputs['Value']);m.node_tree.links.new(r.outputs['Result'],bs.inputs['Roughness'])
        result[key]=m
    return result

def new_record(name, slots, retain=False, remap=None):
    obj=bpy.data.objects[name]
    r={'origin_m':[x*.01 for x in obj.matrix_world.translation], 'vertices':[], 'faces':[], 'material_indices':[], 'smooth_faces':[], 'materials':slots}
    if retain:
        r['vertices']=[list(v.co*.01) for v in obj.data.vertices]
        r['faces']=[list(p.vertices) for p in obj.data.polygons]
        r['material_indices']=[slots.index(remap[obj.data.materials[p.material_index].name]) for p in obj.data.polygons]
        r['smooth_faces']=[p.use_smooth for p in obj.data.polygons]
    return r

def append(r, primitive, material, transform=lambda p:p, smooth=True):
    start=len(r['faces'])
    H._append(r,primitive,r['materials'].index(material),transform,smooth)
    # Flat broad cap polygons must not interpolate bevel normals across their triangulation.
    for i,face in enumerate(primitive[1]):
        if len(face)>4:r['smooth_faces'][start+i]=False
def at(centre): return lambda p:[centre[i]+p[i] for i in range(3)]

def tube(points, radii, sides=12):
    pts=[Vector(p) for p in points];vertices=[]
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        helper=Vector((0,1,0)) if abs(tangent.y)<.9 else Vector((1,0,0))
        u=tangent.cross(helper).normalized();v=tangent.cross(u).normalized()
        for j in range(sides):
            angle=2*math.pi*j/sides;vertices.append(list(p+radii[i]*(math.cos(angle)*u+math.sin(angle)*v)))
    faces=[[i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j] for i in range(len(pts)-1) for j in range(sides)]
    faces += [list(reversed(range(sides))),list(range((len(pts)-1)*sides,len(pts)*sides))]
    return vertices,faces

def font_text(r, label, height, centre, transform, font, material='Markings'):
    curve=bpy.data.curves.new('TemporaryDialTypography','FONT');curve.body=label;curve.font=font
    curve.size=height;curve.align_x='CENTER';curve.align_y='CENTER';curve.resolution_u=config()['font_resolution']
    curve.fill_mode='BOTH';curve.extrude=0
    obj=bpy.data.objects.new('TemporaryDialTypography',curve);bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target='MESH');data=obj.data;offset=len(r['vertices'])
    for v in data.vertices:
        p=transform([centre[i]+v.co[i] for i in range(3)])
        r['vertices'].append([p[i]-r['origin_m'][i] for i in range(3)])
    r['faces'].extend([[offset+i for i in p.vertices] for p in data.polygons])
    r['material_indices'].extend([r['materials'].index(material)]*len(data.polygons));r['smooth_faces'].extend([False]*len(data.polygons))
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(data)

def build_panel(c,font):
    p=c['panel'];r=new_record('Panel',['PanelPaint','Steel','Dial','Markings','Red'])
    a=math.radians(p['tilt_deg']);centre=p['centre_m']
    def transform(v):
        # Screen-right is source -Y: right-handed face basis, never mirrored typography.
        return [centre[0]+math.sin(a)*v[1]-math.cos(a)*v[2],centre[1]-v[0],centre[2]+math.cos(a)*v[1]+math.sin(a)*v[2]]
    def place(primitive,location,material,smooth=True,angle=0):
        co=math.cos(angle);si=math.sin(angle)
        append(r,primitive,material,lambda v:transform((location[0]+v[0]*co-v[1]*si,location[1]+v[0]*si+v[1]*co,location[2]+v[2])),smooth)
    def line(start,end,z,width,material='Markings',depth=.0002):
        dx=end[0]-start[0];dy=end[1]-start[1]
        place(H._cuboid(math.hypot(dx,dy),width,depth),((start[0]+end[0])/2,(start[1]+end[1])/2,z),material,False,math.atan2(dy,dx))
    def text(label,x,y,z,height):font_text(r,label,height,(x,y,z),transform,font)
    def screw(x,y,z,radius=.0033):
        place(H._cylinder(radius,.0014,12),(x,y,z),'Steel')
        line((x-radius*.65,y),(x+radius*.65,y),z+.00075,.0005,'Dial',.00008)
    append(r,H._box(p['size_m'],p['bevel_m'],c['bevel']),'PanelPaint',transform)
    for x in (-.300,.300):
        for y in (-.125,.125):screw(x,y,.0137)
    for g in p['gauges']:
        x,y=g['centre_uv_m'];rad=g['radius_m'];n=p['gauge_segments']
        place(H._lathe([(rad*.88,.013),(rad,.013),(rad*1.03,.018),(rad*1.03,.026),(rad*.98,.031),(rad*.87,.031)],n),(x,y,0),'Dial')
        place(H._lathe([(rad*.845,.025),(rad*.89,.025),(rad*.91,.028),(rad*.90,.031),(rad*.85,.031)],n),(x,y,0),'Steel')
        place(H._cylinder(rad*.856,.003,n),(x,y,.025),'Dial')
        for sy in (-1,1):
            for sx in (-1,1):screw(x+sx*rad*.86,y+sy*rad*.86,.022,.0026)
        count=(len(g['numbers'])-1)*5+1
        for i in range(count):
            angle=math.radians(225-270*i/(count-1));co=math.cos(angle);si=math.sin(angle)
            inner=rad*(.665 if i%5==0 else .72);outer=rad*.79
            line((x+inner*co,y+inner*si),(x+outer*co,y+outer*si),.0268,.0010 if i%5==0 else .00045)
        for i,label in enumerate(g['numbers']):
            angle=math.radians(225-270*i/(len(g['numbers'])-1))
            text(label,x+rad*.535*math.cos(angle),y+rad*.535*math.sin(angle),.0270,.0070 if len(label)<3 else .0062)
        text(g['label'],x,y-rad*.19,.0271,.0070)
        text(g['units'],x,y-rad*.39,.0271,.0050)
        angle=math.radians(g['needle_deg']);co=math.cos(angle);si=math.sin(angle)
        line((x-rad*.14*co,y-rad*.14*si),(x+rad*.65*co,y+rad*.65*si),.0291,.0016,'Red',.0006)
        place(H._cylinder(.0035,.0015,16),(x,y,.030),'Steel')
    for x,label in p['switches']:
        y=-.105;place(H._cylinder(.009,.003,16),(x,y,.015),'Steel')
        # The static toggle points up toward the printed ON mark; it is visual detail only.
        append(r,tube([transform((x,y,.017)),transform((x,y+.009,.034))],[.0025,.003],8),'Steel')
        place(H._cylinder(.004,.003,12),(x,y+.01,.035),'Dial')
        text(label,x,y+.025,.0132,.006)
        text('ON',x+.018,y+.005,.0132,.0044)
    text('S.21  /  FLIGHT INSTRUMENTS',0,-.133,.0133,.0047)
    # Two visible lower-panel stays reach the retained side pads; static render detail.
    for side in (-1,1):
        append(r,tube([(1.538,side*.28,.743),(1.557,side*.475,.558)],[.010,.010],12),'Steel')
        append(r,H._box((.065,.009,.055),.003,c['bevel']),'Steel',at((1.557,side*.475,.558)))
    return r

def build_stick(c):
    p=c['stick'];r=new_record('Stick',['Steel','GripRubber','Red'])
    append(r,tube(p['stem_m'],[p['stem_radius_m']]*len(p['stem_m']),16),'Steel')
    # Flexible closed rubber gaiter protects the pivot without moving SOCKET_Stick.
    boot=[(radius,z) for z,radius in ((.298,.027),(.303,.033),(.309,.025),(.315,.031),(.321,.024),(.327,.028),(.334,.021),(.34,.019))]
    boot += [(.012,.34),(.012,.298)]
    append(r,H._lathe(boot,24),'GripRubber',at((1.30,0,0)))
    rings=p['ergonomic_profile'];vertices=[];sides=24
    for z,rx,ry,xoffset in rings:
        for j in range(sides):
            a=2*math.pi*j/sides;vertices.append((1.30+xoffset+rx*math.cos(a),ry*math.sin(a),z))
    faces=[[i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j] for i in range(len(rings)-1) for j in range(sides)]
    faces += [list(reversed(range(sides))),list(range((len(rings)-1)*sides,len(rings)*sides))]
    append(r,(vertices,faces),'GripRubber')
    # Modest finger ridges on the forward face and a distinct top button.
    for z in (.704,.720,.736):
        append(r,H._box((.006,.031,.004),.0015,c['bevel']),'GripRubber',at((1.32,0,z)))
    append(r,H._cylinder(.006,.0025,16),'Red',at((1.301,-.003,.778)))
    return r

def build_throttle(c):
    p=c['throttle'];r=new_record('Throttle',['Steel','GripRubber'])
    x,y,z=p['grip_centre_m']
    append(r,tube([(x+.025,y,.437),(x+.014,y,.488),(x,y,z-.012)],[.007,.006,.006],12),'Steel')
    append(r,H._box(p['grip_size_m'],.013,c['bevel']),'GripRubber',at(p['grip_centre_m']))
    for xx in (x-.023,x+.023):append(r,H._cylinder(.004,.0015,12),'Steel',at((xx,y,z+.023)))
    return r

def build_well(c,font):
    remap={'M_S21_Metal':'InteriorPaint','M_S21_Wood':'Leather','M_S21_Paint':'InteriorPaint','M_S21_Glass':'InteriorPaint'}
    r=new_record('CockpitWell',['InteriorPaint','Leather','Steel','Dial','Markings'],True,remap)
    p=c['throttle'];x,y,z=p['track_centre_m']
    append(r,H._box(p['track_size_m'],.005,c['bevel']),'Steel',at((x,y,z)))
    append(r,H._box((.183,.025,.002),.0008,c['bevel']),'Dial',at((x,y,z+.0065)))
    for xx in (x-.100,x+.100):
        for yy in (y-.023,y+.023):append(r,H._cylinder(.003,.001,12),'Steel',at((xx,yy,z+.007)))
    # Track lettering lies on +Z and reads toward the seated pilot looking forward.
    transform=lambda p:(x-p[1],y-p[0],z+.0073+p[2])
    font_text(r,'IDLE',.005,(0,.083,0),transform,font)
    font_text(r,'FULL',.005,(0,-.083,0),transform,font)
    # The frozen stick pivot is above the retained lining floor. A static pedestal
    # connects the visual gaiter to that floor; it is not a new physics/hinge object.
    append(r,H._box((.093,.092,.180),.013,c['bevel']),'InteriorPaint',at((1.30,0,.202)))
    append(r,H._box((.120,.115,.009),.003,c['bevel']),'Steel',at((1.30,0,.117)))
    for sx in (-1,1):
        for sy in (-1,1):append(r,H._cylinder(.003,.001,12),'Steel',at((1.30+sx*.046,sy*.043,.122)))
    # Left throttle track support legs meet the inner side-pad region.
    for xx in (1.125,1.275):
        append(r,tube([(xx,.477,.422),(xx,.490,.350)],[.006,.006],10),'Steel')
    # Floor-mounted traction plates give the forward footwell a defined scale.
    for side in (-1,1):
        centre=(1.44,side*.23,.117)
        append(r,H._box((.52,.25,.008),.003,c['bevel']),'Dial',at(centre))
        for i in range(10):
            append(r,H._box((.011,.223,.005),.002,c['bevel']),'Dial',at((1.215+i*.049,side*.23,.123)))
        for sx in (-1,1):
            for sy in (-1,1):append(r,H._cylinder(.003,.001,12),'Steel',at((centre[0]+sx*.237,centre[1]+sy*.105,.122)))
    # Bind stitches to the retained coaming's actual saved upper ring vertices.
    # This rim slopes with the hull; a constant invented Z produces floating details.
    path=[Vector(r['vertices'][146+i*12+3])+Vector(r['origin_m']) for i in range(36)]
    for a,b in zip(path,path[1:]+path[:1]):
        count=max(1,int((b-a).length/.025));direction=(b-a).normalized()
        for i in range(count):
            centre=a+(b-a)*(i+.5)/count+Vector((0,0,.00025))
            append(r,tube([centre-direction*.0015,centre+direction*.0015],[.0005,.0005],5),'Markings')
    return r

def build_seat(c):
    remap={'M_S21_Metal':'Steel','M_S21_Wood':'Leather','M_S21_Paint':'Leather','M_S21_Glass':'Leather'}
    r=new_record('Seat',['Leather','Steel','Markings'],True,remap)
    # Narrow upholstery seams stay on the retained cushion and reclined backrest.
    for y in (-.18,.18):append(r,tube([(.72,y,.3003),(1.08,y,.3003)],[.0012,.0012],6),'Leather')
    a=math.radians(10)
    def back(p):return (.69+math.cos(a)*p[0]-math.sin(a)*p[2],p[1],.525+math.sin(a)*p[0]+math.cos(a)*p[2])
    for y in (-.165,.165):append(r,tube([back((.0378,y,-.17)),back((.0378,y,.17))],[.0012,.0012],6),'Leather')
    return r

def install(r,mats):
    obj=bpy.data.objects[[n for n in CHANGED if [x*.01 for x in bpy.data.objects[n].matrix_world.translation]==r['origin_m']][0]]
    mesh=bpy.data.meshes.new(obj.name+'_CloseVisual');mesh.from_pydata([[v*100 for v in p] for p in r['vertices']],[],r['faces']);mesh.update()
    for name in r['materials']:mesh.materials.append(mats[name])
    for i,p in enumerate(mesh.polygons):p.material_index=r['material_indices'][i];p.use_smooth=r['smooth_faces'][i]
    assert not mesh.validate(clean_customdata=False), 'Invalid generated geometry'
    obj.data=mesh

def metrics():
    result={};all_bounds=[];total=0
    for obj in bpy.data.objects:
        if obj.type!='MESH' or obj.name.startswith(('UCX_','SM_S21_CockpitTraversal')):continue
        arrays=mesh_arrays(obj);points=np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices]);all_bounds.extend(points.tolist());total+=len(arrays['triangles'])
        if obj.name in CHANGED:
            used=sorted(set(int(p.material_index) for p in obj.data.polygons))
            result[obj.name]={'vertices':len(obj.data.vertices),'triangles':len(arrays['triangles']),
                'source_origin_cm':list(obj.matrix_world.translation),'bounds_source_cm':[points.min(axis=0).tolist(),points.max(axis=0).tolist()],
                'material_slots':[m.name for m in obj.data.materials], 'used_material_sections':len(used),'used_material_indices':used}
    bounds=np.array(all_bounds)
    return {'parts':result,'total_render_triangles':total,'full_aircraft_bounds_source_cm':[bounds.min(axis=0).tolist(),bounds.max(axis=0).tolist()]}

def build():
    c=config();out=cycle(c);out.mkdir(exist_ok=False);source=(HERE/c['source_blend']).resolve()
    assert sha(source)==c['source_blend_sha256'],'Frozen boarding bytes changed'
    bpy.ops.wm.open_mainfile(filepath=str(source));before=snapshot();old_metrics=metrics()
    write(out/'before.json',before);mats=materials(c);font=bpy.data.fonts.load(c['font'])
    for r in (build_panel(c,font),build_stick(c),build_throttle(c),build_well(c,font),build_seat(c)):install(r,mats)
    bpy.context.view_layer.update();conservation=compare(before,snapshot());m=metrics()
    assert np.allclose(m['full_aircraft_bounds_source_cm'],old_metrics['full_aircraft_bounds_source_cm'],atol=.0001,rtol=0),'Aircraft flight envelope changed'
    blend=out/'S21_CloseCockpit.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend));bpy.ops.wm.open_mainfile(filepath=str(blend))
    conservation=compare(before,snapshot());arrays=out/'persisted';arrays.mkdir()
    for name in CHANGED:np.savez_compressed(arrays/(name+'.npz'),**mesh_arrays(bpy.data.objects[name]))
    m=metrics();write(out/'after.json',snapshot())
    report={'schema':1,'status':'SAVED_REOPENED_VISUAL_CANDIDATE','acceptance_eligible':False,'blend':blend.name,'blend_sha256':sha(blend),
        'source_blend':str(source),'source_blend_sha256':sha(source),'source_hashes':{'author_cockpit.py':sha(__file__),'visual.json':sha(HERE/'visual.json'),'l1_cockpit.py':sha(HELPER),'font':sha(c['font'])},
        'preservation':conservation,'metrics':m,'lods':'One close-detail source LOD; no lower-LOD runtime acceptance',
        'source_axis':'X forward, Y left, Z up; cm; existing object pivots retained',
        'limits':['Visual-only static gauges, decorative switches, and throttle track','No changes to query or simulated collision; panel/seat/control physical obstructions remain excluded','No input, live instruments, hand tracking, Unreal or headset proof','Procedural Blender material graphs require deliberate Unreal material recreation; FBX does not translate the full graph']}
    write(out/'candidate.json',report);assert sha(source)==c['source_blend_sha256'];return report

def render(view):
    c=config();out=cycle(c);p=json.loads((out/'candidate.json').read_text());blend=out/p['blend'];assert sha(blend)==p['blend_sha256']
    image=out/('preview-'+view+'.png');review=out/('Review_'+view+'.blend');assert not image.exists() and not review.exists()
    bpy.ops.wm.open_mainfile(filepath=str(blend));scene=bpy.context.scene
    for obj in scene.objects:
        if obj.type=='MESH':obj.hide_render=obj.name.startswith(('UCX_','SM_S21_CockpitTraversal')) or obj.name=='PropDisc'
    bpy.data.objects['S21_Root'].scale*=.01;scene.unit_settings.scale_length=1
    preview=c['preview'];world=bpy.data.worlds.new('CloseCockpitStudio');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs['Strength'].default_value=preview['world_strength'];scene.world=world
    for name,position,energy,size in preview['lights']:
        light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.shape='DISK';light.size=size
        obj=bpy.data.objects.new(name,light);scene.collection.objects.link(obj);obj.location=position;obj.rotation_euler=(Vector((1.2,0,.55))-obj.location).to_track_quat('-Z','Y').to_euler()
    v=preview['views'][view];camera=bpy.data.cameras.new('ReviewCamera');obj=bpy.data.objects.new('ReviewCamera',camera);scene.collection.objects.link(obj)
    obj.location=v['position_m'];obj.rotation_euler=(Vector(v['target_m'])-obj.location).to_track_quat('-Z','Y').to_euler();camera.lens=v['lens_mm'];camera.clip_start=.001;camera.clip_end=200;scene.camera=obj
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=preview['samples'];scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=preview['threads']
    scene.render.resolution_x,scene.render.resolution_y=preview['resolution'];scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.render.filepath=str(image)
    bpy.ops.wm.save_as_mainfile(filepath=str(review));bpy.ops.wm.open_mainfile(filepath=str(review));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend));assert sha(blend)==p['blend_sha256']
    report={'source_blend_sha256':sha(blend),'image':image.name,'image_sha256':sha(image),'review_blend':review.name,'review_blend_sha256':sha(review),'view':v,'lighting':preview['lights'],'renderer':'Cycles CPU','samples':preview['samples'],'threads':preview['threads']}
    write(out/('preview-'+view+'.json'),report);return report

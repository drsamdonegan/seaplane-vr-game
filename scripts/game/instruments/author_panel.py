"""Deterministic visual derivative; execute only through the official Blender MCP.

No missing historical primitive helper is required. All dimensions below are cm.
The saved source retains all non-Panel objects, transforms and meshes unchanged.
"""
import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(obj):
    payload = {"type": obj.type, "matrix": [list(r) for r in obj.matrix_world],
               "parent": obj.parent.name if obj.parent else None}
    if obj.type == 'MESH':
        payload.update(vertices=[list(v.co) for v in obj.data.vertices],
                       faces=[list(f.vertices) for f in obj.data.polygons],
                       roles=[m.name if m else None for m in obj.data.materials],
                       slots=[f.material_index for f in obj.data.polygons])
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


class Mesh:
    def __init__(self, name, materials):
        self.name, self.materials = name, materials
        self.vertices, self.faces, self.roles = [], [], []

    def append(self, vertices, faces, role):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(offset + i for i in face) for face in faces)
        self.roles.extend([self.materials.index(role)] * len(faces))

    def box(self, centre, size, role):
        x, y, z = centre
        a, b, c = [v * .5 for v in size]
        self.append([(x+sx*a, y+sy*b, z+sz*c) for sx,sy,sz in
            [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], role)

    def cylinder(self, centre, radius, depth, role, segments=48):
        x,y,z = centre
        verts = [(x+radius*math.cos(i*math.tau/segments), y+radius*math.sin(i*math.tau/segments), z+h*depth/2)
                 for h in (-1,1) for i in range(segments)]
        faces = [tuple(reversed(range(segments))), tuple(range(segments,2*segments))]
        faces += [(i,(i+1)%segments,(i+1)%segments+segments,i+segments) for i in range(segments)]
        self.append(verts, faces, role)

    def line(self, start, end, width, depth, role):
        a,b = Vector(start),Vector(end)
        side = Vector((-(b-a).y,(b-a).x,0)).normalized()*width/2
        normal = Vector((0,0,depth/2))
        self.append([list(v) for v in (a-side-normal,b-side-normal,b+side-normal,a+side-normal,
                    a-side+normal,b-side+normal,b+side+normal,a+side+normal)],
                    [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], role)

    def text(self, text, centre, height, role, font):
        curve = bpy.data.curves.new('_instrument_text', 'FONT')
        curve.body,curve.font,curve.align_x,curve.align_y = text,font,'CENTER','CENTER'
        curve.size,curve.resolution_u,curve.extrude = height,3,.008
        obj = bpy.data.objects.new('_instrument_text',curve)
        bpy.context.scene.collection.objects.link(obj)
        deps = bpy.context.evaluated_depsgraph_get()
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        self.append([list(v.co+Vector(centre)) for v in mesh.vertices],
                    [list(f.vertices) for f in mesh.polygons],role)
        evaluated.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(curve)

    def object(self, basis, origin):
        mesh = bpy.data.meshes.new(self.name+'_Geometry')
        mesh.from_pydata([list(basis @ Vector(v)) for v in self.vertices],[],self.faces)
        for role in self.materials: mesh.materials.append(bpy.data.materials[role])
        for face,role in zip(mesh.polygons,self.roles): face.material_index=role
        mesh.update()
        obj=bpy.data.objects.new(self.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.location=origin
        return obj


def main(output_relative='artifacts/aircraft/instruments-v1/cycle-1'):
    cfg_path=HERE/'panel.json'
    cfg=json.loads(cfg_path.read_text())
    source=ROOT/cfg['source']
    out=(ROOT/output_relative).absolute()
    assert out.is_relative_to(ROOT/'artifacts/aircraft/instruments-v1')
    assert not out.exists(), 'Keep previous authoring cycles'
    assert sha(source)==cfg['source_sha256']
    assert not bpy.data.is_dirty, 'Save or discard unrelated Blender work first'
    bpy.ops.wm.open_mainfile(filepath=str(source))
    before={o.name:fingerprint(o) for o in bpy.data.objects if o.name!='Panel'}
    panel=bpy.data.objects['Panel']
    assert len(before)==78 and list(panel.location)==[160,0,85]
    origin=panel.matrix_world.translation.copy()
    materials=[m.name for m in panel.data.materials]
    assert materials==['M_Cockpit_'+n for n in ('PanelPaint','Steel','Dial','Markings','Red')]
    paint,steel,dial,white,red=materials
    font_path=Path('C:/Windows/Fonts/arial.ttf')
    font=bpy.data.fonts.load(str(font_path),check_existing=True)
    a=math.radians(cfg['panel_tilt_deg'])
    # Face X=screen right=-source Y; face Y=up; face Z=towards pilot.
    basis=Matrix(((0,math.sin(a),-math.cos(a)),(-1,0,0),(0,math.cos(a),math.sin(a))))
    body=Mesh('Panel',materials)
    body.box((0,0,0),cfg['panel_size_cm'],paint)
    for x in (-30,30):
        for y in (-12.5,12.5):
            body.cylinder((x,y,1.29),.32,.12,steel,16)
            body.line((x-.17,y,1.36),(x+.17,y,1.36),.045,.025,dial)
    radius=cfg['gauge_radius_cm']
    gauges=cfg['gauges']+[dict(cfg['unavailable_gauge'], name='RPM')]
    for g in gauges:
        x,y=g['centre_cm']
        body.cylinder((x,y,1.9),radius,1.0,steel)
        body.cylinder((x,y,2.48),radius*.925,.24,paint)
        body.cylinder((x,y,2.64),radius*.865,.16,dial)
        body.text(g['label'],(x,y+1.8,2.78),.55,white,font)
        if g['name']=='RPM':
            body.text('INOP',(x,y-.3,2.79),1.15,red,font)
            body.text('NO SENSOR',(x,y-2.0,2.79),.46,white,font)
            continue
        body.text(g['units'],(x,y-1.85,2.78),.43,white,font)
        circular=g['name']=='Heading'
        intervals=len(g['numbers']) if circular else len(g['numbers'])-1
        count=intervals*5+(0 if circular else 1)
        for i in range(count):
            theta=math.radians(g['start_deg']+(g['end_deg']-g['start_deg'])*i/(intervals*5))
            c,s=math.cos(theta),math.sin(theta)
            r0=radius*(.70 if i%5==0 else .755)
            body.line((x+r0*c,y+r0*s,2.78),(x+radius*.81*c,y+radius*.81*s,2.78),
                      .085 if i%5==0 else .038,.035,white)
            if i%5==0:
                body.text(g['numbers'][i//5],(x+radius*.565*c,y+radius*.565*s,2.8),.60,white,font)
        body.cylinder((x,y,3.10),.34,.20,steel,24)
    body.text('S21  /  FLIGHT INSTRUMENTS',(0,13.35,1.31),.52,white,font)
    body.text('SEA DATUM 0 M   /   RPM AND SWITCHES INOPERATIVE',(0,-13.4,1.31),.43,white,font)
    # Preserve the existing panel stays verbatim from the old mesh: their world
    # vertices sit behind the tilted face. Recreate neither attachments nor anchors.
    old_mesh=panel.data
    old_mesh.calc_loop_triangles()
    inverse=basis.inverted()
    stay_faces=[p for p in old_mesh.polygons if p.material_index==1 and
                all((inverse@old_mesh.vertices[i].co).z < -1.3 for i in p.vertices)]
    for p in stay_faces:
        body.append([list(inverse@old_mesh.vertices[i].co) for i in p.vertices],
                    [list(range(len(p.vertices)))],steel)
    bpy.data.objects.remove(panel,do_unlink=True)
    replacement=body.object(basis,origin)
    parts={'Panel':replacement}
    for g in cfg['gauges']:
        x,y=g['centre_cm']
        needle=Mesh('Needle_'+g['name'],[red])
        needle.line((-.6,0,0),(radius*.70,0,0),.12,.07,red)
        centre=basis@Vector((x,y,cfg['needle_depth_cm']))
        parts[needle.name]=needle.object(basis,origin+centre)
    flag=Mesh('InstrumentDataFlag',[dial,red])
    flag.box((0,0,0),(12.8,1.8,.10),dial)
    flag.text('DATA INOP',(0,0,.08),.80,red,font)
    parts[flag.name]=flag.object(basis,origin+basis@Vector((0,0,3.30)))
    after={o.name:fingerprint(o) for o in bpy.data.objects if o.name in before}
    assert before==after, 'Non-Panel source object changed'
    assert len(bpy.data.objects)==85
    out.mkdir(parents=True)
    blend=out/'S21_Instruments.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    rows={name:{'origin_source_cm':list(obj.location),
                'panel_relative_unreal_cm':[(obj.location-origin).x,-(obj.location-origin).y,(obj.location-origin).z],
                'vertices':len(obj.data.vertices),'polygons':len(obj.data.polygons)} for name,obj in parts.items()}
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    assert {name:fingerprint(bpy.data.objects[name]) for name in before}==before
    report={'status':'SAVED_REOPENED_SOURCE_DERIVATIVE','acceptance_eligible':False,
            'blend':str(blend.relative_to(ROOT)), 'blend_sha256':sha(blend),
            'source_sha256':sha(source),'config_sha256':sha(cfg_path),'author_sha256':sha(__file__),
            'font_name':'Arial','font_sha256':sha(font_path),'font_binary_redistributed':False,
            'preserved_objects':before,'preserved_stay_polygons':len(stay_faces),
            'parts':rows,'limits':['Not imported or animated in Unreal yet','Seated/stereo readability unverified']}
    (out/'candidate.json').write_text(json.dumps(report,indent=2)+'\n')
    return {k:v for k,v in report.items() if k!='preserved_objects'}

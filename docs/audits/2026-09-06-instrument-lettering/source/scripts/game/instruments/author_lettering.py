"""Panel-only typography derivative; execute through official Blender MCP."""
import importlib.util
import json
import math
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def main():
    spec=importlib.util.spec_from_file_location('_instrument_mesh_primitives',HERE/'author_panel.py')
    M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
    cfg=json.loads((HERE/'lettering.json').read_text(encoding='utf-8'))
    layout=json.loads((HERE/'panel.json').read_text(encoding='utf-8'))
    source=ROOT/cfg['source'];out=ROOT/cfg['output']
    assert M.sha(source)==cfg['source_sha256'] and not out.exists()
    assert not bpy.data.is_dirty and Path(bpy.data.filepath)==source
    before={o.name:M.fingerprint(o) for o in bpy.data.objects if o.name!='Panel'}
    assert len(before)==84
    old=bpy.data.objects['Panel'];origin=old.location.copy()
    materials=[m.name for m in old.data.materials]
    assert materials==['M_Cockpit_'+n for n in ('PanelPaint','Steel','Dial','Markings','Red')]
    paint,steel,dial,white,red=materials
    font=bpy.data.fonts.load(cfg['font_file'],check_existing=True)
    a=math.radians(layout['panel_tilt_deg'])
    basis=Matrix(((0,math.sin(a),-math.cos(a)),(-1,0,0),(0,math.cos(a),math.sin(a))))
    body=M.Mesh('Panel',materials)
    body.box((0,0,0),layout['panel_size_cm'],paint)
    for x in (-30,30):
        for y in (-12.5,12.5):
            body.cylinder((x,y,1.29),.32,.12,steel,16)
            body.line((x-.17,y,1.36),(x+.17,y,1.36),.045,.025,dial)
    radius=layout['gauge_radius_cm']
    for g in layout['gauges']+[dict(layout['unavailable_gauge'],name='RPM')]:
        x,y=g['centre_cm']
        body.cylinder((x,y,1.9),radius,1.0,steel)
        body.cylinder((x,y,2.48),radius*.925,.24,paint)
        body.cylinder((x,y,2.64),radius*.865,.16,dial)
        body.text(g['label'],(x,y+cfg['label_y_cm'],2.78),cfg['label_height_cm'],white,font)
        if g['name']=='RPM':
            body.text('INOP',(x,y-.3,2.79),cfg['inop_height_cm'],red,font)
            continue
        body.text(cfg['units'][g['name']],(x,y+cfg['unit_y_cm'],2.78),cfg['unit_height_cm'],white,font)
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
                body.text(g['numbers'][i//5],(x+radius*.565*c,y+radius*.565*s,2.8),cfg['number_height_cm'],white,font)
        body.cylinder((x,y,3.10),.34,.20,steel,24)
    body.text(cfg['header'],(0,13.35,1.31),cfg['header_height_cm'],white,font)
    inverse=basis.inverted()
    stays=[p for p in old.data.polygons if p.material_index==1 and
           all((inverse@old.data.vertices[i].co).z < -1.3 for i in p.vertices)]
    for p in stays:
        body.append([list(inverse@old.data.vertices[i].co) for i in p.vertices],[list(range(len(p.vertices)))],steel)
    bpy.data.objects.remove(old,do_unlink=True)
    body.object(basis,origin)
    assert {name:M.fingerprint(bpy.data.objects[name]) for name in before}==before
    assert len(bpy.data.objects)==85
    out.mkdir(parents=True)
    blend=out/'S21_Instruments.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    names=['Panel','InstrumentDataFlag']+['Needle_'+g['name'] for g in layout['gauges']]
    rows={}
    for name in names:
        obj=bpy.data.objects[name]
        rows[name]={'origin_source_cm':list(obj.location),
                    'panel_relative_unreal_cm':[(obj.location-origin).x,-(obj.location-origin).y,(obj.location-origin).z],
                    'vertices':len(obj.data.vertices),'polygons':len(obj.data.polygons)}
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    assert {name:M.fingerprint(bpy.data.objects[name]) for name in before}==before
    record={'status':'SAVED_REOPENED_PANEL_LETTERING_DERIVATIVE','acceptance_eligible':False,
            'blend':str(blend.relative_to(ROOT)),'blend_sha256':M.sha(blend),'source_sha256':cfg['source_sha256'],
            'config_sha256':M.sha(HERE/'lettering.json'),'layout_sha256':M.sha(HERE/'panel.json'),
            'author_sha256':M.sha(__file__),'primitives_sha256':M.sha(HERE/'author_panel.py'),
            'font_name':cfg['font_name'],'font_sha256':M.sha(Path(cfg['font_file'])),'font_binary_redistributed':False,
            'changed_objects':['Panel'],'preserved_objects':before,'preserved_stay_polygons':len(stays),'parts':rows,
            'limits':cfg['limits']}
    (out/'candidate.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    return {k:v for k,v in record.items() if k!='preserved_objects'}
